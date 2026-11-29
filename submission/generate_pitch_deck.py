"""Generate the 6-slide KuralConnect Round 2 Pitch Deck PDF."""

from __future__ import annotations

from pathlib import Path
from fpdf import FPDF

OUTPUT_PATH = Path(__file__).resolve().parent / "pitch_deck.pdf"
HERO_IMG = Path(__file__).resolve().parent / "visual_qa" / "kuralconnect_1440x900_fullpage.png"
SCRATCH_IMGS = Path(__file__).resolve().parents[3] / "brain" / "1f3db66a-0130-45e4-8e63-3ef97f2ba7fb" / "scratch" / "deck_imgs"

SLIDES = [
    {
        "kicker": "SLIDE 1 / 6  |  PROJECT TITLE & VISION",
        "title": "KuralConnect",
        "subtitle": "Turning Every Vendor's Voice into Local Customers",
        "bullets": [
            "Hackathon Track: Scaler x Wispr Flow - India Runs on Voice (Round 2)",
            "Theme: Livelihoods & Small Business",
            "Vision: Enable Indian micro-vendors to run a live storefront, QR poster engine, and bargaining sales assistant using only natural Tamil, Hindi, Tanglish, or English voice.",
            "Core Principle: Voice is the primary operational interface - zero login walls, zero complex forms, and zero mandatory cloud API keys.",
        ],
        "callout": "Built for street-food sellers, florists, home kitchens, and neighbourhood shops.",
        "image_name": "hero_slide.png",
    },
    {
        "kicker": "SLIDE 2 / 6  |  PROBLEM & SUPPORTING EVIDENCE",
        "title": "Why Micro-Vendors Stay Offline",
        "subtitle": "Distinguishing Observed Structural Barriers from Proposed Assumptions",
        "bullets": [
            "Observed Reality: Millions of Indian street vendors and home sellers accept UPI at the counter yet avoid merchant apps requiring English typing, SKU forms, and spreadsheets.",
            "Observed Reality: Perishable daily inventory (jasmine garlands, tiffin, fresh snacks) loses value during afternoon slow windows ('dead hours').",
            "Design Assumption (To Validate in Field): A sub-20-second voice update paired with a scannable QR poster lowers digital friction for daily adoption without training.",
            "Evidence Integrity Note: No fabricated interviews, pilot stats, or partner claims are included; targets on Slide 6 are proposed validation benchmarks.",
        ],
        "callout": "Gap: Digital commerce tools were built for keyboard-first merchants, not voice-first micro-vendors.",
    },
    {
        "kicker": "SLIDE 3 / 6  |  TARGET USERS & THEIR NEEDS",
        "title": "Eight Voices of the Local Market",
        "subtitle": "Practical Workflows Across Sellers, Buyers, and Delivery Partners",
        "bullets": [
            "Vegetable, Fruit & Flower Sellers (Muthuvel, Kaveri, Meenakshi): Update local units ('kg', 'muzham', 'box') hands-free and clear slow-hour stock before spoilage.",
            "Tea-Stall & Kirana Owners (Selvam, Raghavan): Set a confidential minimum bargain floor by voice so peak queues never block online enquiries.",
            "Local & Elderly Buyers (Ananya, Paati Sundari): Ask stock/price questions in Tamil or English, bargain politely, and receive clear spoken confirmations.",
            "Hyperlocal Delivery Partners (Arjun): Receive deduplicated order IDs with exact item counts and pickup/delivery instructions.",
        ],
        "callout": "Original 8-character illustrated universe anchored directly inside the product experience.",
    },
    {
        "kicker": "SLIDE 4 / 6  |  PRODUCT WORKFLOW & WORKING PROTOTYPE",
        "title": "End-to-End Voice-to-Order Flow",
        "subtitle": "Verified Working Features in the Current Application",
        "bullets": [
            "1. Speak & Extract: Web Speech API (ta-IN, hi-IN, en-IN) + context-scored parser extracts product, qty, unit, listed price, and min price, flagging ambiguity for review.",
            "2. Live Storefront & PNG Poster: Confirmation atomically updates SQLite inventory, storefront UI, and an HTML5 Canvas poster with a scannable local QR.",
            "3. AI Buyer Sales Assistant: Handles availability, pricing, bargaining (rejects offers < min price), and atomic order booking with idempotency protection.",
            "4. Dead-Hour Rescue: Simulates slow windows, proposes a margin-safe discount >= min price, and previews a SIMULATED DEMO CAMPAIGN upon approval.",
        ],
        "callout": "Truthfulness: UPI references (DEMO-UPI-*) & Dead-Hour broadcasts are explicitly labeled simulated demos.",
        "image_name": "workbench_slide.png",
    },
    {
        "kicker": "SLIDE 5 / 6  |  TECHNOLOGY ARCHITECTURE",
        "title": "Zero-Key, Containerized Architecture",
        "subtitle": "Deterministic Reliability Without Mandatory External AI Services",
        "bullets": [
            "Backend: Python 3.11+, FastAPI, Pydantic v2, Uvicorn, SQLite (WAL mode) with BEGIN IMMEDIATE atomic stock updates and idempotency_key deduplication.",
            "NLP Extraction: Context-window scoring binds numeric mentions & Tamil/Hindi number words to nearby unit, currency, and minimum-floor cues.",
            "Frontend: Vanilla HTML5/CSS3/JS, 8 original transparent SVGs, Web Speech API, SpeechSynthesis readback, Canvas PNG export, Web Audio chime, segno QR.",
            "Quality Verification: 13/13 automated pytest cases passing; responsive verification across 1920px, 1440px, and 390px viewports with 0 console errors.",
        ],
        "callout": "Packaged with Dockerfile & docker-compose.yml; starts locally with zero .env secrets.",
    },
    {
        "kicker": "SLIDE 6 / 6  |  LAUNCH PLAN, IMPACT & BUSINESS MODEL",
        "title": "Path to Real-World Livelihood Impact",
        "subtitle": "Phased Rollout, Proposed Targets & Sustainable Monetization",
        "bullets": [
            "Phase 1 (Weeks 1-4): Neighbourhood pilot with 10-20 Tamil Nadu micro-vendors to measure real voice recognition accuracy and repeat daily usage.",
            "Phase 2 (Months 2-3): Connect sanctioned WhatsApp Business Cloud API & deep-linked UPI merchant intent URLs with explicit vendor opt-in.",
            "Proposed Validation Targets: <20s inventory update flow, 0% oversell errors via atomic ledger, and improved off-peak perishable sell-through.",
            "Business Model Options: Free core voice storefront for micro-vendors; optional low-cost Pro tier for multi-item analytics and neighbourhood discovery.",
        ],
        "callout": "KuralConnect turns everyday speech into reliable neighbourhood livelihoods.",
    },
]


def build_pdf() -> None:
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False)

    for slide in SLIDES:
        pdf.add_page()
        pdf.set_fill_color(6, 18, 13)
        pdf.rect(0, 0, 297, 210, "F")

        pdf.set_fill_color(245, 185, 66)
        pdf.rect(0, 0, 297, 4, "F")

        pdf.set_fill_color(14, 33, 25)
        pdf.set_draw_color(42, 66, 54)
        pdf.rect(12, 12, 273, 186, "DF")

        pdf.set_xy(22, 20)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(212, 191, 255)
        pdf.cell(253, 6, slide["kicker"], new_x="LMARGIN", new_y="NEXT")

        pdf.set_x(22)
        pdf.set_font("Helvetica", "B", 23)
        pdf.set_text_color(247, 242, 232)
        pdf.cell(253, 11, slide["title"], new_x="LMARGIN", new_y="NEXT")

        pdf.set_x(22)
        pdf.set_font("Helvetica", "", 11.5)
        pdf.set_text_color(223, 216, 201)
        pdf.cell(253, 7, slide["subtitle"], new_x="LMARGIN", new_y="NEXT")

        pdf.set_draw_color(245, 185, 66)
        pdf.line(22, 52, 275, 52)

        img_name = slide.get("image_name")
        img_path = (SCRATCH_IMGS / img_name) if img_name else None
        has_img = bool(img_path and img_path.exists())
        text_width = 148 if has_img else 242

        y = 60
        for bullet in slide["bullets"]:
            pdf.set_xy(22, y)
            pdf.set_fill_color(45, 212, 122)
            pdf.circle(24.5, y + 3.0, 1.4, "F")
            pdf.set_xy(29, y)
            pdf.set_font("Helvetica", "", 10.5)
            pdf.set_text_color(247, 242, 232)
            pdf.multi_cell(text_width, 5.8, bullet)
            y = pdf.get_y() + 4.0

        if has_img and img_path is not None:
            pdf.set_draw_color(212, 191, 255)
            pdf.rect(183, 59, 92, 96, "D")
            pdf.image(str(img_path), x=184, y=60, w=90, keep_aspect_ratio=True)

        pdf.set_fill_color(21, 46, 35)
        pdf.set_draw_color(245, 185, 66)
        pdf.rect(22, 168, 253, 18, "DF")
        pdf.set_xy(27, 173.5)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(255, 208, 107)
        pdf.cell(243, 6.5, slide["callout"])

    pdf.output(str(OUTPUT_PATH))
    print(f"Generated {OUTPUT_PATH} ({OUTPUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    build_pdf()
