"""Agent C: The Closer - Sales Expert for Indian businesses.

Drafts personalized outreach messages for WhatsApp, SMS, and Email.
Handles common Indian business objections with pre-loaded responses.
"""
import json
import logging
from typing import Dict, Optional, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# Objection handlers for common Indian business objections
OBJECTION_HANDLERS = {
    "bahut_mehenga_hai": {
        "trigger_keywords": ["mehenga", "expensive", "budget", "afford", "costly", "paise", "paisa", "rate", "price", "kitna"],
        "response_template": (
            "I completely understand, {name} ji! Let me share how this is actually an investment, not an expense:\n\n"
            "💰 A professional website costs less than 1 month's newspaper ad\n"
            "📈 Our clients see 3-5x more enquiries within 30 days\n"
            "🎯 We offer EMI options starting at just ₹2,999/month\n"
            "🔄 Plus, a website works 24/7 - no holidays!\n\n"
            "Shall I show you a live example of a {niche} business like yours that grew 40% after going online?"
        ),
        "category": "value_proposition"
    },
    "aise_hi_chal_raha_hai": {
        "trigger_keywords": ["aise hi", "chal raha", "need", "zaroorat", "required", "fine without", "no need", "already"],
        "response_template": (
            "{name} ji, aapka business bilkul badhiya chal raha hai - respect! 🙏\n\n"
            "But here's what your competitors are doing:\n"
            "🏆 {competitor_count} {niche} businesses in {city} already have professional websites\n"
            "📱 80% customers now Google before visiting any business\n"
            "⭐ Businesses with websites get 2x more reviews on Google\n\n"
            "Aap race mein peeche reh rahe ho. Let me show you a quick comparison..."
        ),
        "category": "competitor_comparison"
    },
    "trust_issue": {
        "trigger_keywords": ["trust", "reliable", "scam", "fraud", "guarantee", "pakka", "confirm", "safe"],
        "response_template": (
            "Bilkul sahi baat hai, {name} ji - trust is everything! 🤝\n\n"
            "Here's why 500+ Indian businesses trust us:\n"
            "✅ No advance payment - pay only after you see the design\n"
            "✅ 100% money-back guarantee if not satisfied\n"
            "✅ Check our Google reviews (4.8⭐ from 200+ clients)\n"
            "✅ We've built websites for {niche} businesses in {city}\n\n"
            "Would you like to see live websites we've made for businesses like yours?"
        ),
        "category": "social_proof"
    },
    "will_think": {
        "trigger_keywords": ["sochta", "think", "later", "baad mein", "time", "kal", "consider"],
        "response_template": (
            "Of course, {name} ji! No rush at all. 😊\n\n"
            "Just one quick thing - every day without a website, you're losing potential customers to competitors who ARE online.\n\n"
            "📱 I'll send you a free audit report of your digital presence - no strings attached.\n"
            "You can review it at your convenience.\n\n"
            "Shall I WhatsApp you the report?"
        ),
        "category": "urgency_soft"
    }
}

# Niche-specific value propositions
NICHE_VALUE_PROPS = {
    "skin_doctor": {
        "headline": "Get 3x More Patient Appointments",
        "pain_points": [
            "Patients can't find you online",
            "No online booking = lost appointments",
            "Competitors with websites steal your patients",
            "No WhatsApp integration for quick queries"
        ],
        "features": [
            "Online Appointment Booking System",
            "WhatsApp Chat Integration",
            "Before/After Treatment Gallery",
            "Patient Reviews & Testimonials",
            "Treatment & Pricing Information"
        ],
        "stats": "Clinics with websites get 60% more new patients monthly"
    },
    "real_estate": {
        "headline": "Close 2x More Property Deals",
        "pain_points": [
            "Buyers search online first - can they find you?",
            "No property listings = no leads",
            "Competitors showcase properties on their websites",
            "No WhatsApp for instant property sharing"
        ],
        "features": [
            "Property Listing Dashboard",
            "WhatsApp Share for Properties",
            "Virtual Tour Integration",
            "Lead Capture Forms",
            "Area & Locality Pages"
        ],
        "stats": "Agents with websites close 45% more deals"
    },
    "coaching": {
        "headline": "Enroll 3x More Students Online",
        "pain_points": [
            "Students Google for classes - you're invisible",
            "No course info online = students go elsewhere",
            "Competitors list their courses & fees online",
            "No WhatsApp for quick admission queries"
        ],
        "features": [
            "Course Listing with Fees",
            "Online Enrollment Form",
            "WhatsApp Chat for Queries",
            "Student Testimonials & Results",
            "Batch Schedule & Timetable"
        ],
        "stats": "Coaching centers with websites get 70% more admissions"
    }
}


@dataclass
class OutreachMessage:
    """A personalized outreach message."""
    whatsapp_message: str = ""
    sms_message: str = ""
    email_subject: str = ""
    email_body: str = ""
    objection_responses: Dict = None


class CloserAgent:
    """Agent C: Generates personalized sales outreach messages."""

    def __init__(self, gemini_api_key: str = None):
        self.gemini_api_key = gemini_api_key
        self.model = None
        if gemini_api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=gemini_api_key)
                self.model = genai.GenerativeModel('gemini-1.5-flash')
                logger.info("Gemini model initialized for Closer agent")
            except Exception as e:
                logger.warning(f"Failed to init Gemini: {e}. Using template-based messages.")

    def _get_niche_label(self, niche: str) -> str:
        """Get human-readable niche label."""
        labels = {
            "skin_doctor": "Skin Doctor/Clinic",
            "real_estate": "Real Estate Agent",
            "coaching": "Coaching Center"
        }
        return labels.get(niche, niche)

    def _get_city_from_address(self, address: str) -> str:
        """Try to extract city from address."""
        if not address:
            return "your city"
        for city in ["Delhi", "Mumbai", "Bangalore", "Hyderabad", "Chennai",
                     "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Lucknow"]:
            if city.lower() in address.lower():
                return city
        return "your city"

    def generate_whatsapp_message(self, lead_data: Dict) -> str:
        """Generate a personalized WhatsApp message."""
        name = lead_data.get("name", "Business Owner")
        first_name = name.split()[0] if name else "Owner"
        niche = lead_data.get("niche", "business")
        city = lead_data.get("city", "") or self._get_city_from_address(lead_data.get("address", ""))
        health_score = lead_data.get("health_score", 0)
        niche_label = self._get_niche_label(niche)
        value_prop = NICHE_VALUE_PROPS.get(niche, NICHE_VALUE_PROPS["coaching"])
        
        # Build issues list
        issues = []
        if health_score == 0:
            issues.append("🔴 No website at all - customers can't find you online")
        else:
            if not lead_data.get("mobile_friendly", False):
                issues.append("🔴 Website not mobile-friendly (70%+ users are on mobile)")
            if not lead_data.get("has_whatsapp", False):
                issues.append("🔴 No WhatsApp chat button on website")
            if not lead_data.get("has_booking_form", False):
                issues.append("🔴 No booking/enquiry form")
        
        issues_text = "\n".join(issues[:3]) if issues else "🔴 Your digital presence needs improvement"
        
        message = (
            f"🙏 Namaste {first_name} ji!\n\n"
            f"I noticed your {niche_label} in {city} could be getting a LOT more customers online.\n\n"
            f"Here's what I found:\n"
            f"{issues_text}\n\n"
            f"💡 {value_prop['headline']} with a professional website:\n\n"
        )
        
        for feature in value_prop['features'][:3]:
            message += f"  ✅ {feature}\n"
        
        message += (
            f"\n📊 {value_prop['stats']}\n\n"
            f"Would you like to see a free demo of how your website could look? 🎨\n"
            f"No obligation - just a 5-minute preview!\n\n"
            f"Reply YES and I'll send you the details. 🙏"
        )
        
        return message

    def generate_sms_message(self, lead_data: Dict) -> str:
        """Generate a short SMS message."""
        name = lead_data.get("name", "Owner")
        first_name = name.split()[0] if name else "Owner"
        niche = lead_data.get("niche", "business")
        niche_label = self._get_niche_label(niche)
        city = lead_data.get("city", "") or self._get_city_from_address(lead_data.get("address", ""))
        value_prop = NICHE_VALUE_PROPS.get(niche, NICHE_VALUE_PROPS["coaching"])
        
        message = (
            f"Hi {first_name} ji! Your {niche_label} in {city} is losing customers without a website. "
            f"{value_prop['headline']} - starting ₹2,999/mo. "
            f"Free demo! Reply YES or call 9876543210 🙏"
        )
        
        return message[:160]  # SMS limit

    def generate_email(self, lead_data: Dict) -> Dict[str, str]:
        """Generate a personalized email."""
        name = lead_data.get("name", "Business Owner")
        first_name = name.split()[0] if name else "Owner"
        niche = lead_data.get("niche", "business")
        city = lead_data.get("city", "") or self._get_city_from_address(lead_data.get("address", ""))
        health_score = lead_data.get("health_score", 0)
        niche_label = self._get_niche_label(niche)
        value_prop = NICHE_VALUE_PROPS.get(niche, NICHE_VALUE_PROPS["coaching"])
        
        subject = f"{first_name} ji, {value_prop['headline']} 🚀"
        
        # Build pain points
        pain_points_text = "\n".join(f"  • {p}" for p in value_prop['pain_points'])
        features_text = "\n".join(f"  ✅ {f}" for f in value_prop['features'])
        
        body = (
            f"Namaste {first_name} ji,\n\n"
            f"I hope this message finds you well! 🙏\n\n"
            f"I came across your {niche_label} in {city} and noticed some opportunities "
            f"to help you grow your business online.\n\n"
            f"🔍 Here's what I found:\n"
            f"{pain_points_text}\n\n"
            f"💡 Here's how we can help:\n"
            f"{features_text}\n\n"
            f"📊 The numbers speak for themselves:\n"
            f"{value_prop['stats']}\n\n"
            f"🎯 What makes us different:\n"
            f"  • No advance payment - pay after you see the design\n"
            f"  • 100% money-back guarantee\n"
            f"  • EMI options starting at ₹2,999/month\n"
            f"  • Dedicated support in Hindi & English\n\n"
            f"Would you like to see a free demo? Just reply to this email or WhatsApp me at 9876543210.\n\n"
            f"Looking forward to helping you grow! 🚀\n\n"
            f"Warm regards,\n"
            f"India LeadFlow AI Team"
        )
        
        return {"subject": subject, "body": body}

    def get_objection_response(self, objection_text: str, lead_data: Dict) -> Optional[str]:
        """Get a response for a common objection."""
        objection_lower = objection_text.lower()
        name = lead_data.get("name", "Owner")
        first_name = name.split()[0] if name else "Owner"
        niche = lead_data.get("niche", "business")
        city = lead_data.get("city", "") or self._get_city_from_address(lead_data.get("address", ""))
        
        for key, handler in OBJECTION_HANDLERS.items():
            for keyword in handler["trigger_keywords"]:
                if keyword in objection_lower:
                    response = handler["response_template"].format(
                        name=first_name,
                        niche=self._get_niche_label(niche),
                        city=city,
                        competitor_count="15+"
                    )
                    return response
        
        return None

    def get_all_objection_responses(self, lead_data: Dict) -> Dict[str, str]:
        """Get all pre-loaded objection responses for a lead."""
        name = lead_data.get("name", "Owner")
        first_name = name.split()[0] if name else "Owner"
        niche = lead_data.get("niche", "business")
        city = lead_data.get("city", "") or self._get_city_from_address(lead_data.get("address", ""))
        
        responses = {}
        for key, handler in OBJECTION_HANDLERS.items():
            responses[key] = handler["response_template"].format(
                name=first_name,
                niche=self._get_niche_label(niche),
                city=city,
                competitor_count="15+"
            )
        
        return responses

    async def generate_outreach(self, lead_data: Dict) -> OutreachMessage:
        """Generate complete outreach package for a lead."""
        # Try Gemini first for more personalized messages
        if self.model:
            try:
                return await self._generate_with_gemini(lead_data)
            except Exception as e:
                logger.warning(f"Gemini generation failed, using templates: {e}")
        
        # Template-based generation
        outreach = OutreachMessage()
        outreach.whatsapp_message = self.generate_whatsapp_message(lead_data)
        outreach.sms_message = self.generate_sms_message(lead_data)
        
        email = self.generate_email(lead_data)
        outreach.email_subject = email["subject"]
        outreach.email_body = email["body"]
        
        outreach.objection_responses = self.get_all_objection_responses(lead_data)
        
        return outreach

    async def _generate_with_gemini(self, lead_data: Dict) -> OutreachMessage:
        """Generate outreach messages using Gemini AI."""
        name = lead_data.get("name", "Business Owner")
        niche = lead_data.get("niche", "business")
        city = lead_data.get("city", "") or self._get_city_from_address(lead_data.get("address", ""))
        health_score = lead_data.get("health_score", 0)
        niche_label = self._get_niche_label(niche)
        value_prop = NICHE_VALUE_PROPS.get(niche, NICHE_VALUE_PROPS["coaching"])
        
        prompt = f"""You are an expert Indian sales copywriter. Generate personalized outreach for this business:

Business: {name}
Type: {niche_label}
City: {city}
Health Score: {health_score}/100
Issues: {lead_data.get('audit_notes', 'No website')}

Generate in this EXACT JSON format:
{{
    "whatsapp": "Hindi-English mix WhatsApp message (max 500 chars). Use ji, 🙏, emojis. Friendly but professional.",
    "sms": "Short SMS in Hindi-English (max 160 chars)",
    "email_subject": "Email subject line",
    "email_body": "Professional email body in Hindi-English mix",
    "objection_mehenga": "Response to 'Bahut mehenga hai' objection",
    "objection_aise_hi": "Response to 'Aise hi chal raha hai' objection", 
    "objection_trust": "Response to 'Trust issue' objection"
}}

Make it feel personal, not spammy. Reference their specific business type and city."""

        response = self.model.generate_content(prompt)
        text = response.text
        
        # Extract JSON from response
        import re
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
            outreach = OutreachMessage()
            outreach.whatsapp_message = data.get("whatsapp", "")
            outreach.sms_message = data.get("sms", "")
            outreach.email_subject = data.get("email_subject", "")
            outreach.email_body = data.get("email_body", "")
            outreach.objection_responses = {
                "bahut_mehenga_hai": data.get("objection_mehenga", ""),
                "aise_hi_chal_raha_hai": data.get("objection_aise_hi", ""),
                "trust_issue": data.get("objection_trust", "")
            }
            return outreach
        
        raise ValueError("Failed to parse Gemini response")


# Standalone test
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    agent = CloserAgent()
    
    test_lead = {
        "name": "Dr. Sharma Skin Clinic",
        "niche": "skin_doctor",
        "city": "Delhi",
        "health_score": 15,
        "mobile_friendly": False,
        "has_whatsapp": False,
        "has_booking_form": False,
        "audit_notes": "Not mobile-friendly | No WhatsApp | No booking form"
    }
    
    import asyncio
    outreach = asyncio.run(agent.generate_outreach(test_lead))
    print("=== WHATSAPP ===")
    print(outreach.whatsapp_message)
    print("\n=== SMS ===")
    print(outreach.sms_message)
    print("\n=== EMAIL ===")
    print(f"Subject: {outreach.email_subject}")
    print(outreach.email_body)
    print("\n=== OBJECTION: MEHENGA ===")
    print(outreach.objection_responses.get("bahut_mehenga_hai", ""))