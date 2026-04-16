# 🇮🇳 India LeadFlow AI — Autonomous Sales Engine

A specialized AI-powered system for the Indian market to find, analyze, and convert offline businesses (Skin Doctors, Real Estate, Coaching) into web design clients.

## 🏗️ Architecture

### The 4-Agent Swarm

| Agent             | Role             | Description                                                                        |
| ----------------- | ---------------- | ---------------------------------------------------------------------------------- |
| **Hunter**        | Maps Scraper     | Scrapes Google Maps for Indian businesses with no website or insecure (HTTP) links |
| **Auditor**       | Website Analyzer | Checks mobile responsiveness, page speed, WhatsApp buttons, booking forms          |
| **Closer**        | Sales Expert     | Generates personalized WhatsApp/SMS/Email outreach with Hindi-English mix          |
| **Retention Bot** | Chat Assistant   | Interactive chatbot that understands business niches and answers questions         |

### Tech Stack

- **Frontend**: React + Vite + Tailwind CSS (Dark Glassmorphism UI)
- **Backend**: Python FastAPI
- **AI Brain**: Gemini 1.5 Flash
- **Database**: SQLite + SQLAlchemy
- **Scraper**: Playwright (Headless browser)

---

## 🚀 How to Run the Project

### Prerequisites

- Python 3.10+ installed
- Node.js 18+ installed
- Gemini API key (get from https://aistudio.google.com/apikey)

### Step 1: Setup Backend

Open a terminal and run:

```bash
# Navigate to backend folder
cd "C:\Users\tushar tyagi\Desktop\india-leadflow-ai\backend"

# Install Python dependencies (one-time only)
pip install fastapi uvicorn sqlalchemy pydantic google-generativeai playwright python-dotenv httpx

# Install Playwright browser (one-time only)
playwright install chromium

# Add your Gemini API key to .env file
# Edit backend/.env and replace YOUR_GEMINI_API_KEY_HERE with your actual key
```

### Step 2: Start Backend Server

```bash
# From the backend folder, run:
python main.py
```

You should see:

```
🚀 India LeadFlow AI Backend Started
📊 Dashboard: http://localhost:8000/docs
```

### Step 3: Start Frontend Server

Open a **new** terminal and run:

```bash
# Navigate to frontend folder
cd "C:\Users\tushar tyagi\Desktop\india-leadflow-ai\frontend"

# Install Node dependencies (one-time only)
npm install

# Start the dev server
npm run dev
```

You should see:

```
➜  Local:   http://localhost:5173/
```

### Step 4: Open the Dashboard

Open your browser and go to: **http://localhost:5173**

---

## 📖 How to Use

### 1. Load Demo Leads

- Click **"🚀 Demo Hunt"** button on the dashboard to load 15 sample Indian business leads
- Or use **"🔍 Hunt"** to configure custom city/niche searches

### 2. Audit Websites

- Click the **audit icon** on any lead to analyze their website
- Or click **"🔍 Audit All"** to audit all leads at once
- Health scores (0-100) will appear showing digital presence quality

### 3. Generate Outreach

- Click the **WhatsApp icon** on any lead to generate AI-personalized messages
- Or click **"📧 Generate All"** for bulk outreach generation
- Messages include Hindi-English mix tailored to the business niche

### 4. Chat with Retention Bot

- Use the **💬 Chat** panel on the right side
- Ask questions like "How will a website help my coaching center?"
- The bot understands business niches and provides industry-specific advice

### 5. Export Data

- Click **"📥 Export CSV"** to download lead data as Excel-ready CSV
- Use filters to export specific niches, cities, or outreach statuses

---

## 🌐 API Endpoints

| Method | Endpoint             | Description                     |
| ------ | -------------------- | ------------------------------- |
| GET    | `/api/health`        | Health check                    |
| GET    | `/api/stats`         | Dashboard statistics            |
| GET    | `/api/leads`         | List leads with filters         |
| GET    | `/api/leads/{id}`    | Get specific lead               |
| PUT    | `/api/leads/{id}`    | Update lead                     |
| DELETE | `/api/leads/{id}`    | Delete lead                     |
| POST   | `/api/hunt`          | Start Google Maps scrape        |
| POST   | `/api/hunt/demo`     | Load demo leads                 |
| POST   | `/api/audit/{id}`    | Audit a lead's website          |
| POST   | `/api/audit/all`     | Audit all unaudited leads       |
| POST   | `/api/outreach/{id}` | Generate outreach for a lead    |
| POST   | `/api/outreach/bulk` | Generate outreach for all leads |
| POST   | `/api/chat`          | Chat with Retention Bot         |
| GET    | `/api/export/csv`    | Export leads as CSV             |
| GET    | `/api/map/leads`     | Get leads for map display       |

API docs available at: **http://localhost:8000/docs**

---

## 📁 Project Structure

```
india-leadflow-ai/
├── backend/
│   ├── main.py              # FastAPI server & all API routes
│   ├── database.py          # SQLAlchemy models & DB setup
│   ├── .env                 # Gemini API key config
│   ├── requirements.txt     # Python dependencies
│   ├── pyrightconfig.json   # Python type checking config
│   └── agents/
│       ├── __init__.py      # Agent exports
│       ├── hunter.py        # Agent A: Maps Scraper
│       ├── auditor.py       # Agent B: Website Analyzer
│       ├── closer.py        # Agent C: Sales Expert
│       └── retention.py     # Agent D: Chat Assistant
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── index.html
│   └── src/
│       ├── main.jsx
│       ├── index.css
│       ├── api.js           # API client
│       └── App.jsx          # Main dashboard UI
├── .vscode/
│   └── settings.json        # VS Code config (disables CSS warnings)
└── README.md
```

---

## ⚠️ Notes

- The `google.generativeai` package deprecation warning is harmless — it still works fine
- The `on_event` deprecation warning in FastAPI is also harmless
- For real Google Maps scraping, Playwright needs Chromium installed (`playwright install chromium`)
- The demo hunt works without any browser — use it to test the full workflow
- CSS `@tailwind` and `@apply` warnings in VS Code are suppressed via `.vscode/settings.json`
