# KuralConnect — Three-Minute Live Demonstration Script

**Target Duration:** ~2 minutes 50 seconds  
**Recommended Browser:** Google Chrome or Microsoft Edge at `http://localhost:8000` (audio unmuted).

---

### 0:00 – 0:30 | The Problem & Character Universe
- **Action:** Show the Hero section (`#home`) and scroll gently into the borderless 8-character parade (`#character-universe`).
- **Explain:** "Millions of Indian micro-vendors already use UPI, yet avoid merchant software built around English typing and spreadsheets. KuralConnect turns a vendor's natural voice into a live digital storefront. Meet Muthuvel, Meenakshi, Selvam, Kaveri, Raghavan, Ananya, Arjun, and Paati Sundari."
- **Action:** Hover/click **Meenakshi** and **Paati Sundari** to show the interactive Spotlight Card switching their business, challenge, and KuralConnect solution.

### 0:30 – 1:15 | Live Tamil & Tanglish Voice Extraction
- **Action:** Scroll to **Section B (`#solution`)** or **Step 1 (`#vendor-voice`)**.
- **Action:** Click **Speak English / Tanglish** (or click the **Ghee Murukku (Tanglish)** chip if demonstrating in a quiet/headless environment):  
  `"Innaiku 30 box ghee murukku ready, 150 rupees, minimum 130."`
- **Explain:** "Notice how KuralConnect binds numbers to surrounding unit, currency, and minimum-price keywords rather than guessing positionally. It reads the draft back aloud via SpeechSynthesis and asks for confirmation before touching inventory."
- **Action:** Click **Confirm & Update Storefront**. Also click **Ambiguous Input Test** (`"Murukku 50 ready"`), point out the red confirmation alert, and click **Reject Draft** to prove inventory stays protected.

### 1:15 – 1:45 | Synchronized Storefront & Downloadable QR Poster
- **Action:** Point to **Live Storefront (`#for-customers`)** and **Promotional Poster (`#promo-poster`)**.
- **Explain:** "The storefront immediately shows `Ghee Murukku`, `30 box`, `₹150`, and delivery info. Simultaneously, the HTML5 Canvas promotional poster updates with a real scannable QR code pointing directly to this storefront."
- **Action:** Click **Download PNG** to export `ghee-murukku-poster.png`.

### 1:45 – 2:25 | AI Buyer Sales Assistant, Bargaining & Atomic Order
- **Action:** In **AI Buyer Sales Assistant (`#buyer-assistant`)**, send `"Can you give it for ₹120?"`.
- **Explain:** "The assistant enforces the vendor's confidential minimum floor: *'Sorry! The vendor's minimum price is ₹130. I can confirm your order at ₹130.'* Notice stock is still `30` — never deducted prior to confirmation."
- **Action:** Send `"Okay, confirm 2"`.
- **Explain:** "An audio chime plays, Order `KC-2026-0001` is created atomically in SQLite (`2 × ₹130 = ₹260`), stock drops to `28 box`, idempotency prevents duplicate submissions, and Order Management generates a clearly labeled `DEMO UPI QR` reference."

### 2:25 – 2:50 | Dead-Hour Rescue & Architecture Close
- **Action:** Click **Dead-Hour Rescue**, inspect the simulated slow window (`45 mins idle`) and margin-safe flash price (`₹130.50`, staying above the `₹130` floor), and click **Approve & Apply Offer to Storefront & Poster**.
- **Explain:** "Storefront and poster update immediately with a simulated demo campaign preview. Built with FastAPI, Pydantic v2, SQLite WAL transactions, and zero mandatory external API keys."
