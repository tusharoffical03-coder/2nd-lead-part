"""Agent D: The Retention Bot - Interactive Chat Assistant.

A chatbot that understands business niches and can answer questions
about how a website will help their specific business type.
"""
import json
import logging
import random
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

# Niche-specific knowledge base
NICHE_KNOWLEDGE = {
    "skin_doctor": {
        "business_type": "Skin Doctor / Dermatology Clinic",
        "how_website_helps": (
            "A website for your skin clinic can transform your practice:\n\n"
            "🏥 **Online Appointments**: Patients can book 24/7 - no missed calls\n"
            "📱 **WhatsApp Integration**: Quick queries about treatments & pricing\n"
            "📸 **Before/After Gallery**: Show real results to build trust\n"
            "⭐ **Patient Reviews**: 90% of patients check reviews before visiting\n"
            "💊 **Treatment Info**: Reduce repetitive phone queries about services\n\n"
            "📊 Data: Clinics with websites see 60% more new patient inquiries monthly."
        ),
        "common_questions": {
            "how will website help my clinic": "Your clinic gets found on Google when patients search 'skin doctor near me'. Plus online booking means no missed appointments, and WhatsApp integration lets patients ask quick questions without calling.",
            "what features do i need": "Essential features for a skin clinic:\n1. Online Appointment Booking\n2. WhatsApp Chat Button\n3. Treatment & Pricing Page\n4. Before/After Gallery\n5. Patient Testimonials\n6. Google Maps Integration",
            "how much does it cost": "We have plans starting at ₹2,999/month with EMI options. That's less than what you'd spend on a single newspaper ad! Plus, no advance payment - pay only after you see the design.",
            "how long does it take": "A professional skin clinic website takes just 5-7 days. We start with a demo in 48 hours so you can see exactly how it'll look.",
            "will i get more patients": "Absolutely! Clinics with websites report 60% more new patient inquiries. When patients Google 'skin doctor in your city', your website appears. Without one, they go to competitors who ARE online."
        },
        "industry_stats": [
            "72% of patients search online before booking a doctor",
            "Clinics with websites get 3x more Google reviews",
            "Online booking reduces no-shows by 35%",
            "WhatsApp integration increases patient queries by 50%"
        ],
        "competitor_examples": [
            "DermaCare Clinic (Mumbai) - 40% more patients after website",
            "SkinPlus Clinic (Delhi) - Online bookings = 60% of appointments",
            "GlowSkin Center (Bangalore) - 5⭐ Google rating after going online"
        ]
    },
    "real_estate": {
        "business_type": "Real Estate Agent / Property Dealer",
        "how_website_helps": (
            "A website for your real estate business can multiply your deals:\n\n"
            "🏠 **Property Listings**: Showcase all properties with photos & details\n"
            "📱 **WhatsApp Share**: One-click share properties to interested buyers\n"
            "🔍 **SEO**: Buyers find you when searching 'flats in your city'\n"
            "📋 **Lead Capture**: Every visitor is a potential buyer\n"
            "🗺️ **Locality Pages**: Dominate local area searches\n\n"
            "📊 Data: Agents with websites close 45% more deals than those without."
        ),
        "common_questions": {
            "how will website help my business": "When someone searches 'property dealer in your area', your website shows up. Plus, you can list all your properties with photos, and buyers can WhatsApp you directly from the site.",
            "what features do i need": "Must-have features for real estate:\n1. Property Listing Dashboard\n2. WhatsApp Share Button\n3. Lead Capture Form\n4. Virtual Tour Integration\n5. Locality/Area Pages\n6. Price Range Filter",
            "how much does it cost": "Starting at ₹2,999/month with EMI. One closed deal from your website pays for years of hosting! No advance payment required.",
            "how long does it take": "7-10 days for a full real estate website with property listings. Demo ready in 48 hours.",
            "will i get more leads": "Yes! Property seekers search online first. Agents with websites get 3x more qualified leads because buyers can browse properties and contact you directly."
        },
        "industry_stats": [
            "85% of home buyers start their search online",
            "Agents with websites close 45% more deals",
            "Properties listed online sell 20% faster",
            "WhatsApp sharing increases property inquiries by 70%"
        ],
        "competitor_examples": [
            "PropertyKart (Delhi) - 3x leads after website launch",
            "HomeFind Agents (Mumbai) - Online = 50% of all deals",
            "PrimeRealty (Pune) - ₹50L+ monthly commissions from website leads"
        ]
    },
    "coaching": {
        "business_type": "Coaching Center / Training Institute",
        "how_website_helps": (
            "A website for your coaching center can fill every batch:\n\n"
            "📚 **Course Listings**: Show all courses, fees, and schedules\n"
            "📝 **Online Enrollment**: Students can enroll 24/7\n"
            "📱 **WhatsApp Chat**: Quick admission queries\n"
            "🏆 **Results Showcase**: Display toppers & success stories\n"
            "📅 **Batch Schedule**: Students check timings without calling\n\n"
            "📊 Data: Coaching centers with websites get 70% more admissions."
        ),
        "common_questions": {
            "how will website help my coaching center": "Students and parents Google for classes. Without a website, you're invisible! A website shows your courses, fees, results, and lets students enroll online. Plus WhatsApp integration means instant query resolution.",
            "what features do i need": "Essential coaching center features:\n1. Course Listings with Fees\n2. Online Enrollment Form\n3. WhatsApp Chat Button\n4. Results & Toppers Showcase\n5. Batch Schedule & Timings\n6. Student Testimonials",
            "how much does it cost": "Starting at just ₹2,999/month! That's less than one student's monthly fee. If even 2 extra students join through your website, it's already profitable. EMI options available, no advance payment.",
            "how long does it take": "5-7 days for a complete coaching website. You'll see a demo within 48 hours.",
            "will i get more students": "Definitely! 70% more admissions on average. When parents search 'best coaching center near me', your website appears. Without it, they enroll at competitors who ARE online."
        },
        "industry_stats": [
            "78% of parents research coaching centers online before enrolling",
            "Centers with websites get 70% more admissions",
            "Online enrollment forms increase sign-ups by 40%",
            "WhatsApp queries convert 3x better than phone calls"
        ],
        "competitor_examples": [
            "Excel Academy (Delhi) - 200+ online admissions per year",
            "BrainTree Coaching (Hyderabad) - Website = 50% of new admissions",
            "TopRank Institute (Jaipur) - 3x growth after going online"
        ]
    }
}

GENERAL_KNOWLEDGE = {
    "greeting": [
        "Namaste! 🙏 I'm your India LeadFlow AI assistant. How can I help you today?",
        "Hello! Welcome to India LeadFlow AI. I can help you understand how a website can grow your business. What would you like to know?",
        "Hi there! 🙏 I'm here to answer any questions about getting your business online. What's on your mind?"
    ],
    "pricing": (
        "Our plans start at ₹2,999/month with EMI options available:\n\n"
        "🥉 **Starter** - ₹2,999/mo: 5-page website + WhatsApp button + Contact form\n"
        "🥈 **Professional** - ₹4,999/mo: 10-page website + Booking system + SEO + WhatsApp\n"
        "🥇 **Premium** - ₹7,999/mo: Full website + Online booking + SEO + CRM + Priority support\n\n"
        "💡 No advance payment - pay only after you approve the design!"
    ),
    "process": (
        "Here's our simple 4-step process:\n\n"
        "1️⃣ **Free Consultation** - We understand your business needs\n"
        "2️⃣ **Design Demo** - See your website design in 48 hours\n"
        "3️⃣ **Feedback & Revisions** - We refine until you love it\n"
        "4️⃣ **Go Live!** - Your website is live and getting customers\n\n"
        "Total time: Just 5-10 days! 🚀"
    ),
    "guarantee": (
        "We offer a 100% satisfaction guarantee:\n\n"
        "✅ No advance payment - pay only after you see the design\n"
        "✅ Unlimited revisions until you're happy\n"
        "✅ 30-day money-back guarantee after going live\n"
        "✅ Free maintenance for the first 3 months\n\n"
        "We're confident because we've delivered 500+ successful websites! 🏆"
    ),
    "default": (
        "That's a great question! Could you tell me about your business type? "
        "For example, are you a Skin Doctor, Real Estate Agent, or Coaching Center? "
        "This helps me give you the most relevant information. 🙏"
    )
}


class RetentionBot:
    """Agent D: Interactive chat assistant that understands business niches."""

    def __init__(self, gemini_api_key: str = None):
        self.gemini_api_key = gemini_api_key
        self.model = None
        self.conversation_history: Dict[int, List[Dict]] = {}

        if gemini_api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=gemini_api_key)
                self.model = genai.GenerativeModel(
                    'gemini-1.5-flash',
                    system_instruction=self._get_system_prompt()
                )
                logger.info("Gemini model initialized for Retention Bot")
            except Exception as e:
                logger.warning(f"Failed to init Gemini for Retention Bot: {e}")

    def _get_system_prompt(self) -> str:
        return (
            "You are India LeadFlow AI Assistant - a friendly, knowledgeable chatbot "
            "that helps Indian business owners understand the value of having a professional website.\n\n"
            "Your personality:\n"
            "- Warm and respectful (use 'ji' when addressing people)\n"
            "- Use Hindi-English mix (Hinglish) naturally\n"
            "- Use relevant emojis\n"
            "- Be helpful, not pushy\n"
            "- Focus on value and results\n\n"
            "You specialize in 3 business niches:\n"
            "1. Skin Doctors / Dermatology Clinics\n"
            "2. Real Estate Agents / Property Dealers\n"
            "3. Coaching Centers / Training Institutes\n\n"
            "Key facts: Plans start at ₹2,999/month with EMI. No advance payment. "
            "100% money-back guarantee. 500+ websites delivered. "
            "Average client sees 3-5x more enquiries."
        )

    def _match_intent(self, message: str) -> str:
        msg_lower = message.lower().strip()
        if any(w in msg_lower for w in ["hi", "hello", "namaste", "hey", "hlo"]):
            return "greeting"
        if any(w in msg_lower for w in ["price", "cost", "kitna", "rate", "charge", "fees", "amount", "mehenga", "expensive", "budget", "afford"]):
            return "pricing"
        if any(w in msg_lower for w in ["process", "kaise", "how", "steps", "procedure", "start", "begin"]):
            return "process"
        if any(w in msg_lower for w in ["guarantee", "trust", "safe", "reliable", "pakka", "confirm", "scam", "fraud"]):
            return "guarantee"
        if any(w in msg_lower for w in ["website help", "how will", "kya fayda", "benefit", "why need", "zaroorat"]):
            return "how_website_helps"
        if any(w in msg_lower for w in ["feature", "kya milega", "include", "what do i get", "facility"]):
            return "features"
        if any(w in msg_lower for w in ["time", "kitna time", "duration", "days", "when", "kab"]):
            return "timeline"
        if any(w in msg_lower for w in ["mehenga", "nahi kar sakte", "can't afford", "budget nahi"]):
            return "objection_expensive"
        if any(w in msg_lower for w in ["zaroorat nahi", "no need", "aise hi", "chal raha", "without website"]):
            return "objection_no_need"
        if any(w in msg_lower for w in ["sochta", "baad mein", "later", "think", "kal baat"]):
            return "objection_later"
        if any(w in msg_lower for w in ["more patient", "more student", "more lead", "more customer", "growth", "badhana"]):
            return "growth"
        return "default"

    def get_response(self, message: str, lead_data: Optional[Dict] = None,
                     session_id: int = 0, db_history: Optional[List[Dict]] = None) -> str:
        """Get a response for a user message."""
        if session_id not in self.conversation_history:
            self.conversation_history[session_id] = db_history or []

        self.conversation_history[session_id].append({
            "role": "user", "content": message,
            "timestamp": datetime.utcnow().isoformat()
        })

        # Try Gemini first
        if self.model:
            try:
                response = self._generate_with_gemini(message, lead_data, session_id)
                self.conversation_history[session_id].append({
                    "role": "assistant", "content": response,
                    "timestamp": datetime.utcnow().isoformat()
                })
                return response
            except Exception as e:
                logger.warning(f"Gemini failed, using templates: {e}")

        # Template-based response
        intent = self._match_intent(message)
        niche = lead_data.get("niche", "") if lead_data else ""
        niche_data = NICHE_KNOWLEDGE.get(niche, {})
        response = self._generate_template_response(intent, niche, niche_data, lead_data)

        self.conversation_history[session_id].append({
            "role": "assistant", "content": response,
            "timestamp": datetime.utcnow().isoformat()
        })
        return response

    def _generate_template_response(self, intent: str, niche: str,
                                     niche_data: Dict,
                                     lead_data: Optional[Dict] = None) -> str:
        if intent == "greeting":
            greeting = random.choice(GENERAL_KNOWLEDGE["greeting"])
            if niche:
                niche_label = niche_data.get("business_type", "business")
                greeting += f"\n\nI see you're in the {niche_label} space. Would you like to know how a website can help your specific business?"
            return greeting

        if intent == "pricing":
            return GENERAL_KNOWLEDGE["pricing"]

        if intent == "process":
            return GENERAL_KNOWLEDGE["process"]

        if intent == "guarantee":
            return GENERAL_KNOWLEDGE["guarantee"]

        if intent == "how_website_helps":
            if niche and niche_data:
                return niche_data["how_website_helps"]
            return ("A website helps any business by:\n\n"
                    "🌐 Being found on Google\n📱 Getting enquiries 24/7\n"
                    "💬 WhatsApp integration for instant chat\n⭐ Building trust with reviews\n\n"
                    "What type of business do you have? I can give you specific insights! 🙏")

        if intent == "features":
            if niche and niche_data:
                cq = niche_data.get("common_questions", {})
                if "what features do i need" in cq:
                    return cq["what features do i need"]
            return ("Essential features for any business website:\n\n"
                    "1. Professional Design (Mobile-friendly)\n2. WhatsApp Chat Button\n"
                    "3. Contact/Enquiry Form\n4. Google Maps Integration\n"
                    "5. SEO Optimization\n6. Fast Loading Speed\n\n"
                    "What's your business type? I can recommend niche-specific features! 🎯")

        if intent == "timeline":
            return ("Here's our timeline:\n\n"
                    "⏱️ **48 hours**: See your website demo\n"
                    "📅 **5-7 days**: Complete website ready\n"
                    "🚀 **Day 8+**: Live and getting customers!\n\n"
                    "We work fast because every day without a website = lost customers.")

        if intent == "objection_expensive":
            if niche and niche_data:
                cq = niche_data.get("common_questions", {})
                if "how much does it cost" in cq:
                    return cq["how much does it cost"]
            return ("I understand budget concerns! Here's the reality:\n\n"
                    "💰 Starting at just ₹2,999/month (EMI available)\n"
                    "📈 That's less than 1 month's newspaper ad\n"
                    "🎯 If even ONE extra customer comes from your website, it's profitable\n"
                    "✅ No advance payment - pay only after you see the design\n\n"
                    "Think of it as an investment, not an expense! 🙏")

        if intent == "objection_no_need":
            if niche and niche_data:
                stats = niche_data.get("industry_stats", [])
                examples = niche_data.get("competitor_examples", [])
                resp = "I respect that your business is doing well! 🙏 But consider this:\n\n"
                for stat in stats[:2]:
                    resp += f"📊 {stat}\n"
                resp += "\nYour competitors are already online:\n"
                for ex in examples[:2]:
                    resp += f"🏆 {ex}\n"
                resp += "\nEvery day without a website, you're losing customers to them. Want to see a free demo? 🎨"
                return resp
            return ("Your business may be doing well, but 80% of customers now search online first. "
                    "Without a website, you're invisible to them. Competitors with websites are getting those customers. "
                    "Want to see how a website could help? 🙏")

        if intent == "objection_later":
            return ("Of course, no rush! 😊 But here's something to consider:\n\n"
                    "📱 Every day without a website = potential customers going to competitors\n"
                    "📊 Businesses that go online early dominate search results\n"
                    "🎯 The sooner you're online, the sooner you start getting leads\n\n"
                    "How about I send you a free audit report? No strings attached! 🙏")

        if intent == "growth":
            if niche and niche_data:
                cq = niche_data.get("common_questions", {})
                growth_key = [k for k in cq if "more" in k or "will i get" in k]
                if growth_key:
                    return cq[growth_key[0]]
                stats = niche_data.get("industry_stats", [])
                resp = "Here's the growth potential:\n\n"
                for stat in stats:
                    resp += f"📊 {stat}\n"
                resp += "\nWant to see a free demo of how this works for your business? 🚀"
                return resp
            return ("Businesses with websites see 3-5x more enquiries on average! 📈\n\n"
                    "The key growth drivers:\n"
                    "🌐 Found on Google by new customers\n"
                    "📱 24/7 lead capture\n"
                    "💬 WhatsApp integration for instant connection\n\n"
                    "What's your business type? I can share specific growth data! 🙏")

        return GENERAL_KNOWLEDGE["default"]

    def _generate_with_gemini(self, message: str, lead_data: Optional[Dict],
                              session_id: int) -> str:
        """Generate response using Gemini AI."""
        niche = lead_data.get("niche", "") if lead_data else ""
        niche_data = NICHE_KNOWLEDGE.get(niche, {})
        niche_label = niche_data.get("business_type", "business") if niche_data else "business"
        city = lead_data.get("city", "your city") if lead_data else "your city"
        name = lead_data.get("name", "") if lead_data else ""

        context = f"Business: {name}, Type: {niche_label}, City: {city}" if name else ""

        # Build conversation for Gemini
        history = []
        for msg in self.conversation_history.get(session_id, [])[-6:]:
            role = "user" if msg["role"] == "user" else "model"
            history.append({"role": role, "parts": [msg["content"]]})

        chat = self.model.start_chat(history=history)
        prompt = message
        if context and not history:
            prompt = f"[Context: {context}]\n\n{message}"

        response = chat.send_message(prompt)
        return response.text

    def get_history(self, session_id: int) -> List[Dict]:
        """Get conversation history for a session."""
        return self.conversation_history.get(session_id, [])

    def clear_history(self, session_id: int):
        """Clear conversation history for a session."""
        self.conversation_history.pop(session_id, None)