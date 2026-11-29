# KuralConnect — Visual QA Correction Report

## 1. Root Cause of the Invisible-Section Bug (P0)
In the previous build, `.reveal` defaulted to `opacity: 0; transform: translateY(20px);` in `static/styles.css`, and elements only became visible (`opacity: 1`) when `IntersectionObserver` fired slowly as the user scrolled past them. During rapid scrolling, direct `#anchor` navigation, JavaScript-disabled rendering, or cold full-page browser captures, Sections A (`01–06`), B, C, D, F, and G remained trapped at `opacity: 0`, producing large blank dark-green gaps across `1920px`, `1440px`, and `390px` full-page screenshots.

**Permanent Fix Applied:**
- `static/styles.css`: `.reveal` is now unconditionally `opacity: 1; transform: none;` by default; progressive `.reveal-ready` applies only a subtle non-hiding vertical lift (`opacity: 0.94; transform: translateY(10px)` -> `opacity: 1; transform: translateY(0)`), and `prefers-reduced-motion: reduce` disables motion completely.
- `static/js/animations.js`: Immediately reveals all elements visible or above the viewport on load, on `scroll`, on `hashchange`, and on any anchor link click (`a[href^="#"]`).

## 2. Files Modified
- `static/styles.css` — P0 safe reveal styles; P1 borderless waist-up Character Parade with curved ivory transition; P2 alternating `#0e2119` forest / `#f6f1e4` warm ivory / `#eae2cf` warm sand sections; P3 hero speech-bubble positioning, CSS metadata list, mobile spacing; P4 3-column dark editorial footer & tightened workbench poster stage.
- `static/index.html` — Alternating section surface classes, clean semantic `<ul>` hero metadata strip, borderless parade wrapper with curved ivory divider, and 3-column editorial footer with waveform SVG divider and oversized `"Your business has a voice."` closing phrase.
- `static/js/characters.js` — Updated Character Parade renderer to output borderless waist-up portrait wraps (`.parade-portrait-wrap`) preserving all 8 original SVG illustrations and spotlight interaction.
- `static/js/animations.js` — Non-blocking progressive scroll lift + synchronous anchor/hash reveal handling.

## 3. Verification Results
- **Automated Pytest Suite (`python -m pytest -v`):** **13/13 passed** in `2.09s`.
- **Full-Page Cold Screenshots (Zero Pre-Scroll) & JS-Disabled Check (`submission/visual_qa/`):**
  - `kuralconnect_1920x1080_fullpage.png` (`1920×10065`) — Every section visible.
  - `kuralconnect_1440x900_fullpage.png` (`1440×10065`) — Every section visible.
  - `kuralconnect_390x844_fullpage.png` (`390×19583`) — Every section visible, zero horizontal overflow.
  - `kuralconnect_1440x900_nojs_check.png` (`1440×7480`) — Static HTML sections remain 100% visible with JavaScript disabled.
- **Interactive Browser QA (`http://localhost:8000`):**
  - 0 console errors, 0 failed network requests.
  - Direct navbar anchor clicks (`#how-it-works`, `#for-vendors`, `#for-customers`, `#features`, `#about`) all landed on visible, non-zero bounding boxes.
  - Character Parade hover/click spotlight (`Muthuvel` -> `Meenakshi` -> `Arjun`) updated cleanly.
  - End-to-end vendor & buyer workflows passed: Ghee Murukku confirmation, ₹120 bargain countered at ₹130, `"Okay, confirm 2"` order `KC-2026-0002` (`2 box`, `₹260`, stock `30 -> 28`, `DEMO UPI QR`), Dead-Hour Rescue (`13% OFF`, `₹130.50`), and `ghee-murukku-poster.png` download.
  - Horizontal overflow check (`mouse.wheel(500, 0)`) kept `html.x = 0` at `1920×1080`, `1440×900`, and `390×844` (including `#mobileNavToggle` open/close).

## 4. Remaining Honest Limitations
- With JavaScript completely disabled (`kuralconnect_1440x900_nojs_check.png`), JS-populated dynamic grids (`#characterParadeTrack`, `#problemCardsTrack`, `#vendorGalleryGrid`) naturally remain empty while all static HTML sections and headings stay 100% visible.
- `docker compose up --build` remains unverified locally because Docker is not installed on this Windows host.
