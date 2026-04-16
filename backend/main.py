"""India LeadFlow AI - FastAPI Backend Application.

Main API server with routes for the 4-agent swarm,
lead management, dashboard data, and chat interface.
"""
import os
import json
import asyncio
import sys
from datetime import datetime
from typing import List, Optional
from pathlib import Path
import logging
import traceback

# Fix for Windows asyncio NotImplementedError (needed for Playwright/subprocesses)
if sys.platform == 'win32':
    try:
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    except Exception:
        pass

from fastapi import FastAPI, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db, Lead, ChatMessage, ScrapeJob, SessionLocal
from agents.hunter import HunterAgent
from agents.auditor import AuditorAgent
from agents.closer import CloserAgent
from agents.retention import RetentionBot

# Load environment variables from .env file
def load_env():
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ[key.strip()] = value.strip()

load_env()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Gemini API Key
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
if GEMINI_API_KEY:
    logger.info("🔑 Gemini API key loaded")
else:
    logger.warning("⚠️ No GEMINI_API_KEY found in .env file")

# Initialize FastAPI
app = FastAPI(
    title="India LeadFlow AI",
    description="Autonomous Sales Engine for Indian Market",
    version="1.0.0"
)

# CORS middleware - In production, replace ["*"] with actual frontend domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# Global agent instances
retention_bot = RetentionBot(gemini_api_key=GEMINI_API_KEY)
active_scrape_tasks = {}


# ==================== Pydantic Models ====================

class ScrapeRequest(BaseModel):
    cities: List[str] = ["Delhi", "Mumbai", "Bangalore"]
    niches: List[str] = ["skin_doctor", "real_estate", "coaching"]
    max_per_combo: int = 20

class LeadUpdate(BaseModel):
    outreach_status: Optional[str] = None
    whatsapp_sent: Optional[bool] = None
    sms_sent: Optional[bool] = None
    email_sent: Optional[bool] = None
    notes: Optional[str] = None

class ChatRequest(BaseModel):
    message: str
    lead_id: Optional[int] = None
    session_id: int = 0

class GenerateOutreachRequest(BaseModel):
    lead_id: int


# ==================== Dashboard Stats ====================

@app.get("/api/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics."""
    total_leads = db.query(Lead).count()
    contacted = db.query(Lead).filter(Lead.outreach_status == "contacted").count()
    replied = db.query(Lead).filter(Lead.outreach_status == "replied").count()
    converted = db.query(Lead).filter(Lead.outreach_status == "converted").count()
    no_website = db.query(Lead).filter(Lead.website_status == "no_website").count()
    insecure = db.query(Lead).filter(Lead.website_status == "insecure").count()

    # Niche breakdown
    niche_stats = {}
    for niche in ["skin_doctor", "real_estate", "coaching"]:
        niche_stats[niche] = db.query(Lead).filter(Lead.niche == niche).count()

    # City breakdown
    city_stats = {}
    for row in db.query(Lead.city, Lead.id).group_by(Lead.city).all():
        if row[0]:
            city_stats[row[0]] = city_stats.get(row[0], 0) + 1

    # Average health score
    leads = db.query(Lead).all()
    avg_health = sum(l.health_score or 0 for l in leads) / max(len(leads), 1)

    return {
        "total_leads": total_leads,
        "contacted": contacted,
        "replied": replied,
        "converted": converted,
        "no_website": no_website,
        "insecure": insecure,
        "niche_stats": niche_stats,
        "city_stats": city_stats,
        "avg_health_score": round(avg_health, 1)
    }


# ==================== Lead Management ====================

@app.get("/api/leads")
def get_leads(
    skip: int = 0,
    limit: int = 50,
    niche: Optional[str] = None,
    city: Optional[str] = None,
    website_status: Optional[str] = None,
    outreach_status: Optional[str] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    db: Session = Depends(get_db)
):
    """Get leads with filtering and pagination."""
    query = db.query(Lead)

    if niche:
        query = query.filter(Lead.niche == niche)
    if city:
        query = query.filter(Lead.city == city)
    if website_status:
        query = query.filter(Lead.website_status == website_status)
    if outreach_status:
        query = query.filter(Lead.outreach_status == outreach_status)

    # Sorting
    sort_column = getattr(Lead, sort_by, Lead.created_at)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    total = query.count()
    leads = query.offset(skip).limit(limit).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "leads": [
            {
                "id": l.id,
                "name": l.name,
                "phone": l.phone,
                "address": l.address,
                "city": l.city,
                "niche": l.niche,
                "rating": l.rating,
                "review_count": l.review_count,
                "website": l.website,
                "website_status": l.website_status,
                "latitude": l.latitude,
                "longitude": l.longitude,
                "health_score": l.health_score,
                "mobile_friendly": l.mobile_friendly,
                "page_speed_score": l.page_speed_score,
                "has_whatsapp": l.has_whatsapp,
                "has_booking_form": l.has_booking_form,
                "has_course_list": l.has_course_list,
                "has_online_appointments": l.has_online_appointments,
                "audit_notes": l.audit_notes,
                "outreach_status": l.outreach_status,
                "whatsapp_sent": l.whatsapp_sent,
                "sms_sent": l.sms_sent,
                "email_sent": l.email_sent,
                "personalized_message": l.personalized_message,
                "created_at": l.created_at.isoformat() if l.created_at else None,
                "updated_at": l.updated_at.isoformat() if l.updated_at else None,
            }
            for l in leads
        ]
    }


@app.get("/api/leads/{lead_id}")
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    """Get a specific lead by ID."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    # Parse objection handler JSON
    objection_data = {}
    if lead.objection_handler:
        try:
            objection_data = json.loads(lead.objection_handler)
        except:
            pass

    return {
        "id": lead.id,
        "name": lead.name,
        "phone": lead.phone,
        "address": lead.address,
        "city": lead.city,
        "niche": lead.niche,
        "rating": lead.rating,
        "review_count": lead.review_count,
        "website": lead.website,
        "website_status": lead.website_status,
        "latitude": lead.latitude,
        "longitude": lead.longitude,
        "health_score": lead.health_score,
        "mobile_friendly": lead.mobile_friendly,
        "page_speed_score": lead.page_speed_score,
        "has_whatsapp": lead.has_whatsapp,
        "has_booking_form": lead.has_booking_form,
        "has_course_list": lead.has_course_list,
        "has_online_appointments": lead.has_online_appointments,
        "audit_notes": lead.audit_notes,
        "outreach_status": lead.outreach_status,
        "whatsapp_sent": lead.whatsapp_sent,
        "sms_sent": lead.sms_sent,
        "email_sent": lead.email_sent,
        "personalized_message": lead.personalized_message,
        "objection_responses": objection_data,
        "created_at": lead.created_at.isoformat() if lead.created_at else None,
        "updated_at": lead.updated_at.isoformat() if lead.updated_at else None,
    }


@app.put("/api/leads/{lead_id}")
def update_lead(lead_id: int, update: LeadUpdate, db: Session = Depends(get_db)):
    """Update a lead's outreach status."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    if update.outreach_status:
        lead.outreach_status = update.outreach_status
    if update.whatsapp_sent is not None:
        lead.whatsapp_sent = update.whatsapp_sent
    if update.sms_sent is not None:
        lead.sms_sent = update.sms_sent
    if update.email_sent is not None:
        lead.email_sent = update.email_sent
    if update.notes:
        lead.audit_notes = update.notes

    lead.updated_at = datetime.utcnow()
    if update.outreach_status in ("contacted", "replied"):
        lead.last_contact_date = datetime.utcnow()

    db.commit()
    db.refresh(lead)
    return {"message": "Lead updated", "lead_id": lead.id}


@app.delete("/api/leads/{lead_id}")
def delete_lead(lead_id: int, db: Session = Depends(get_db)):
    """Delete a lead."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    db.delete(lead)
    db.commit()
    return {"message": "Lead deleted"}


# ==================== Agent A: Hunter (Scraper) ====================

async def run_hunt_task(cities: List[str], niches: List[str], max_per_combo: int):
    """Background task for hunting leads."""
    db = SessionLocal()
    job = ScrapeJob(city=", ".join(cities), niche=", ".join(niches), status="running")
    db.add(job)
    db.commit()
    db.refresh(job)

    logger.info(f"🏹 [Task {job.id}] Starting hunt for cities: {cities}, niches: {niches}")
    try:
        hunter = HunterAgent()
        scraped_leads = await hunter.run(
            cities=cities,
            niches=niches,
            max_per_combo=max_per_combo
        )

        # Save to database
        saved_count = 0
        for sl in scraped_leads:
            # Check for duplicates
            existing = db.query(Lead).filter(
                Lead.name == sl.name,
                Lead.city == sl.city
            ).first()

            if not existing:
                lead = Lead(
                    name=sl.name,
                    phone=sl.phone,
                    address=sl.address,
                    city=sl.city,
                    niche=sl.niche,
                    rating=sl.rating,
                    review_count=sl.review_count,
                    website=sl.website,
                    website_status=sl.website_status,
                    latitude=sl.latitude,
                    longitude=sl.longitude,
                )
                db.add(lead)
                saved_count += 1

        job.status = "completed"
        job.leads_found = saved_count
        job.completed_at = datetime.utcnow()
        db.commit()
        logger.info(f"✅ [Task {job.id}] Hunt complete! Found {len(scraped_leads)}, Saved {saved_count}")

    except Exception as e:
        error_trace = traceback.format_exc()
        logger.error(f"❌ [Task {job.id}] Hunt failed: {e}\n{error_trace}")
        job.status = "failed"
        db.commit()
    finally:
        db.close()

@app.post("/api/hunt")
async def start_hunt(request: ScrapeRequest, background_tasks: BackgroundTasks):
    """Start the Hunter agent to scrape Google Maps as a background task."""
    background_tasks.add_task(run_hunt_task, request.cities, request.niches, request.max_per_combo)
    return {
        "message": "Hunt started in background. Leads will appear in the dashboard soon.",
        "status": "pending"
    }


@app.get("/api/hunt/jobs")
def get_hunt_jobs(db: Session = Depends(get_db)):
    """Get list of recent hunt jobs."""
    return db.query(ScrapeJob).order_by(ScrapeJob.created_at.desc()).limit(10).all()






# ==================== Agent B: Auditor ====================

@app.post("/api/audit/{lead_id}")
async def audit_lead(lead_id: int, db: Session = Depends(get_db)):
    """Run the Auditor agent on a specific lead."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    auditor = AuditorAgent()
    try:
        result = await auditor.audit_website(lead.website, lead.niche)

        lead.health_score = result.health_score
        lead.mobile_friendly = result.mobile_friendly
        lead.page_speed_score = result.page_speed_score
        lead.has_whatsapp = result.has_whatsapp
        lead.has_booking_form = result.has_booking_form
        lead.has_course_list = result.has_course_list
        lead.has_online_appointments = result.has_online_appointments
        lead.audit_notes = result.audit_notes
        lead.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(lead)

        return {
            "message": "Audit complete",
            "lead_id": lead.id,
            "health_score": result.health_score,
            "audit_notes": result.audit_notes
        }
    finally:
        await auditor.close()


@app.post("/api/audit/all")
async def audit_all_leads(db: Session = Depends(get_db)):
    """Run the Auditor agent on all leads that haven't been audited yet."""
    leads = db.query(Lead).filter(Lead.health_score == 0).limit(20).all()

    if not leads:
        return {"message": "No unaudited leads found"}

    auditor = AuditorAgent()
    audited_count = 0

    try:
        for lead in leads:
            result = await auditor.audit_website(lead.website, lead.niche)

            lead.health_score = result.health_score
            lead.mobile_friendly = result.mobile_friendly
            lead.page_speed_score = result.page_speed_score
            lead.has_whatsapp = result.has_whatsapp
            lead.has_booking_form = result.has_booking_form
            lead.has_course_list = result.has_course_list
            lead.has_online_appointments = result.has_online_appointments
            lead.audit_notes = result.audit_notes
            lead.updated_at = datetime.utcnow()

            audited_count += 1
            await asyncio.sleep(1)

        db.commit()

        return {
            "message": f"Audited {audited_count} leads",
            "audited_count": audited_count
        }
    finally:
        await auditor.close()


# ==================== Agent C: Closer ====================

@app.post("/api/outreach/{lead_id}")
async def generate_outreach(lead_id: int, db: Session = Depends(get_db)):
    """Generate personalized outreach messages for a lead."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    closer = CloserAgent(gemini_api_key=GEMINI_API_KEY)
    lead_data = {
        "name": lead.name,
        "phone": lead.phone,
        "address": lead.address,
        "city": lead.city,
        "niche": lead.niche,
        "rating": lead.rating,
        "review_count": lead.review_count,
        "website": lead.website,
        "website_status": lead.website_status,
        "health_score": lead.health_score,
        "mobile_friendly": lead.mobile_friendly,
        "has_whatsapp": lead.has_whatsapp,
        "has_booking_form": lead.has_booking_form,
        "has_course_list": lead.has_course_list,
        "has_online_appointments": lead.has_online_appointments,
        "audit_notes": lead.audit_notes,
    }

    outreach = await closer.generate_outreach(lead_data)

    # Save to database
    lead.personalized_message = outreach.whatsapp_message
    if outreach.objection_responses:
        lead.objection_handler = json.dumps(outreach.objection_responses)
    lead.updated_at = datetime.utcnow()
    db.commit()

    return {
        "lead_id": lead.id,
        "whatsapp_message": outreach.whatsapp_message,
        "sms_message": outreach.sms_message,
        "email_subject": outreach.email_subject,
        "email_body": outreach.email_body,
        "objection_responses": outreach.objection_responses or {}
    }


@app.post("/api/outreach/bulk")
async def generate_bulk_outreach(db: Session = Depends(get_db)):
    """Generate outreach messages for all leads that don't have them."""
    leads = db.query(Lead).filter(Lead.personalized_message == None).limit(20).all()

    if not leads:
        return {"message": "No leads without outreach messages found"}

    closer = CloserAgent(gemini_api_key=GEMINI_API_KEY)
    generated_count = 0

    for lead in leads:
        lead_data = {
            "name": lead.name,
            "phone": lead.phone,
            "city": lead.city,
            "niche": lead.niche,
            "health_score": lead.health_score,
            "mobile_friendly": lead.mobile_friendly,
            "has_whatsapp": lead.has_whatsapp,
            "has_booking_form": lead.has_booking_form,
            "audit_notes": lead.audit_notes,
        }

        outreach = await closer.generate_outreach(lead_data)

        lead.personalized_message = outreach.whatsapp_message
        if outreach.objection_responses:
            lead.objection_handler = json.dumps(outreach.objection_responses)
        lead.updated_at = datetime.utcnow()
        generated_count += 1

    db.commit()

    return {
        "message": f"Generated outreach for {generated_count} leads",
        "generated_count": generated_count
    }


# ==================== Agent D: Retention Bot (Chat) ====================

@app.post("/api/chat")
async def chat_with_bot(request: ChatRequest, db: Session = Depends(get_db)):
    """Chat with the Retention Bot."""
    lead_data = None
    if request.lead_id:
        lead = db.query(Lead).filter(Lead.id == request.lead_id).first()
        if lead:
            lead_data = {
                "name": lead.name,
                "niche": lead.niche,
                "city": lead.city,
                "health_score": lead.health_score,
            }

    # Load history from DB if not in memory
    db_history = []
    if request.session_id not in retention_bot.conversation_history:
        messages = db.query(ChatMessage).filter(
            ChatMessage.lead_id == request.lead_id
        ).order_by(ChatMessage.created_at.asc()).limit(20).all()
        db_history = [{"role": m.role, "content": m.content} for m in messages]

    response = retention_bot.get_response(
        message=request.message,
        lead_data=lead_data,
        session_id=request.session_id,
        db_history=db_history
    )

    # Save chat message
    chat_msg = ChatMessage(
        lead_id=request.lead_id,
        role="user",
        content=request.message
    )
    db.add(chat_msg)

    chat_response = ChatMessage(
        lead_id=request.lead_id,
        role="assistant",
        content=response
    )
    db.add(chat_response)
    db.commit()

    return {
        "response": response,
        "session_id": request.session_id
    }


@app.get("/api/chat/history/{session_id}")
def get_chat_history(session_id: int):
    """Get chat history for a session."""
    history = retention_bot.get_history(session_id)
    return {"history": history}


@app.post("/api/chat/clear/{session_id}")
def clear_chat_history(session_id: int):
    """Clear chat history for a session."""
    retention_bot.clear_history(session_id)
    return {"message": "Chat history cleared"}


# ==================== CSV Export ====================

@app.get("/api/export/csv")
def export_csv(
    niche: Optional[str] = None,
    city: Optional[str] = None,
    outreach_status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Export leads as CSV file."""
    import csv
    import io

    query = db.query(Lead)
    if niche:
        query = query.filter(Lead.niche == niche)
    if city:
        query = query.filter(Lead.city == city)
    if outreach_status:
        query = query.filter(Lead.outreach_status == outreach_status)

    leads = query.all()

    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow([
        "ID", "Name", "Phone", "Address", "City", "Niche",
        "Rating", "Reviews", "Website", "Website Status",
        "Health Score", "Mobile Friendly", "Has WhatsApp",
        "Has Booking Form", "Outreach Status", "WhatsApp Sent",
        "SMS Sent", "Email Sent", "Personalized Message",
        "Created At"
    ])

    # Data rows
    for l in leads:
        writer.writerow([
            l.id, l.name, l.phone, l.address, l.city, l.niche,
            l.rating, l.review_count, l.website, l.website_status,
            l.health_score, l.mobile_friendly, l.has_whatsapp,
            l.has_booking_form, l.outreach_status, l.whatsapp_sent,
            l.sms_sent, l.email_sent, l.personalized_message,
            l.created_at.isoformat() if l.created_at else ""
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=leadflow_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        }
    )


# ==================== Map Data ====================

@app.get("/api/map/leads")
def get_map_leads(db: Session = Depends(get_db)):
    """Get leads with coordinates for map display."""
    leads = db.query(Lead).filter(
        Lead.latitude != None,
        Lead.longitude != None
    ).all()

    return {
        "leads": [
            {
                "id": l.id,
                "name": l.name,
                "niche": l.niche,
                "city": l.city,
                "health_score": l.health_score,
                "website_status": l.website_status,
                "outreach_status": l.outreach_status,
                "lat": l.latitude,
                "lng": l.longitude,
            }
            for l in leads
        ]
    }


# ==================== Cities & Niches ====================

@app.get("/api/cities")
def get_cities(db: Session = Depends(get_db)):
    """Get list of available cities."""
    cities = db.query(Lead.city).distinct().all()
    return {"cities": [c[0] for c in cities if c[0]]}


@app.get("/api/niches")
def get_niches():
    """Get list of available niches."""
    return {
        "niches": [
            {"id": "skin_doctor", "label": "Skin Doctor / Clinic"},
            {"id": "real_estate", "label": "Real Estate Agent"},
            {"id": "coaching", "label": "Coaching Center"},
        ]
    }


# ==================== Health Check ====================

@app.get("/api/health")
def health_check():
    """API health check."""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


# ==================== Startup ====================

@app.on_event("startup")
async def startup_event():
    """Initialize on startup."""
    loop = asyncio.get_running_loop()
    logger.info(f"🚀 India LeadFlow AI Backend Started | Loop: {type(loop).__name__}")
    logger.info("📊 Dashboard: http://localhost:8000/docs")


if __name__ == "__main__":
    import uvicorn
    import sys
    # Set working directory to backend folder
    os.chdir(Path(__file__).parent)
    sys.path.insert(0, str(Path(__file__).parent))

    # Ensure Windows policy is set in the main process too
    if sys.platform == 'win32':
        import asyncio
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        reload_dirs=[str(Path(__file__).parent)],
        loop="asyncio"
    )
