# KuralConnect

**Turning Every Vendor's Voice into Local Customers.**  
*Built for the Scaler × Wispr Flow — India Runs on Voice Hackathon (Round 2) • Theme: Livelihoods & Small Business*

KuralConnect empowers Indian micro-vendors—street-food sellers, florists, home kitchens, and neighborhood retailers—to manage live inventory, generate shareable promotional posters, run an AI bargaining sales assistant, and recover slow-hour revenue using **voice as the primary interface** in **Tamil, Tanglish, or English**.

---

## Key Features

1. **Vendor Voice Console (`ta-IN` & `en-IN`)**
   - Browser Web Speech API for Tamil and English/Tanglish speech recognition + SpeechSynthesis audio readback.
   - Deterministic, offline-ready NLP parser that binds numbers to surrounding unit, currency, and minimum-price context cues (`box`, `muzham`, `plates`, `rupees`, `rooba`, `minimum`, `below`, `குறைந்தபட்சம்`) rather than assuming positional number order.
   - Ambiguity detection prompts vendor review and explicit confirmation before modifying live inventory.
   - Manual text fallback and one-click sample utterance chips included.

2. **Live Synchronized Storefront**
   - Updates immediately upon vendor confirmation and persists in SQLite (`data/kuralconnect.db`).
   - Displays vendor branding, product name, price, minimum-floor indicator, live stock count, availability badge, delivery info, and catalog switcher.

3. **Promotional Poster Generator + Real QR**
   - Automatically renders a high-contrast dark-charcoal & amber promotional poster using the latest confirmed inventory and Dead-Hour offer.
   - Generates a real, scannable QR code pointing directly to the active storefront order URL (`/?product=<id>#buyer-assistant`) and supports **one-click PNG download**.

4. **AI Buyer Sales Assistant**
   - Supports conversational text and voice queries for availability, pricing, delivery, bargaining, and order confirmation.
   - Enforces strict business rules atomically inside SQLite transactions:
     - Never sells more stock than available.
     - Never accepts a price below the vendor's minimum bargain price.
     - Never deducts inventory prior to confirmation.
     - Prevents duplicate orders via idempotency keys.
   - Generates a simulated UPI reference and QR clearly marked **DEMO / SIMULATED — NOT A REAL PAYMENT**, plus an audio chime notification.

5. **Dead-Hour Rescue**
   - Simulates a low-sales window, calculates a margin-safe flash discount above the vendor's minimum price, explains the exact ₹ impact, previews a **SIMULATED DEMO CAMPAIGN** (no real messages sent), and updates the storefront, poster, and assistant upon vendor approval.

---

## Tech Stack

- **Backend:** Python 3.11+, FastAPI, Pydantic v2, Uvicorn, SQLite (WAL mode)
- **QR & Docs:** `segno` (zero-dependency SVG QR), `fpdf2` (for pitch deck generation)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript, Web Speech API, SpeechSynthesis, HTML5 Canvas, Web Audio API
- **Zero Mandatory API Keys:** Runs 100% locally with deterministic fallback logic and no `.env` required.

---

## Quick Start (Docker — Recommended)

```bash
docker compose up --build
```

Then open **http://localhost:8000** in Chrome or Edge (recommended for Web Speech API support).

---

## Local Development Setup (Without Docker)

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000**.

---

## Sample Voice Inputs to Test

1. `Innaiku 30 box ghee murukku ready, 150 rupees, minimum 130.`
2. `Fresh malligai poo 20 muzham ready, 80 rupees, minimum 70.`
3. `Hot mutton biryani 25 plates ready, 140 rupees, minimum 120.`
4. `இன்று 25 பாக்கெட் மசாலா சுண்டல் தயார், விலை 60 ரூபாய், குறைந்தபட்சம் 50 ரூபாய்`
5. `Murukku 50 ready` *(triggers ambiguity warning & confirmation prompt)*

---

## Running Automated Tests

```bash
pytest -v
```

---

## Honest Simulation Boundaries

- **Payments:** UPI references (`DEMO-UPI-...`) and payment QR codes are simulated demo artifacts only; no real payment gateway is connected.
- **Dead-Hour Broadcasts:** Local campaign previews are simulated inside the dashboard; no unsolicited WhatsApp/SMS messages are sent.
- **Voice Recognition:** Uses the browser's native Web Speech API (`ta-IN` / `en-IN`), with manual text input and preset chips as deterministic fallbacks for unsupported browsers or headless environments.
