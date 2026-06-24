# 🎯 DealRadar — Pakistan's First Automated Restaurant Discount & Bank Card Intelligence System

> **Group 7 | Tools & Techniques for Data Science | UCP Lahore**  
> **Instructor:** Sir Rizwan

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-Streamlit-green)](https://dealradar-dashboard-majit6uccmxsm8fha46kop.streamlit.app/)
[![Flask API](https://img.shields.io/badge/Flask%20API-Railway-blue)](https://web-production-4ef2c.up.railway.app)
[![GitHub Actions](https://img.shields.io/badge/Automation-GitHub%20Actions-black)](https://github.com/adil-7t1/dealradar-scrapers)

---

## 📌 Project Overview

DealRadar is Pakistan's first automated restaurant discount and bank card intelligence platform. It aggregates **21,205+ verified deals** daily from 3 major sources across **4 cities**, **22 banks**, and **1,300+ restaurants** — and presents them through an interactive Streamlit dashboard with automated Gmail alerts and an AI chatbot.

**Problem:** Pakistani diners have no single platform to find which restaurants offer discounts on their specific bank card. Deals are scattered across 22+ bank apps, 3+ websites, and social media.

**Solution:** Fully automated pipeline — scrape → clean → store → serve → alert → visualize.

---

## 👥 Team Members & Contributions

| Member | Role | Responsibilities |
|--------|------|-----------------|
| **Ahmed Imtiaz** | Data Engineer | Web scrapers (KonsaCard, ProPakistani, WhatsOnSale), Neon PostgreSQL database schema & upload |
| **Adil Khan** | Frontend & Automation | Streamlit dashboard (6 pages), GitHub Actions daily CRON automation |
| **Soban Saqib** | Backend & ETL | Flask REST API (5 endpoints), KNIME ETL workflow, n8n Gmail alerts, n8n AI chatbot, Railway.app deployment |

---

## 🛠️ Tools & Technologies

| Tool | Purpose | Status |
|------|---------|--------|
| Python + BeautifulSoup | Web scraping from 3 sources | ✅ Used |
| KNIME | ETL pipeline — cleaning, dedup, normalization | ✅ Used |
| Neon PostgreSQL | Cloud database (21,205 records) | ✅ Used |
| Flask + pg8000 | REST API — 5 endpoints | ✅ Used |
| Streamlit | Interactive 6-page dashboard | ✅ Used |
| GitHub Actions | Daily scraping automation (replaces Airflow) | ✅ Used |
| n8n Cloud | Gmail alert workflow + AI chatbot | ✅ Used |
| Railway.app | Flask API deployment (replaces Docker) | ✅ Used |
| Streamlit Cloud | Dashboard deployment | ✅ Used |
| Apache Airflow | Scheduling | ⏭️ Replaced by GitHub Actions |
| Docker | Containerization | ⏭️ Replaced by Railway.app |

---

## 🏗️ System Architecture

```
DATA SOURCES
├── KonsaCard.pk          (1,237 restaurants, 19 banks)
├── ProPakistani.pk       (14 city/bank URL combinations)
└── WhatsOnSale.com.pk    (10 restaurants)
        ↓
    [Ahmed Imtiaz — BeautifulSoup Scrapers]
        ↓
RAW DATA (JSON)
├── konsacard_deals.json      (20,411 records)
├── propakistani_deals.json   (973 records)
└── whatsonsale_deals.json    (603 records)
        ↓
    [Soban Saqib — KNIME ETL Workflow]
        ↓
PROCESSED DATA
└── clean_deals.csv           (21,205 records, 16 columns)
        ↓
    [Ahmed Imtiaz — Neon PostgreSQL Upload]
        ↓
CLOUD DATABASE
└── Neon PostgreSQL — deals table (21,205 rows)
        ↓
    [Soban Saqib — Flask REST API on Railway.app]
        ↓
API ENDPOINTS
├── /api/deals
├── /api/best-deals
├── /api/metrics
├── /api/restaurants
└── /api/banks
        ↓
    [Adil Khan — Streamlit Dashboard]        [Soban Saqib — n8n Workflows]
        ↓                                            ↓
Live Dashboard                              Gmail Alert + AI Chatbot
(Streamlit Cloud)                           (n8n Cloud)
        ↑
    [Adil Khan — GitHub Actions CRON]
    Daily 8 AM PKT — fully automated
```

---

## 📁 Folder Structure

```
DealRadar/
├── scrapers/                          ← Ahmed Imtiaz
│   ├── konsacard_scraper.py           # Scrapes 1,237 restaurants from KonsaCard
│   ├── propakistani_scraper.py        # Scrapes 14 bank/city URLs from ProPakistani
│   ├── whatsonsale_scraper.py         # Scrapes 10 restaurants from WhatsOnSale
│   ├── json_to_csv.py                 # Converts raw JSON to CSV format
│   ├── save_clean_csv.py              # Merges and cleans all CSVs
│   ├── upload_to_neon.py              # Uploads clean data to Neon PostgreSQL
│   └── .github/
│       └── workflows/
│           └── scrape.yml             ← Adil Khan — Daily automation
│
├── api/                               ← Soban Saqib
│   ├── app.py                         # Flask REST API (5 endpoints)
│   ├── requirements.txt               # Flask, pg8000, flask-cors
│   └── Procfile                       # Railway.app deployment config
│
├── dashboard/                         ← Adil Khan
│   ├── app.py                         # Streamlit dashboard (6 pages)
│   └── requirements.txt               # streamlit, requests, pandas
│
├── knime/                             ← Soban Saqib
│   └── DealRadar_Cleaning.knwf        # KNIME ETL workflow
│
└── README.md                          # This file
```

---

## 🚀 Live URLs

| Service | URL |
|---------|-----|
| 🌐 Streamlit Dashboard | https://dealradar-dashboard-majit6uccmxsm8fha46kop.streamlit.app/ |
| ⚡ Flask API | https://web-production-4ef2c.up.railway.app |
| 🤖 AI Chatbot (RadarBot) | https://dearradar.app.n8n.cloud/webhook/569977c1-9728-4c1c-b793-9ebc6839a2be/chat |

---

## ⚙️ API Endpoints

```
GET /api/deals              → All deals (filter: city, bank, restaurant, limit)
GET /api/best-deals         → Top deals by discount % (filter: city, bank, card_type)
GET /api/metrics            → Summary stats (total deals, avg discount, etc.)
GET /api/restaurants        → All restaurants with deal counts
GET /api/banks              → All banks with deal counts and avg discount
```

**Example:**
```
https://web-production-4ef2c.up.railway.app/api/best-deals?bank=Meezan&city=Lahore&limit=10
https://web-production-4ef2c.up.railway.app/api/deals?restaurant=kfc&limit=5
```

---

## 🔧 Local Setup Instructions

### Prerequisites
- Python 3.10+
- Git

### 1. Clone Repositories

```bash
# Dashboard
git clone https://github.com/adil-7t1/dealradar-dashboard.git
cd dealradar-dashboard

# API
git clone https://github.com/adil-7t1/dealradar-api.git
cd dealradar-api
```

### 2. Install Dependencies

```bash
# Dashboard
pip install -r requirements.txt

# API
pip install -r requirements.txt
```

### 3. Run Streamlit Dashboard

```bash
cd dealradar-dashboard
streamlit run app.py
# Opens at http://localhost:8501
```

### 4. Run Flask API Locally

```bash
cd dealradar-api
# Set environment variable
set DATABASE_URL=your_neon_connection_string   # Windows
export DATABASE_URL=your_neon_connection_string # Linux/Mac

python app.py
# Runs at http://localhost:5000
```

### 5. Run Scrapers Manually

```bash
cd dealradar-scrapers
python konsacard_scraper.py      # ~10-15 min for all restaurants
python propakistani_scraper.py
python whatsonsale_scraper.py
python json_to_csv.py
python save_clean_csv.py
python upload_to_neon.py
```

---

## 📊 Data Summary

| Source | Records | Key Fields |
|--------|---------|-----------|
| KonsaCard.pk | 20,411 | restaurant, bank, card, discount%, cities, valid_days |
| ProPakistani.pk | 973 | city, bank, deal_text, discount% |
| WhatsOnSale.com.pk | 603 | restaurant, deal_text |
| **After KNIME ETL** | **21,205** | **16 standardized columns** |

**Cities covered:** Lahore (2,179) · Karachi (1,933) · Islamabad (756) · Faisalabad (8)  
**Banks covered:** 22 unique banks  
**Avg discount:** 22.9% · **Best discount:** 65%

---

## 🔄 Automation (GitHub Actions)

Automated daily pipeline runs at **8:00 AM Pakistan Standard Time (3:00 AM UTC)**:

```yaml
# .github/workflows/scrape.yml
schedule:
  - cron: '0 3 * * *'   # Daily 8 AM PKT

Steps:
1. Run KonsaCard scraper
2. Run ProPakistani scraper
3. Run WhatsOnSale scraper
4. Convert JSON → CSV
5. Clean and merge data
6. Upload to Neon PostgreSQL
```

> **Note:** Apache Airflow was replaced by GitHub Actions — simpler, free, no server required, integrates directly with our existing repository.

---

## 📧 n8n Automation Workflows

**Workflow 1 — Daily Gmail Alert:**
- Schedule Trigger (3 AM UTC) → HTTP Request (Flask API) → Gmail Send
- Sends top restaurant deals every morning automatically

**Workflow 2 — AI Chatbot (RadarBot):**
- Chat Trigger (public URL) → AI Agent (Gemini 2.0 Flash) → Response
- Users can ask deal queries in Urdu or English

---

## 🗄️ Database Schema

```sql
CREATE TABLE deals (
    id               SERIAL PRIMARY KEY,
    source           VARCHAR(50),
    restaurant_name  TEXT,
    bank             TEXT,
    card             TEXT,
    card_type        VARCHAR(20),
    discount_pct     FLOAT,
    savings_pkr      FLOAT,
    cap              TEXT,
    valid_days       TEXT,
    order_type       TEXT,
    cities           TEXT,
    offer_details    TEXT,
    source_url       TEXT,
    scraped_at       TIMESTAMP,
    restaurant_name_clean TEXT,
    deal_type        VARCHAR(30)
);
```

**Database:** Neon.tech (Serverless PostgreSQL)  
**Connection:** Pooler URL (port 5432 may be blocked by some ISPs — use pooler string)

---

## 📱 Dashboard Pages

| Page | Description |
|------|-------------|
| 📊 Dashboard | KPIs, top banks chart, city distribution |
| 🔥 Best Deals | Filter by city, bank, card type, min discount % |
| 🏦 Bank Intel | Market share matrix, leaderboard, comparison table |
| 🍽️ Resto Explorer | Search 1,300+ restaurants by name |
| 🎯 Recommendations | Personalized deals by bank + city |
| 🤖 AI Assistant | RadarBot — n8n + Gemini AI chatbot |

---

## ⚠️ Known Issues & Troubleshooting

| Issue | Cause | Fix |
|-------|-------|-----|
| PostgreSQL port 5432 blocked | Home ISP firewall | Use mobile hotspot or Neon pooler URL |
| psycopg2 fails on Railway | Linux binary dependency | Use pg8000 driver instead |
| AI chatbot rate limit | Groq/Gemini free tier limits | Switch model or wait 1 minute |
| Sidebar not visible on Streamlit Cloud | Wide layout CSS | Use horizontal top navigation |

---

## 🚢 Deployment

| Service | Platform | URL |
|---------|---------|-----|
| Flask API | Railway.app (auto-deploy) | web-production-4ef2c.up.railway.app |
| Dashboard | Streamlit Cloud (auto-deploy) | dealradar-dashboard-majit6uccmxsm8fha46kop.streamlit.app |
| Database | Neon.tech (serverless) | ep-restless-water-ad6r1oqe.neon.tech |
| Automation | GitHub Actions (CRON) | adil-7t1/dealradar-scrapers |
| AI/Alerts | n8n Cloud | dearradar.app.n8n.cloud |

> **Docker Note:** Docker was not used. Railway.app handles containerization automatically for Flask API. All services are cloud-deployed without requiring local Docker setup.

---

## 📚 References & Data Sources

- [KonsaCard.pk](https://konsacard.pk) — Primary bank card deal source
- [ProPakistani.pk](https://propakistani.pk/tools/cards/discounts/) — Bank discount listings
- [WhatsOnSale.com.pk](https://whatsonsale.com.pk) — Restaurant deal listings
- [Neon.tech](https://neon.tech) — Serverless PostgreSQL
- [Railway.app](https://railway.app) — Flask API deployment
- [Streamlit Cloud](https://streamlit.io/cloud) — Dashboard deployment
- [n8n Cloud](https://n8n.io) — Workflow automation
- [Groq API](https://console.groq.com) — LLM for AI chatbot

---

*DealRadar — Group 7 | BS Data Science | UCP Lahore | Tools & Techniques for Data Science*
