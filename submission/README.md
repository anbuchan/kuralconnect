# KuralConnect — Round 2 Submission Guide

**Tagline:** Turning Every Vendor's Voice into Local Customers.  
**Theme:** Livelihoods and Small Business  

---

## 1. Project Overview
KuralConnect is a voice-first micro-commerce platform designed for Indian street vendors, florists, home kitchens, and neighborhood sellers. A vendor speaks naturally in Tamil, Tanglish, or English to update live inventory and set a confidential minimum bargaining floor. KuralConnect immediately updates the customer storefront, generates a downloadable PNG promotional poster with a live QR code, handles buyer bargaining and atomic order booking through an AI sales assistant, and offers vendor-approved Dead-Hour Rescue flash promotions.

---

## 2. Core Features
- **Vendor Voice Console (`ta-IN`, `hi-IN` & `en-IN`):** Web Speech API capture, SpeechSynthesis readback, deterministic context-aware parser, ambiguity confirmation flow, manual text fallback, and sample presets.
- **Live Storefront:** Real-time catalog and stock synchronization backed by SQLite persistence.
- **Promotional Poster Generator:** Auto-updating deep-forest & amber poster on HTML5 Canvas + backend SVG endpoint with real local QR code and PNG download.
- **AI Buyer Sales Assistant:** Voice + text assistant supporting availability checks, price inquiries, bargaining against `min_price`, stock validation, idempotent order confirmation, audio chime, and DEMO UPI QR generation.
- **Dead-Hour Rescue:** Low-sales simulation, margin-safe discount calculation, impact explanation, vendor approval workflow, and clearly labeled simulated promo campaign preview.

---

## 3. Architecture
- **API & Domain Layer:** `app/main.py` (FastAPI), `app/models.py` (Pydantic v2), `app/nlp_parser.py` (context-scored Tamil/Tanglish/English extraction), `app/sales_assistant.py`, `app/poster_service.py` (`segno` QR + SVG), `app/dead_hour_service.py`.
- **Persistence Layer:** `app/database.py` using SQLite WAL mode with `BEGIN IMMEDIATE` atomic order transactions and `idempotency_key` deduplication.
- **Frontend:** `static/index.html`, `static/styles.css`, `static/app.js` using safe DOM manipulation (`textContent`, zero unsafe `innerHTML`), Web Speech API, SpeechSynthesis, Web Audio API, and Canvas PNG export.

---

## 4. Installation & Docker Instructions

### Docker (Recommended)
```bash
docker compose up --build
```
Access at `http://localhost:8000`. No `.env` file or API keys required.

### Local Python
```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

## 5. Sample Inputs & Test Instructions
- Sample 1: `Innaiku 30 box ghee murukku ready, 150 rupees, minimum 130.`
- Sample 2: `Fresh malligai poo 20 muzham ready, 80 rupees, minimum 70.`
- Sample 3: `Hot mutton biryani 25 plates ready, 140 rupees, minimum 120.`
- Sample 4 (Tamil): `இன்று 25 பாக்கெட் மசாலா சுண்டல் தயார், விலை 60 ரூபாய், குறைந்தபட்சம் 50 ரூபாய்`

Run automated tests:
```bash
pytest -v
```

---

## 6. Limitations & Future Roadmap
**Current Honest Limitations:**
- Browser Web Speech API accuracy depends on Chrome/Edge speech services and microphone clarity; fallback text/presets ensure deterministic behavior everywhere.
- UPI payment QRs and Dead-Hour local broadcasts are simulated demo artifacts; no real payment gateway or WhatsApp/SMS API is triggered.
- Current NLP parser is rule/context-based for offline zero-key reliability rather than an LLM.

**Future Roadmap:**
- Field pilot with local vendors to collect real code-switched Tamil/Tanglish speech error cases.
- Optional Whisper/IndicASR backend plugin alongside deterministic fallback.
- Sanctioned WhatsApp Business Cloud API & UPI merchant intent integration.
- Multi-vendor neighborhood discovery feed.
