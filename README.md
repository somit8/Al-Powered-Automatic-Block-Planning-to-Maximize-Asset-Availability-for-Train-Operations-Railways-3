# COMPASS — Coordinated Optimal Maintenance Planning & Automated Scheduling System

**Smart India Hackathon (SIH 2026) — Problem Statement 26027**  
*AI-Powered Automatic Block Planning to Maximize Asset Availability for Train Operations on Indian Railways.*

---

## 🧭 Overview

Indian Railways operates one of the world's most dense rail networks. Maintenance across **Engineering (Civil/P-Way)**, **S&T (Signals & Telecom)**, and **TRD (Traction Electrical/OHE)** is traditionally requested and planned in departmental silos, causing fragmented traffic blocks, lost capacity, and passenger train delays.

**COMPASS** is an integrated AI-assisted mathematical scheduling platform that:
1. **Unifies Maintenance Requests**: Ingests cross-departmental requirements into a single coordinated pipeline.
2. **AI Priority Scoring**: Predicts and ranks asset degradation urgency using Machine Learning (Random Forest / XGBoost) with an explainable rule-based fallback.
3. **Shadow Corridor & Joint Bundling**: Discovers spatial-temporal synergies where multiple departments can co-work within a single consolidated block window.
4. **CP-SAT Mathematical Optimization**: Utilizes Google OR-Tools constraint programming to generate collision-free block schedules with train timetable protection.
5. **Real-time What-If Replanning**: Dynamically adjusts to rail fractures, breakdown overruns, or operational emergencies within seconds.

---

## 📁 Monorepo Structure

```
compass/
├── frontend/          # Next.js 14/15, TypeScript, Tailwind CSS, Lucide Icons
├── backend/           # Python, FastAPI, Uvicorn, Google OR-Tools CP-SAT
├── database/          # Supabase / PostgreSQL schema definitions and migrations
├── datasets/          # Realistic synthetic Indian Railways corridor (GZB-ALJN HDN-1 trunk route)
├── simulator/         # Real-time train tracking & disruption event simulator
├── tests/             # End-to-end integration & validation test suites
├── docs/              # Architecture diagrams, SIH design specs, mathematical models
├── scripts/           # Development startup and deployment scripts
└── README.md          # Project documentation
```

---

## ⚡ Quick Start

### 1. Backend (FastAPI + OR-Tools)
```bash
cd backend
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
- API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)
- Health Check: [http://localhost:8000/api/health](http://localhost:8000/api/health)

### 2. Frontend (Next.js)
```bash
cd frontend
npm install
npm run dev
```
- Dashboard: [http://localhost:3000](http://localhost:3000)

---

## 🛡️ Disclaimer
*This is an academic/hackathon prototype developed for Smart India Hackathon 2026. All corridor topologies, train schedules, and asset logs use synthetic demo data modeling Indian Railways operations.*
