import os
import sys

# Add backend to path for imports
sys.path.insert(0, os.path.abspath("backend"))

# Fix for Windows asyncio NotImplementedError (needed for Playwright/subprocesses)
import asyncio
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from agents.hunter import HunterAgent

async def test_real_scraper():
    print("Starting Live Google Maps Scrape...")
    agent = HunterAgent()
    try:
        # Scrape 3 Live Leads from Delhi (Real Estate Niche)
        leads = await agent.run(cities=["Delhi"], niches=["real_estate"], max_per_combo=3)
        print("\nScraping Done! Found these LIVE businesses:")
        print("-" * 50)
        for i, lead in enumerate(leads):
            print(f"Lead {i+1}:")
            print(f"Name   : {lead.name}")
            print(f"Phone  : {lead.phone}")
            print(f"Address: {lead.address}")
            print(f"Rating : {lead.rating} ({lead.review_count} reviews)")
            print(f"Website: {lead.website} (Status: {lead.website_status})")
            print("-" * 50)
            
    except Exception as e:
        print(f"Error during scrape: {e}")

if __name__ == "__main__":
    asyncio.run(test_real_scraper())
