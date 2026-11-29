# KuralConnect — Three-Minute Live Demonstration Script

**Total Duration:** 3 minutes 00 seconds (`0:00 – 3:00`)  
**Recommended Browser:** Google Chrome or Microsoft Edge at `http://localhost:8000` (audio unmuted).

---

### 0:00 – 0:30 | Opening: The Problem & Character Universe
- **Action:** Open `http://localhost:8000` at `#home` and scroll into the 8-character parade (`#character-universe`).
- **Explain:** "India's micro-vendors — flower sellers, street-food stalls, and home kitchens — already take UPI at the counter, yet stay invisible online because merchant apps demand English typing and spreadsheets. KuralConnect turns a vendor's natural voice into a storefront, marketing poster, and bargaining sales assistant."
- **Action:** Hover/click **Meenakshi** and **Paati Sundari** to demonstrate the Spotlight Card updating their business, problem, and KuralConnect solution.

### 0:30 – 1:15 | Live Vendor Voice Input & Inventory Update
- **Action:** Navigate to **Vendor Voice Console (`#vendor-voice`)**. Click **Speak English / Tanglish** (or use the **Ghee Murukku (Tanglish)** chip):  
  `"Innaiku 30 box ghee murukku ready, 150 rupees, minimum 130."`
- **Explain:** "KuralConnect binds numbers to unit, currency, and minimum-floor keywords in Tamil, Hindi, or English/Tanglish rather than assuming fixed number positions. It reads the extracted draft aloud and asks for confirmation before touching stock."
- **Action:** Click **Confirm & Update Storefront**. Then click **Ambiguous Input Test** (`"Murukku 50 ready"`) to show the red confirmation warning, and click **Reject Draft** to verify stock stays untouched.

### 1:15 – 1:50 | Customer Product Discovery & QR Poster
- **Action:** Inspect **Live Storefront (`#for-customers`)** and **Promotional Poster (`#promo-poster`)**; toggle an item in **Saved Storefront Items** and return to `Ghee Murukku`.
- **Explain:** "Customers immediately discover live availability (`30 box`), selling price (`₹150`), delivery details, and catalog items. Meanwhile, the HTML5 Canvas promotional poster updates automatically with a real scannable QR code linking straight to this storefront."
- **Action:** Click **Download PNG** to save `ghee-murukku-poster.png`.

### 1:50 – 2:30 | Buyer Bargaining & Atomic Order Placement
- **Action:** In **AI Buyer Sales Assistant (`#buyer-assistant`)**, send `"Can you give it for ₹120?"`.
- **Explain:** "Because ₹120 is below the vendor's confidential minimum, the assistant counters politely: *'Sorry! The vendor's minimum price is ₹130. I can confirm your order at ₹130.'* Notice stock remains `30` prior to confirmation."
- **Action:** Send `"Okay, confirm 2"`.
- **Explain:** "An audio chime plays, Order `KC-2026-0001` commits atomically in SQLite (`2 × ₹130 = ₹260`), stock drops to `28 box`, idempotency prevents duplicate orders, and Order Management renders a clearly labeled `DEMO UPI QR` reference."

### 2:30 – 3:00 | Dead-Hour Rescue & Closing Statement
- **Action:** Click **Dead-Hour Rescue**, review the simulated 45-minute slow window and margin-safe flash offer (`₹130.50`, above the ₹130 floor), and click **Approve & Apply Offer to Storefront & Poster**.
- **Closing:** "In under three minutes, a vendor spoke once in their own language, updated live inventory, generated a scannable poster, negotiated and booked an atomic order, and recovered slow-hour demand — running completely locally on FastAPI, SQLite, and Web Speech API with zero mandatory API keys. KuralConnect: turning every vendor's voice into local customers."
