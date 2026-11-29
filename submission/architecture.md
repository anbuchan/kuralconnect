# KuralConnect — System Architecture

## 1. High-Level Overview
KuralConnect is a self-contained, zero-key web application combining a FastAPI backend, SQLite persistence layer, deterministic multilingual NLP/sales logic, and an interactive vanilla HTML5/CSS3/JavaScript frontend.

```
[ Browser UI (HTML5 / CSS3 / Vanilla JS) ]
   ├── Web Speech API (ta-IN, hi-IN, en-IN) + SpeechSynthesis + Web Audio Chime
   ├── Original SVG Character Universe (8 Characters + Market Hero)
   ├── HTML5 Canvas Promotional Poster (PNG Export)
   └── Fetch JSON API Client
           │
           ▼
[ FastAPI Application (app/main.py) ]
   ├── POST /api/voice/parse         -> app/nlp_parser.py
   ├── GET  /api/inventory           -> app/database.py
   ├── POST /api/inventory/confirm   -> app/database.py
   ├── POST /api/inventory/activate/{id}
   ├── POST /api/assistant/message   -> app/sales_assistant.py
   ├── GET/POST /api/orders          -> app/database.py (atomic transactions)
   ├── GET  /api/poster & /svg       -> app/poster_service.py (segno QR)
   └── POST /api/dead-hour/*         -> app/dead_hour_service.py
           │
           ▼
[ SQLite Database (data/kuralconnect.db, WAL Mode) ]
   ├── products (inventory, listed_price, min_price, dead_hour state)
   ├── orders (unique order_id, idempotency_key, demo_upi_reference)
   └── assistant_sessions (per-session negotiated agreed_unit_price)
```

---

## 2. Backend & Persistence
- **Configuration (`app/config.py`):** Resolves `DATA_DIR` (`./data`), `DB_PATH` (`./data/kuralconnect.db`), and default vendor/delivery labels from environment variables with safe defaults so no `.env` file is required.
- **Validation (`app/models.py`):** Strict Pydantic v2 schemas validate all inputs (`min_price <= listed_price`, `quantity >= 0`, `language` in `ta-IN | hi-IN | en-IN | auto`, `idempotency_key` length).
- **Database (`app/database.py`):** Uses SQLite in WAL mode with `BEGIN IMMEDIATE` write transactions for:
  - Inventory confirmation & active-item switching.
  - Atomic order placement (`create_order_atomic`): verifies `idempotency_key` first to prevent duplicate orders, validates `unit_price >= min_price`, checks `quantity <= stock`, decrements stock, and generates sequential order IDs (`KC-YYYY-NNNN`) with simulated `DEMO-UPI-*` references.

---

## 3. Voice Input & Deterministic Language Parsing
- **Browser Voice (`static/app.js`):** Uses `window.SpeechRecognition || window.webkitSpeechRecognition` for `ta-IN` (Tamil), `hi-IN` (Hindi), and `en-IN` (English/Tanglish) with `navigator.mediaDevices.getUserMedia` mic pre-authorization, clean handler detachment, `window.speechSynthesis` draft readback, and manual text / sample utterance fallbacks.
- **Context-Aware NLP Parser (`app/nlp_parser.py`):**
  - Normalizes Tamil (`௦-௯`) and Devanagari (`०-९`) digits plus spoken Tamil/Hindi/English number words (`பத்து`, `நாற்பது`, `दस`, `चालीस`, etc.).
  - Splits clauses at commas, semicolons, and sentence boundaries, then scores each numeric candidate independently against nearby unit cues (`box`, `muzham`, `plates`, `kg`, `பாக்கெட்`, `किलो`), currency cues (`rupees`, `rooba`, `₹`, `ரூபாய்`, `रुपये`), and minimum-price cues (`minimum`, `min`, `below`, `vendam`, `குறைந்தபட்சம்`, `न्यूनतम`).
  - Flags missing or conflicting cues via `is_ambiguous=True` and `ambiguity_reasons` so vendors confirm drafts explicitly before changing live inventory.

---

## 4. Buyer Assistant, Poster & Dead-Hour Rescue
- **Buyer Sales Assistant (`app/sales_assistant.py`):** Distinguishes availability queries, price checks, delivery queries, bargaining offers, quantity quotes, and order confirmations. Bargains below `min_price` are countered cleanly at `min_price` without deducting stock until explicit confirmation.
- **Promotional Poster (`app/poster_service.py` + `static/app.js`):** Uses `segno` to encode the real storefront link (`/?product=<id>#buyer-assistant`) as an inline SVG QR data URI, renders both `/api/poster/svg` and an 800×1000 HTML5 `<canvas>` preview, and exports a PNG download client-side.
- **Dead-Hour Rescue (`app/dead_hour_service.py`):** Simulates a 45-minute low-order window, calculates a margin-safe discount (`effective_price >= min_price`), and previews a clearly labeled `[SIMULATED DEMO CAMPAIGN — NO REAL MESSAGES SENT]` before updating storefront and poster upon approval.

---

## 5. Frontend Architecture
- **Structure (`static/index.html`, `static/styles.css`):** Alternating deep forest (`#0e2119`), warm ivory (`#f6f1e4`), and warm sand (`#eae2cf`) editorial layout with static HTML fallback content inside character and problem sections.
- **Modular JS (`static/js/characters.js`, `static/js/animations.js`, `static/app.js`):** Safe DOM creation via `document.createElement` and `.textContent` (no unsafe `innerHTML` with user inputs), progressive `IntersectionObserver` scroll lift (always keeping `opacity: 1` by default), and `prefers-reduced-motion` support.
