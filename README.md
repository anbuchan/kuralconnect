# KuralConnect

**Turning Every Vendor's Voice into Local Customers.**  
*Built for the Scaler × Wispr Flow — India Runs on Voice Hackathon (Round 2) • Theme: Livelihoods & Small Business*

KuralConnect empowers Indian micro-vendors—street-food sellers, florists, home kitchens, and neighbourhood retailers—to manage live inventory, showcase a customer storefront, generate downloadable QR promotional posters, handle bargaining and orders, and recover slow-hour revenue using **voice as the primary interface** in **Tamil, Hindi, and English / Tanglish**.

---

## Implemented Features

1. **Tamil, Hindi & English / Tanglish Voice Input (`ta-IN`, `hi-IN`, `en-IN`)**
   - Browser Web Speech API recognition (`ta-IN`, `hi-IN`, `en-IN`) paired with `SpeechSynthesis` audio readback.
   - Deterministic, offline-ready NLP parser (`app/nlp_parser.py`) supporting Arabic, Tamil (`௦-௯`), and Devanagari (`०-९`) numerals plus spoken number words (`பத்து`, `நாற்பது`, `दस`, etc.) and context cues (`box`, `muzham`, `plates`, `kg`, `பாக்கெட்`, `किलो`, `rupees`, `rooba`, `minimum`, `below`, `குறைந்தபட்சம்`, `न्यूनतम`).
   - Ambiguity detection prompts vendor review and confirmation before changing live stock.
   - Manual text fallback and one-click sample utterance buttons included.

2. **Vendor Inventory Management**
   - Editable extraction draft lets vendors verify or adjust product name, quantity, unit, listed price, minimum bargaining floor (`min_price <= listed_price`), availability, and delivery info before publishing.
   - Persists vendor catalog items and orders locally in SQLite (`data/kuralconnect.db`, WAL mode).

3. **Customer Storefront & Product Discovery**
   - Synchronized storefront updates immediately upon vendor confirmation and displays vendor name, active product, current selling price, minimum-floor hint, live stock count, availability badge, delivery info, and a saved-catalog switcher.
   - Features an original 8-character illustrated community universe (`static/assets/characters/`) with static HTML fallbacks and interactive spotlight storytelling.

4. **AI Buyer Assistant, Bargaining & Order Placement**
   - Conversational text and voice assistant (`app/sales_assistant.py`) handles availability questions, pricing, delivery info, bargaining, quantity quotes, and order confirmation.
   - Atomic SQLite order ledger (`BEGIN IMMEDIATE`) guarantees no overselling, rejects offers below `min_price`, never deducts stock before confirmation, and prevents duplicate submissions via `idempotency_key`.

5. **Promotional Poster Generation**
   - Automatically renders a deep-forest & amber promotional poster on an 800×1000 HTML5 `<canvas>` (plus `/api/poster/svg`) with a real scannable QR code pointing to `/?product=<id>#buyer-assistant` and a working **Download PNG** button.

6. **Dead-Hour Rescue Discount Demonstration**
   - Simulates a 45-minute low-order window, proposes a margin-safe flash discount staying at or above `min_price`, previews a clearly labeled **SIMULATED DEMO CAMPAIGN** (no real messages sent), and updates the storefront, poster, and assistant upon vendor approval.

7. **Simulated UPI Payment (DEMO ONLY)**
   - Every confirmed order generates a `DEMO-UPI-*` reference and QR code explicitly labeled **DEMO / SIMULATED — NOT A REAL PAYMENT**, accompanied by a Web Audio chime.

---

## Technology Stack

- **Backend:** Python 3.11+, FastAPI, Pydantic v2, Uvicorn, SQLite (WAL mode)
- **QR & Pitch Deck:** `segno`, `fpdf2` (for `submission/pitch_deck.pdf`)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript, Web Speech API, SpeechSynthesis, HTML5 Canvas, Web Audio API
- **Zero Mandatory API Keys:** Runs completely locally with deterministic logic and no `.env` file required.

---

## Project Structure

```text
kuralconnect/
├── app/
│   ├── main.py                # FastAPI routes & static serving
│   ├── config.py              # Paths and default vendor settings
│   ├── models.py              # Strict Pydantic v2 schemas
│   ├── database.py            # SQLite persistence & atomic order ledger
│   ├── nlp_parser.py          # Tamil/Hindi/Tanglish/English voice extractor
│   ├── sales_assistant.py     # Conversational buyer & bargaining engine
│   ├── poster_service.py      # QR data URI & SVG poster generator
│   └── dead_hour_service.py   # Simulated dead-hour analysis & campaign preview
├── static/
│   ├── index.html             # Responsive site + static fallbacks + workbench
│   ├── styles.css             # Deep forest, warm ivory & lilac editorial UI
│   ├── app.js                 # Live API client, voice capture & Canvas PNG export
│   ├── js/characters.js       # 8-character parade, spotlight & story gallery
│   ├── js/animations.js       # Progressive scroll lift & navigation tracking
│   └── assets/                # Original market scene & 8 character SVGs
├── tests/
│   └── test_kuralconnect.py   # Automated pytest integration suite (13 cases)
├── submission/                # Pitch deck PDF, demo script, architecture & test reports
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## Installation & Startup (Windows PowerShell)

```powershell
git clone https://github.com/anbuchan/kuralconnect.git
cd kuralconnect
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open **http://localhost:8000** in **Google Chrome** or **Microsoft Edge** (recommended for browser Web Speech API support).

### macOS / Linux Local Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Docker Setup

```bash
docker compose up --build
```

Then open **http://localhost:8000**.

---

## Sample Voice Inputs to Test

1. `Innaiku 30 box ghee murukku ready, 150 rupees, minimum 130.`
2. `Fresh malligai poo 20 muzham ready, 80 rupees, minimum 70.`
3. `Hot mutton biryani 25 plates ready, 140 rupees, minimum 120.`
4. `இன்று பத்து கிலோ தக்காளி வந்திருக்கு. கிலோ நாற்பது ரூபாய்.`
5. `இன்று 25 பாக்கெட் மசாலா சுண்டல் தயார், விலை 60 ரூபாய், குறைந்தபட்சம் 50 ரூபாய்`
6. `आज 10 किलो टमाटर तैयार, 40 रुपये, न्यूनतम 35 रुपये`
7. `Murukku 50 ready` *(triggers ambiguity warning & confirmation prompt)*

---

## Running Automated Tests

```powershell
python -m pytest -v
```

---

## Honest Limitations & Simulation Boundaries

- **Simulated Payments Only:** UPI references (`DEMO-UPI-*`) and payment QRs are simulated demo artifacts; no real payment gateway or bank integration is connected.
- **Simulated Dead-Hour Broadcasts:** Campaign previews are simulated in the browser; no real WhatsApp or SMS messages are sent.
- **Local Prototype Only:** Designed and tested as a local single-node hackathon application (`localhost:8000`); no cloud production deployment is claimed.
- **Browser Speech Dependency:** Live microphone dictation uses browser Web Speech API (`ta-IN`, `hi-IN`, `en-IN`); unsupported browsers and embedded webviews fall back cleanly to manual text, Windows `Win + H` voice typing, and sample utterance presets.
