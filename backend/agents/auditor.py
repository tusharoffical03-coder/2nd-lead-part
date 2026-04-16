"""Agent B: The Auditor - Website Analyzer for Indian businesses.

Analyzes existing websites for mobile responsiveness, page speed,
WhatsApp chat buttons, booking/lead forms, and niche-specific features.
"""
import asyncio
import re
import logging
import time
from typing import Dict, Optional, List
from dataclasses import dataclass

import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


@dataclass
class AuditResult:
    """Result of a website audit."""
    health_score: int = 0  # 0-100
    mobile_friendly: bool = False
    page_speed_score: int = 0
    has_whatsapp: bool = False
    has_booking_form: bool = False
    has_course_list: bool = False  # coaching specific
    has_online_appointments: bool = False  # doctor specific
    audit_notes: str = ""
    load_time_ms: float = 0.0


class AuditorAgent:
    """Agent B: Audits business websites for digital presence quality."""

    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=15.0,
            follow_redirects=True,
            headers={
                "User-Agent": "Mozilla/5.0 (Linux; Android 10; SM-G973F) AppleWebKit/537.36 "
                              "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
            }
        )

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()

    async def fetch_page(self, url: str) -> Optional[tuple]:
        """Fetch a page and return (html, load_time_ms, status_code)."""
        try:
            start = time.time()
            response = await self.client.get(url)
            load_time = (time.time() - start) * 1000
            return response.text, load_time, response.status_code
        except Exception as e:
            logger.warning(f"Failed to fetch {url}: {e}")
            return None

    def _check_mobile_friendly(self, html: str, soup: BeautifulSoup) -> bool:
        """Check if the website is mobile-friendly."""
        # Check viewport meta tag
        viewport = soup.find("meta", attrs={"name": "viewport"})
        if viewport and viewport.get("content"):
            content = viewport.get("content", "").lower()
            if "width=device-width" in content or "initial-scale" in content:
                return True
        
        # Check for responsive CSS frameworks
        if any(cls in html for cls in ["bootstrap", "tailwind", "foundation", "bulma"]):
            return True
        
        # Check for media queries
        if "@media" in html and ("max-width" in html or "min-width" in html):
            return True
        
        return False

    def _check_whatsapp(self, html: str, soup: BeautifulSoup) -> bool:
        """Check if the website has a WhatsApp chat button."""
        html_lower = html.lower()
        
        # Check for WhatsApp links
        if "wa.me/" in html_lower or "whatsapp.com/" in html_lower:
            return True
        if "api.whatsapp.com" in html_lower:
            return True
        
        # Check for WhatsApp in href
        links = soup.find_all("a", href=True)
        for link in links:
            href = link["href"].lower()
            if "whatsapp" in href or "wa.me" in href:
                return True
        
        # Check for WhatsApp icons/buttons
        whatsapp_selectors = [
            "[class*='whatsapp']", "[id*='whatsapp']",
            "[class*='wa-float']", "[class*='whatsapp-float']",
            "img[alt*='whatsapp' i]", "img[alt*='chat' i]"
        ]
        for selector in whatsapp_selectors:
            if soup.select_one(selector):
                return True
        
        return False

    def _check_booking_form(self, html: str, soup: BeautifulSoup) -> bool:
        """Check if the website has a booking or lead form."""
        # Check for form elements
        forms = soup.find_all("form")
        if forms:
            for form in forms:
                form_text = str(form).lower()
                # Check for booking-related forms
                booking_keywords = [
                    "book", "appointment", "schedule", "enquiry", "inquiry",
                    "contact", "callback", "register", "sign up", "enroll",
                    "consultation", "demo", "quote"
                ]
                if any(kw in form_text for kw in booking_keywords):
                    return True
        
        # Check for third-party booking widgets
        booking_widgets = [
            "calendly", "acuity", "bookfresh", "setmore", "square",
            "fresha", "vagaro", "mindbody", "zoho", "hubspot", "typeform"
        ]
        html_lower = html.lower()
        if any(widget in html_lower for widget in booking_widgets):
            return True
        
        # Check for CTA buttons
        cta_keywords = ["book now", "get quote", "contact us", "enquire now", 
                        "schedule", "free consultation", "call back"]
        buttons = soup.find_all(["button", "a"])
        for btn in buttons:
            btn_text = btn.get_text(strip=True).lower()
            if any(kw in btn_text for kw in cta_keywords):
                return True
        
        return False

    def _check_course_list(self, html: str, soup: BeautifulSoup) -> bool:
        """Check if a coaching center has course listings (niche-specific)."""
        html_lower = html.lower()
        
        # Check for course-related sections
        course_keywords = [
            "courses", "programs", "our courses", "course list",
            "training programs", "curriculum", "syllabus",
            "batch details", "fee structure", "admission"
        ]
        
        # Check headings and sections
        headings = soup.find_all(["h1", "h2", "h3", "h4"])
        for heading in headings:
            heading_text = heading.get_text(strip=True).lower()
            if any(kw in heading_text for kw in course_keywords):
                return True
        
        # Check for course cards/sections
        course_selectors = [
            "[class*='course']", "[id*='course']",
            "[class*='program']", "[class*='batch']"
        ]
        for selector in course_selectors:
            if soup.select_one(selector):
                return True
        
        return False

    def _check_online_appointments(self, html: str, soup: BeautifulSoup) -> bool:
        """Check if a doctor's clinic has online appointment booking (niche-specific)."""
        html_lower = html.lower()
        
        # Check for appointment-related features
        appointment_keywords = [
            "book appointment", "online appointment", "schedule visit",
            "book consultation", "teleconsult", "tele-consult",
            "video consult", "online booking", "appointment form"
        ]
        
        # Check all text content
        for keyword in appointment_keywords:
            if keyword in html_lower:
                return True
        
        # Check for medical booking platforms
        medical_platforms = [
            "practo", "lybrate", "doctify", "zocdoc",
            "apollo", "mfine", "consulto", "healthplix"
        ]
        if any(platform in html_lower for platform in medical_platforms):
            return True
        
        # Check buttons and links
        action_elements = soup.find_all(["button", "a"])
        for el in action_elements:
            el_text = el.get_text(strip=True).lower()
            if any(kw in el_text for kw in ["appointment", "book", "consult"]):
                return True
        
        return False

    def _calculate_health_score(self, result: AuditResult) -> int:
        """Calculate overall digital health score (0-100)."""
        score = 0
        
        # Mobile friendliness (25 points)
        if result.mobile_friendly:
            score += 25
        
        # Page speed (25 points) - based on load time
        if result.load_time_ms > 0:
            if result.load_time_ms < 1000:
                score += 25
            elif result.load_time_ms < 2000:
                score += 20
            elif result.load_time_ms < 3000:
                score += 15
            elif result.load_time_ms < 5000:
                score += 10
            else:
                score += 5
        
        # WhatsApp integration (20 points)
        if result.has_whatsapp:
            score += 20
        
        # Booking/Lead form (20 points)
        if result.has_booking_form:
            score += 20
        
        # Niche-specific features (10 points)
        if result.has_course_list or result.has_online_appointments:
            score += 10
        
        return min(score, 100)

    async def audit_website(self, url: str, niche: str = "") -> AuditResult:
        """Audit a business website and return a health score."""
        result = AuditResult()
        
        if not url:
            result.health_score = 0
            result.audit_notes = "No website found. Critical: Business is invisible online."
            return result
        
        # Normalize URL
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        
        # Fetch the page
        fetch_result = await self.fetch_page(url)
        if not fetch_result:
            result.health_score = 5
            result.audit_notes = "Website could not be reached. May be down or broken."
            return result
        
        html, load_time, status_code = fetch_result
        result.load_time_ms = load_time
        
        # Parse HTML
        soup = BeautifulSoup(html, "lxml")
        
        # Run all checks
        result.mobile_friendly = self._check_mobile_friendly(html, soup)
        result.has_whatsapp = self._check_whatsapp(html, soup)
        result.has_booking_form = self._check_booking_form(html, soup)
        
        # Niche-specific checks
        if niche == "coaching":
            result.has_course_list = self._check_course_list(html, soup)
        elif niche == "skin_doctor":
            result.has_online_appointments = self._check_online_appointments(html, soup)
        elif niche == "real_estate":
            # Real estate: check for property listings
            result.has_booking_form = result.has_booking_form or self._check_booking_form(html, soup)
        
        # Calculate page speed score
        if load_time < 1000:
            result.page_speed_score = 90
        elif load_time < 2000:
            result.page_speed_score = 70
        elif load_time < 3000:
            result.page_speed_score = 50
        elif load_time < 5000:
            result.page_speed_score = 30
        else:
            result.page_speed_score = 10
        
        # Calculate health score
        result.health_score = self._calculate_health_score(result)
        
        # Generate audit notes
        notes = []
        if not result.mobile_friendly:
            notes.append("❌ Not mobile-friendly (70%+ Indian users browse on mobile)")
        if result.load_time_ms > 3000:
            notes.append(f"⚠️ Slow load time ({result.load_time_ms:.0f}ms)")
        if not result.has_whatsapp:
            notes.append("❌ No WhatsApp chat button (essential for Indian businesses)")
        if not result.has_booking_form:
            notes.append("❌ No booking/lead form")
        if niche == "coaching" and not result.has_course_list:
            notes.append("❌ No course listings visible")
        if niche == "skin_doctor" and not result.has_online_appointments:
            notes.append("❌ No online appointment booking")
        
        if not notes:
            notes.append("✅ Good digital presence")
        
        result.audit_notes = " | ".join(notes)
        
        logger.info(f"Audited {url}: Score={result.health_score}, Notes={result.audit_notes}")
        return result

    async def audit_leads(self, leads: list) -> list:
        """Audit multiple leads and return updated leads with health scores."""
        for lead in leads:
            if lead.website:
                result = await self.audit_website(lead.website, lead.niche)
                lead.health_score = result.health_score
                lead.mobile_friendly = result.mobile_friendly
                lead.page_speed_score = result.page_speed_score
                lead.has_whatsapp = result.has_whatsapp
                lead.has_booking_form = result.has_booking_form
                lead.has_course_list = result.has_course_list
                lead.has_online_appointments = result.has_online_appointments
                lead.audit_notes = result.audit_notes
            else:
                lead.health_score = 0
                lead.audit_notes = "No website found. Critical: Business is invisible online."
            
            # Small delay between audits
            await asyncio.sleep(1)
        
        return leads


# Standalone test
if __name__ == "__main__":
    import sys
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
    logging.basicConfig(level=logging.INFO)
    agent = AuditorAgent()
    
    async def test():
        result = await agent.audit_website("https://example.com", "coaching")
        print(f"Health Score: {result.health_score}")
        print(f"Mobile Friendly: {result.mobile_friendly}")
        print(f"Has WhatsApp: {result.has_whatsapp}")
        print(f"Notes: {result.audit_notes}")
        await agent.close()
    
    asyncio.run(test())