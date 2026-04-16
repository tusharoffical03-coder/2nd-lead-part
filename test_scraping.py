import asyncio
import sys
import os
from pathlib import Path

# Add backend to path
sys.path.append(str(Path(__file__).parent / "backend"))

from backend.agents.hunter import HunterAgent

async def test_hunter():
    print("Testing Hunter Agent (Google Maps Scraper)...")
    agent = HunterAgent()
    try:
        # We'll just test the initialization and a single query to see if it works without API
        print("Initializing browser...")
        await agent.init_browser()
        
        print("Searching for 'coaching in Delhi'...")
        # We don't want to scrape 50 leads, just check if it can load the page and find 1-2
        leads = await agent.scrape_city_niche("Delhi", "coaching", max_results=2)
        
        print(f"Found {len(leads)} leads!")
        for lead in leads:
            print(f"  - {lead.name} | {lead.phone} | {lead.website_status}")
            
    except Exception as e:
        print(f"Test failed: {e}")
    finally:
        await agent.close_browser()

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(test_hunter())
