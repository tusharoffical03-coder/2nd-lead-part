# India LeadFlow AI 🚀

Autonomous Sales Engine designed for the Indian market. This project uses a 4-agent swarm to find leads, audit their digital presence, generate personalized outreach, and handle customer retention via AI chat.

## 🌟 Swarm Architecture

1.  **Agent A: The Hunter (Scraper)** - Deep-scrapes Google Maps for Indian businesses (Skin Doctors, Real Estate, Coaching) with no website or insecure (HTTP) links.
2.  **Agent B: The Auditor (Analyzer)** - Analyzes websites for mobile responsiveness, page speed, WhatsApp integration, and niche features.
3.  **Agent C: The Closer (Sales)** - Drafts personalized Hinglish outreach messages for WhatsApp, SMS, and Email.
4.  **Agent D: The Retention Bot (Chat)** - An interactive Hinglish chatbot to answer business-specific queries and handle objections.

## 🛠️ Tech Stack

-   **Frontend:** React, Vite, Tailwind CSS, Lucide React, Recharts, Leaflet.
-   **Backend:** FastAPI, SQLAlchemy, SQLite, Playwright, BeautifulSoup4.
-   **AI:** Google Gemini API (optional but recommended for better personalization).

## 🚀 Quick Start

### 1. Backend Setup
```bash
cd backend
pip install -r requirements.txt
playwright install chromium
# (Optional) Create .env with GEMINI_API_KEY=your_key
uvicorn main:app --reload
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### 3. Seed Data (Optional)
If you want to test with mock data instead of live scraping:
```bash
# From the root directory
python seed_data.py
```

## 📈 Features

-   **Live Google Maps Scraping:** Find real businesses in any Indian city.
-   **Automated Audits:** Get a "Health Score" for any business website.
-   **Hinglish AI Outreach:** Messages that feel personal to Indian business owners.
-   **Interactive Dashboard:** View leads on a map and track conversion stats.
-   **Lead Export:** Download your leads as CSV.

## 📝 License
MIT
