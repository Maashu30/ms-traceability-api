# MS Closed-Loop Part Traceability System

**Live Demo:** [ms-traceability-api.onrender.com](https://ms-traceability-api.onrender.com/) | **API Docs:** [Swagger UI](https://ms-traceability-api.onrender.com/docs) *(Free tier — may take ~30s to wake up on first visit)*

A full-stack Industry 4.0 traceability platform that bridges **Product Lifecycle Management (PLM)**, **Manufacturing Execution System (MES)**, **Artificial Intelligence (AI) Vision**, and **Enterprise Resource Planning (ERP)** data silos into a single unified audit trail. Built with **FastAPI**, **SQLAlchemy**, and a real-time web dashboard, it enforces automated closed-loop quality control by quarantining defective parts and blocking unauthorized ERP shipments.

## Key Features
* **Automated Part Registration & Quick Response (QR) Code Generation:** Generates unique `MS-XXXXXXXX` serial IDs and scannable QR codes linked directly to each part's live audit endpoint.
* **Unified Lifecycle Audit Trail:** Tracks every manufacturing, inspection, and dispatch event in chronological order with timestamps, source systems, and AI confidence scores.
* **Closed-Loop Quarantine Enforcement:** Automatically flags parts as `QUARANTINED` on any `FAIL` result or low AI inspection confidence (`< 0.85`), returning a Hypertext Transfer Protocol (HTTP) `400` block if ERP attempts to ship them.
* **Live Industrial Dashboard:** Dark-themed web interface for registering parts, logging events, viewing QR codes, and inspecting lifecycle histories.
* **Factory Floor Simulator (`simulator.py`):** Mimics real-time PLM, MES, AI Vision, and ERP data streams for automated end-to-end testing and demos.

## Live Preview

### Industrial Dashboard
![Dashboard Preview](assets/dashboard.png)

### Live Audit Trail & QR Code
![Audit Trail and QR Code](assets/dashboard2.png)

### Factory Floor Simulator & Quarantine Block
![Simulator Output 1](assets/simulator1.png)
![Simulator Output 2](assets/simulator2.png)
![Simulator Output 3](assets/simulator3.png)

## Tech Stack
* **Backend:** Python, FastAPI, Uvicorn, Pydantic
* **Database:** SQLAlchemy Object-Relational Mapping (ORM), SQLite (easily swappable to MySQL/PostgreSQL)
* **Frontend:** HyperText Markup Language 5 (HTML5), Cascading Style Sheets 3 (CSS3), Vanilla JavaScript
* **Utilities:** `qrcode` (Pillow), `requests`

## Quick Start

### 1. Clone & Set Up Environment
```bash
git clone [https://github.com/](https://github.com/)<your-username>/ms-traceability-api.git
cd ms-traceability-api
python -m venv venv
.\venv\Scripts\Activate.ps1   # Windows
pip install -r requirements.txt
