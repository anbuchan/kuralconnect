# KuralConnect — Final Test Report

## 1. Automated Backend & Integration Test Suite (`pytest`)
- **Command:** `python -m pytest -v`
- **Test File:** `tests/test_kuralconnect.py`
- **Result:** **13 passed, 0 failed** (1 Starlette deprecation warning regarding `httpx` in `TestClient`).

### Covered Test Cases
1. `test_01_startup_and_02_health` — App root `/` (`200`) and `/health` (`ok`, `deterministic-local`).
2. `test_03_04_tamil_tanglish_extraction` (5 parametrized cases):
   - Tanglish Ghee Murukku (`30 box`, `₹150`, min `₹130`)
   - Tanglish Fresh Malligai Poo (`20 muzham`, `₹80`, min `₹70`)
   - Tanglish Hot Mutton Biryani (`25 plates`, `₹140`, min `₹120`)
   - Tamil Masala Sundal (`25 packet`, `₹60`, min `₹50`)
   - Hindi Tomato (`10 kg`, `₹40`, min `₹35`)
3. `test_04b_tamil_word_numbers_tomato_and_character_assets` — Tamil spoken number-word parsing (`"இன்று பத்து கிலோ தக்காளி வந்திருக்கு. கிலோ நாற்பது ரூபாய்."` → `Tomato`, `10 kg`, `₹40`) and HTTP `200` SVG verification for `hero-market.svg` plus all 8 character SVGs.
4. `test_05_non_positional_quantity_and_06_min_price_extraction` — Reordered price-before-quantity parsing and ambiguity flagging (`"Murukku 50 ready"`).
5. `test_07_inventory_update_and_validation` — Rejects `min_price > listed_price` (`422`), confirms valid inventory update (`200`).
6. `test_08_09_10_11_12_buyer_assistant_and_order_flow` — Availability check, below-minimum bargain counter (`₹120` → `₹130`), valid bargain (`₹135`), oversell guard (`999`), and atomic order confirmation (`2 × ₹135 = ₹270`, stock `30 → 28`, `DEMO-UPI-*` QR).
7. `test_13_duplicate_submission_protection` — `idempotency_key` deduplication plus direct `/api/orders` `422`/`409` checks.
8. `test_14_poster_generation_and_15_dead_hour_discount` — `/api/poster`, `/api/poster/svg`, `/api/dead-hour/analyze`, and `/api/dead-hour/apply`.
9. `test_16_state_persistence_across_restarts` — SQLite persistence across fresh `Database` + `create_app` instances.

---

## 2. Clean-Environment Startup & API Probe
- Started `uvicorn app.main:app --host 127.0.0.1 --port 8011` against a fresh temporary `KURALCONNECT_DATA_DIR`:
  - `GET /health` → `200 OK` (`active_product: "Ghee Murukku"`)
  - `GET /favicon.ico` → `200 OK` (`image/svg+xml`)
  - All 8 `/static/assets/characters/*.svg` + `/static/assets/scenes/hero-market.svg` → `200 OK`
  - `GET /api/poster/svg` → `200 OK`

---

## 3. Browser & Visual QA Verification
- **Viewports Tested:** `1920×1080`, `1440×900`, and `390×844` (plus JS-disabled visibility capture).
- **Console / Network Health:** `0` console errors and `0` failed network requests during interactive QA.
- **Horizontal Overflow:** Verified `html.x === 0` under horizontal wheel scroll across `1920×1080`, `1440×900`, and `390×844` (with mobile menu drawer open/close).
- **E2E Browser Flow Verified:** Navbar anchor navigation (`#how-it-works`, `#for-vendors`, `#for-customers`, `#features`, `#about`), Character Parade hover/click spotlight (`Muthuvel`, `Meenakshi`, `Arjun`), Ghee Murukku storefront confirmation, `₹120` bargain countered at `₹130`, `"Okay, confirm 2"` order `KC-2026-0002`, Dead-Hour Rescue `13% OFF` (`₹130.50`), and `ghee-murukku-poster.png` download.

---

## 4. Known Limitations & Untested Items
- **Docker:** `docker` / `docker compose` is not installed on this Windows machine, so `docker compose up --build` could not be executed locally.
- **Web Speech API:** Live microphone speech-to-text requires Google Chrome or Microsoft Edge with microphone permissions; embedded webviews may abort `SpeechRecognition`, in which case manual text fallback, Windows `Win + H` voice typing, and preset utterances work deterministically.
- **Simulated Integrations:** UPI payment references/QRs and Dead-Hour local promo campaigns are simulated demos only.
