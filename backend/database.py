"""Database models and session management for India LeadFlow AI."""
import os
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Text, DateTime, Boolean
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# SQLite database path
DB_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "leadflow.db")

DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Lead(Base):
    """Represents a business lead found by the Hunter agent."""
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(500), nullable=False)
    phone = Column(String(50), index=True)
    address = Column(Text)
    city = Column(String(100), index=True)
    niche = Column(String(100), index=True)  # skin_doctor, real_estate, coaching
    rating = Column(Float, default=0.0)
    review_count = Column(Integer, default=0)
    website = Column(Text, nullable=True)
    website_status = Column(String(50), default="no_website")  # no_website, insecure, secure
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    
    # Audit results
    health_score = Column(Integer, default=0)  # 0-100
    mobile_friendly = Column(Boolean, default=False)
    page_speed_score = Column(Integer, default=0)
    has_whatsapp = Column(Boolean, default=False)
    has_booking_form = Column(Boolean, default=False)
    has_course_list = Column(Boolean, default=False)  # coaching specific
    has_online_appointments = Column(Boolean, default=False)  # doctor specific
    audit_notes = Column(Text, nullable=True)
    
    # Outreach tracking
    outreach_status = Column(String(50), default="pending")  # pending, contacted, replied, converted, lost
    whatsapp_sent = Column(Boolean, default=False)
    sms_sent = Column(Boolean, default=False)
    email_sent = Column(Boolean, default=False)
    last_contact_date = Column(DateTime, nullable=True)
    
    # AI-generated content
    personalized_message = Column(Text, nullable=True)
    objection_handler = Column(Text, nullable=True)  # JSON string of objection responses
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ChatMessage(Base):
    """Stores chat messages for the Retention Bot."""
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, nullable=True)  # Can be general chat or lead-specific
    role = Column(String(50), nullable=False)  # user, assistant
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class ScrapeJob(Base):
    """Tracks scraping jobs."""
    __tablename__ = "scrape_jobs"

    id = Column(Integer, primary_key=True, index=True)
    city = Column(String(100), nullable=False)
    niche = Column(String(100), nullable=False)
    status = Column(String(50), default="pending")  # pending, running, completed, failed
    leads_found = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)


# Create all tables
Base.metadata.create_all(bind=engine)


def get_db():
    """Dependency for getting DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()