"""Agent A: The Hunter - Google Maps Scraper for Indian businesses.

Deep-scrapes Google Maps for Indian cities, filtering for businesses
with no website or insecure (HTTP) links.
"""
import asyncio
import sys

# Fix for Windows asyncio NotImplementedError (needed for Playwright/subprocesses)
if sys.platform == 'win32':
    try:
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    except Exception:
        pass

import re
import logging
from typing import List, Dict, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

# Indian cities to target
TARGET_CITIES = [
    "Delhi", "Mumbai", "Bangalore", "Hyderabad", "Chennai",
    "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Lucknow",
    "Chandigarh", "Indore", "Bhopal", "Kochi", "Nagpur"
]

# Niche-specific search queries
NICHE_QUERIES = {
    "skin_doctor": [
        "skin doctor clinic", "dermatologist", "skin specialist",
        "cosmetologist", "hair clinic", "skin care center"
    ],
    "real_estate": [
        "real estate agent", "property dealer", "real estate agency",
        "property consultant", "flat broker", "land dealer"
    ],
    "coaching": [
        "coaching center", "tuition center", "training institute",
        "exam preparation", "IIT coaching", "UPSC coaching",
        "computer training", "spoken english class"
    ]
}


@dataclass
class ScrapedLead:
    """A lead scraped from Google Maps."""
    name: str
    phone: str = ""
    address: str = ""
    city: str = ""
    niche: str = ""
    rating: float = 0.0
    review_count: int = 0
    website: Optional[str] = None
    website_status: str = "no_website"  # no_website, insecure, secure
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class HunterAgent:
    """Agent A: Hunts for businesses on Google Maps."""

    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None

    async def init_browser(self):
        """Initialize Playwright browser."""
        try:
            from playwright.async_api import async_playwright
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(
                headless=True,
                args=['--no-sandbox', '--disable-setuid-sandbox']
            )
            self.context = await self.browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            self.page = await self.context.new_page()
            logger.info("Hunter browser initialized")
        except Exception as e:
            logger.error(f"Failed to init browser: {e}")
            raise

    async def close_browser(self):
        """Close the browser."""
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()

    def _check_website_status(self, url: Optional[str]) -> str:
        """Check if website is missing, insecure (HTTP), or secure (HTTPS)."""
        if not url:
            return "no_website"
        if url.startswith("http://"):
            return "insecure"
        if url.startswith("https://"):
            return "secure"
        return "no_website"

    async def _scroll_results(self, page, max_scrolls: int = 10):
        """Scroll through Maps results to load more businesses."""
        for i in range(max_scrolls):
            try:
                await page.evaluate("""
                    const scrollContainer = document.querySelector('div[role="feed"]');
                    if (scrollContainer) {
                        scrollContainer.scrollTop = scrollContainer.scrollHeight;
                    }
                """)
                await asyncio.sleep(2)
            except Exception:
                break

    async def _extract_leads_from_page(self, page, city: str, niche: str) -> List[ScrapedLead]:
        """Extract lead data from the current Maps results page."""
        leads = []

        try:
            # Wait for results to load
            await page.wait_for_selector(".Nv2PK", timeout=10000)

            # Get all result cards
            cards = await page.query_selector_all(".Nv2PK")
            logger.info(f"Found {len(cards)} result cards")

            for card in cards:
                try:
                    lead = await self._extract_lead_from_card(card, city, niche)
                    if lead and lead.name:
                        leads.append(lead)
                except Exception as e:
                    logger.warning(f"Error extracting card: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error extracting leads: {e}")

        return leads

    async def _extract_lead_from_card(self, card, city: str, niche: str) -> Optional[ScrapedLead]:
        """Extract lead data from a single result card."""
        lead = ScrapedLead(name="", city=city, niche=niche)

        try:
            # Name
            name_el = await card.query_selector(".fontHeadlineSmall, .qBF1Pd")
            if name_el:
                lead.name = (await name_el.inner_text()).strip()

            # Fallback for name from aria-label
            if not lead.name:
                link_el = await card.query_selector("a.hfpxzc")
                if link_el:
                    aria_label = await link_el.get_attribute("aria-label")
                    if aria_label:
                        lead.name = aria_label.strip()

            # Rating
            rating_el = await card.query_selector(".MW4etd")
            if rating_el:
                rating_text = (await rating_el.inner_text()).strip()
                try:
                    lead.rating = float(rating_text)
                except ValueError:
                    pass

            # Review count
            review_el = await card.query_selector(".UY7F9")
            if review_el:
                review_text = (await review_el.inner_text()).strip()
                numbers = re.findall(r'\d+', review_text)
                if numbers:
                    lead.review_count = int(numbers[0])

            # Address
            address_el = await card.query_selector("span[style*='color']")
            if not address_el:
                address_el = await card.query_selector(".W4Efsd:last-child span:first-child")
            if address_el:
                lead.address = (await address_el.inner_text()).strip()

            # Phone - click to expand details
            phone_el = await card.query_selector(".UsdlK")
            if phone_el:
                phone_text = (await phone_el.inner_text()).strip()
                # Clean Indian phone number
                phone_clean = re.sub(r'[^\d+]', '', phone_text)
                if len(phone_clean) >= 10:
                    lead.phone = phone_clean

            # Website
            website_el = await card.query_selector("a[data-tooltip='Open website']")
            if not website_el:
                website_el = await card.query_selector("a.lcrxfd")
            if not website_el:
                website_el = await card.query_selector('a[aria-label*="website"]')

            if website_el:
                href = await website_el.get_attribute("href")
                if href:
                    lead.website = href
                    lead.website_status = self._check_website_status(href)

            # Try clicking the card for more details
            try:
                link_el = await card.query_selector("a.hfpxzc")
                if link_el:
                    href = await link_el.get_attribute("href")
                    # Extract coordinates from URL if available
                    if href:
                        coord_match = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', href)
                        if coord_match:
                            lead.latitude = float(coord_match.group(1))
                            lead.longitude = float(coord_match.group(2))
            except Exception:
                pass

        except Exception as e:
            logger.warning(f"Error parsing card: {e}")

        return lead

    async def scrape_city_niche(self, city: str, niche: str, max_results: int = 50) -> List[ScrapedLead]:
        """Scrape businesses for a specific city and niche."""
        all_leads = []
        queries = NICHE_QUERIES.get(niche, [niche])

        for query in queries:
            search_term = f"{query} in {city} India"
            logger.info(f"Hunting: {search_term}")

            try:
                # Navigate to Google Maps
                await self.page.goto(
                    f"https://www.google.com/maps/search/{search_term.replace(' ', '+')}",
                    wait_until="domcontentloaded",
                    timeout=30000
                )

                # Wait for results
                try:
                    await self.page.wait_for_selector(".Nv2PK", timeout=15000)
                except Exception:
                    logger.warning(f"Timeout waiting for results for {search_term}")

                # Scroll to load more results
                await self._scroll_results(self.page, max_scrolls=5)

                # Extract leads
                leads = await self._extract_leads_from_page(self.page, city, niche)

                # Filter: only keep businesses with no website or insecure website
                filtered_leads = [
                    l for l in leads
                    if l.website_status in ("no_website", "insecure")
                ]

                all_leads.extend(filtered_leads)
                logger.info(f"Found {len(filtered_leads)} leads (from {len(leads)} total)")

                # Respect rate limits
                await asyncio.sleep(5)

                if len(all_leads) >= max_results:
                    break

            except Exception as e:
                logger.error(f"Error scraping {search_term}: {e}")
                continue

        # Deduplicate by name+phone
        seen = set()
        unique_leads = []
        for lead in all_leads:
            key = f"{lead.name}_{lead.phone}"
            if key not in seen:
                seen.add(key)
                unique_leads.append(lead)

        return unique_leads[:max_results]

    async def run(self, cities: List[str] = None, niches: List[str] = None,
                  max_per_combo: int = 30) -> List[ScrapedLead]:
        """Main entry point for the Hunter agent."""
        cities = cities or TARGET_CITIES[:3]  # Default to top 3 cities
        niches = niches or list(NICHE_QUERIES.keys())

        await self.init_browser()

        all_leads = []
        try:
            for city in cities:
                for niche in niches:
                    logger.info(f"=== Hunting {niche} in {city} ===")
                    leads = await self.scrape_city_niche(city, niche, max_per_combo)
                    all_leads.extend(leads)
                    logger.info(f"Total leads so far: {len(all_leads)}")
        finally:
            await self.close_browser()

        logger.info(f"Hunt complete! Total leads: {len(all_leads)}")
        return all_leads


# Standalone test
if __name__ == "__main__":
    import sys
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    logging.basicConfig(level=logging.INFO)
    agent = HunterAgent()
    leads = asyncio.run(agent.run(cities=["Delhi"], niches=["coaching"], max_per_combo=10))
    for lead in leads:
        print(f"{lead.name} | {lead.phone} | {lead.website_status} | {lead.address}")