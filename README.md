# 🍽️ DealRadar — Restaurant Discount Aggregator

An AI-powered platform that aggregates **bank card deals and restaurant discounts** from multiple sources into one searchable dashboard, with an AI chatbot (**RadarBot**) that helps users find the best offer for their card.

## Overview

Bank cardholders miss discounts because offers are scattered across bank and restaurant websites. DealRadar scrapes live offers from **3 sources**, cleans and stores them in a cloud PostgreSQL database, and presents them in an interactive dashboard — so a user can pick their bank/card and instantly see where it saves money.

## How It Works

```
Scrapers (3 sources) ──► KNIME preprocessing ──► Neon PostgreSQL ──► Streamlit dashboard
                              │                                          │
                         n8n automation                          RadarBot AI chatbot
                         (scheduled runs)                        (Gemini 2.5 Flash)
```

## Tech Stack

- **Python** · **BeautifulSoup** (scraping) · **Selenium**
- **Neon PostgreSQL** (cloud-native database)
- **KNIME** (preprocessing) · **n8n Cloud** (workflow automation)
- **Streamlit Cloud** (dashboard) · **Gemini 2.5 Flash** (RadarBot chatbot)

## Repository Structure

| Path | Description |
|---|---|
| `scrapers/` | Offer scrapers for the source websites |
| `api/` | API layer over the offers database |
| `dashboard/` | Streamlit dashboard |
| `DealRadar_Report.pdf` | Full project report |

## Key Highlights

- Live offers scraped from 3 sources into Neon PostgreSQL
- Automated pipeline: KNIME preprocessing + n8n scheduled workflows
- RadarBot AI chatbot (Gemini 2.5 Flash) for conversational deal search
- Interactive dashboard deployed on Streamlit Cloud
- Scored **97/100** as a course project

---

Built by [Muhammad Adil Khan](https://github.com/adil-7t1) · BS Data Science, University of Central Punjab
