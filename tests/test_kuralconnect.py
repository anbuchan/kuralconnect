"""Automated test suite covering all 16 mandatory KuralConnect scenarios."""

from __future__ import annotations

import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.database import Database
from app.main import create_app


@pytest.fixture()
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "test_kuralconnect.db"


@pytest.fixture()
def client(db_path: Path) -> TestClient:
    db = Database(db_path)
    app = create_app(db)
    return TestClient(app)


def test_01_startup_and_02_health(client: TestClient) -> None:
    root = client.get("/")
    assert root.status_code == 200
    assert "KuralConnect" in root.text

    res = client.get("/health")
    assert res.status_code == 200
    payload = res.json()
    assert payload["status"] == "ok"
    assert payload["mode"] == "deterministic-local"
    assert payload["active_product"] == "Ghee Murukku"


@pytest.mark.parametrize(
    "transcript,expected_product,expected_qty,expected_unit,expected_price,expected_min",
    [
        (
            "Innaiku 30 box ghee murukku ready, 150 rupees, minimum 130.",
            "Ghee Murukku",
            30,
            "box",
            150.0,
            130.0,
        ),
        (
            "Fresh malligai poo 20 muzham ready, 80 rupees, minimum 70.",
            "Fresh Malligai Poo",
            20,
            "muzham",
            80.0,
            70.0,
        ),
        (
            "Hot mutton biryani 25 plates ready, 140 rupees, minimum 120.",
            "Hot Mutton Biryani",
            25,
            "plates",
            140.0,
            120.0,
        ),
        (
            "இன்று 25 பாக்கெட் மசாலா சுண்டல் தயார், விலை 60 ரூபாய், குறைந்தபட்சம் 50 ரூபாய்",
            "மசாலா சுண்டல்",
            25,
            "packet",
            60.0,
            50.0,
        ),
        (
            "आज 10 किलो टमाटर तैयार, 40 रुपये, न्यूनतम 35 रुपये",
            "Tomato",
            10,
            "kg",
            40.0,
            35.0,
        ),
    ],
)
def test_03_04_tamil_tanglish_extraction(
    client: TestClient,
    transcript: str,
    expected_product: str,
    expected_qty: int,
    expected_unit: str,
    expected_price: float,
    expected_min: float,
) -> None:
    res = client.post("/api/voice/parse", json={"transcript": transcript})
    assert res.status_code == 200
    data = res.json()
    ex = data["extracted"]
    assert data["is_ambiguous"] is False
    assert ex["product_name"] == expected_product
    assert ex["quantity"] == expected_qty
    assert ex["unit"] == expected_unit
    assert ex["listed_price"] == expected_price
    assert ex["min_price"] == expected_min
    assert ex["original_transcript"] == transcript


def test_04b_tamil_word_numbers_tomato_and_character_assets(client: TestClient) -> None:
    res = client.post(
        "/api/voice/parse",
        json={
            "transcript": "இன்று பத்து கிலோ தக்காளி வந்திருக்கு. கிலோ நாற்பது ரூபாய்.",
            "language": "ta-IN",
        },
    )
    assert res.status_code == 200
    ex = res.json()["extracted"]
    assert ex["product_name"] == "Tomato"
    assert ex["quantity"] == 10
    assert ex["unit"] == "kg"
    assert ex["listed_price"] == 40.0

    for asset in [
        "/static/assets/scenes/hero-market.svg",
        "/static/assets/characters/vegetable-vendor.svg",
        "/static/assets/characters/flower-seller.svg",
        "/static/assets/characters/tea-stall-owner.svg",
        "/static/assets/characters/fruit-seller.svg",
        "/static/assets/characters/kirana-owner.svg",
        "/static/assets/characters/young-customer.svg",
        "/static/assets/characters/delivery-partner.svg",
        "/static/assets/characters/elderly-customer.svg",
    ]:
        asset_res = client.get(asset)
        assert asset_res.status_code == 200
        assert "<svg" in asset_res.text


def test_05_non_positional_quantity_and_06_min_price_extraction(client: TestClient) -> None:
    # Price appears BEFORE quantity, and min_price uses "below ... vendam"
    transcript = "Ghee murukku 150 rooba, below 130 vendam, 30 boxes ready"
    res = client.post("/api/voice/parse", json={"transcript": transcript})
    assert res.status_code == 200
    data = res.json()
    ex = data["extracted"]
    assert data["is_ambiguous"] is False
    assert ex["quantity"] == 30
    assert ex["unit"] == "boxes"
    assert ex["listed_price"] == 150.0
    assert ex["min_price"] == 130.0

    # Ambiguous transcript should NOT claim clean extraction
    amb = client.post("/api/voice/parse", json={"transcript": "Murukku 50 ready"})
    assert amb.status_code == 200
    amb_data = amb.json()
    assert amb_data["is_ambiguous"] is True
    assert len(amb_data["ambiguity_reasons"]) >= 1


def test_07_inventory_update_and_validation(client: TestClient) -> None:
    # Reject invalid floor > listed price
    bad = client.post(
        "/api/inventory/confirm",
        json={
            "vendor_name": "Meenakshi Flowers",
            "product_name": "Fresh Malligai Poo",
            "quantity": 20,
            "unit": "muzham",
            "listed_price": 80,
            "min_price": 90,
            "availability": "Ready Now",
            "delivery_info": "Pickup only",
        },
    )
    assert bad.status_code == 422

    # Valid confirmation updates storefront
    good = client.post(
        "/api/inventory/confirm",
        json={
            "vendor_name": "Meenakshi Flowers",
            "product_name": "Fresh Malligai Poo",
            "quantity": 20,
            "unit": "muzham",
            "listed_price": 80,
            "min_price": 70,
            "availability": "Ready Now",
            "delivery_info": "Pickup & 2 km local delivery",
            "original_transcript": "Fresh malligai poo 20 muzham ready, 80 rupees, minimum 70.",
        },
    )
    assert good.status_code == 200
    item = good.json()
    assert item["vendor_name"] == "Meenakshi Flowers"
    assert item["product_name"] == "Fresh Malligai Poo"
    assert item["quantity"] == 20
    assert item["listed_price"] == 80.0
    assert item["min_price"] == 70.0


def test_08_09_10_11_12_buyer_assistant_and_order_flow(client: TestClient) -> None:
    session = "sess-demo-1"

    # 8. Availability query
    avail = client.post(
        "/api/assistant/message",
        json={"message": "Is it available?", "session_id": session},
    )
    assert avail.status_code == 200
    assert avail.json()["intent"] == "availability_check"
    assert "30 box" in avail.json()["reply"]

    # 10. Invalid bargain below min_price (130)
    bad_bargain = client.post(
        "/api/assistant/message",
        json={"message": "Can you give it for ₹120?", "session_id": session},
    )
    assert bad_bargain.status_code == 200
    bad_data = bad_bargain.json()
    assert bad_data["intent"] == "bargain_rejected_counter"
    assert bad_data["agreed_unit_price"] == 130.0
    assert "130" in bad_data["reply"]
    # Stock must NOT be deducted yet
    assert bad_data["inventory"]["quantity"] == 30

    # 9. Valid bargain at 135
    good_bargain = client.post(
        "/api/assistant/message",
        json={"message": "Can you give it for ₹135?", "session_id": session},
    )
    assert good_bargain.status_code == 200
    good_data = good_bargain.json()
    assert good_data["intent"] == "bargain_accepted"
    assert good_data["agreed_unit_price"] == 135.0
    assert good_data["inventory"]["quantity"] == 30

    # 11. Insufficient inventory check (request 999 boxes)
    too_many = client.post(
        "/api/assistant/message",
        json={"message": "Okay, confirm 999", "session_id": session},
    )
    assert too_many.status_code == 200
    assert too_many.json()["intent"] == "insufficient_stock"
    assert too_many.json()["order_created"] is None
    assert too_many.json()["inventory"]["quantity"] == 30

    # 12. Valid order confirmation at bargained ₹135 for 2 boxes
    confirm = client.post(
        "/api/assistant/message",
        json={
            "message": "Okay, confirm 2",
            "session_id": session,
            "buyer_name": "Karthik",
            "idempotency_key": "order-key-001",
        },
    )
    assert confirm.status_code == 200
    cdata = confirm.json()
    assert cdata["intent"] == "order_confirmed"
    order = cdata["order_created"]
    assert order is not None
    assert order["order_id"].startswith("KC-")
    assert order["quantity"] == 2
    assert order["unit_price"] == 135.0
    assert order["total_amount"] == 270.0
    assert order["is_demo_payment"] is True
    assert order["demo_upi_reference"].startswith("DEMO-UPI-")
    assert order["demo_qr_svg_data_uri"].startswith("data:image/svg+xml;base64,")
    assert cdata["inventory"]["quantity"] == 28


def test_13_duplicate_submission_protection(client: TestClient) -> None:
    idem = f"dup-{uuid.uuid4().hex}"
    first = client.post(
        "/api/orders",
        json={
            "buyer_name": "Priya",
            "quantity": 3,
            "unit_price": 150,
            "fulfillment_mode": "pickup",
            "idempotency_key": idem,
        },
    )
    assert first.status_code == 200
    first_data = first.json()
    assert first_data["duplicate_prevented"] is False
    assert first_data["inventory"]["quantity"] == 27

    second = client.post(
        "/api/orders",
        json={
            "buyer_name": "Priya",
            "quantity": 3,
            "unit_price": 150,
            "fulfillment_mode": "pickup",
            "idempotency_key": idem,
        },
    )
    assert second.status_code == 200
    second_data = second.json()
    assert second_data["duplicate_prevented"] is True
    assert second_data["order"]["order_id"] == first_data["order"]["order_id"]
    # Stock must still be 27, not 24
    assert second_data["inventory"]["quantity"] == 27

    # Direct API cannot sell below min_price or above stock
    below_min = client.post(
        "/api/orders",
        json={
            "buyer_name": "Priya",
            "quantity": 1,
            "unit_price": 100,
            "fulfillment_mode": "pickup",
            "idempotency_key": "below-min-1",
        },
    )
    assert below_min.status_code == 422

    over_stock = client.post(
        "/api/orders",
        json={
            "buyer_name": "Priya",
            "quantity": 500,
            "unit_price": 150,
            "fulfillment_mode": "pickup",
            "idempotency_key": "over-stock-1",
        },
    )
    assert over_stock.status_code == 409


def test_14_poster_generation_and_15_dead_hour_discount(client: TestClient) -> None:
    poster = client.get("/api/poster")
    assert poster.status_code == 200
    pdata = poster.json()
    assert pdata["product_name"] == "Ghee Murukku"
    assert pdata["effective_price"] == 150.0
    assert pdata["qr_svg_data_uri"].startswith("data:image/svg+xml;base64,")
    assert "/?product=" in pdata["order_url"]

    svg_res = client.get("/api/poster/svg")
    assert svg_res.status_code == 200
    assert "image/svg+xml" in svg_res.headers["content-type"]
    assert "Ghee Murukku" in svg_res.text

    # Dead-hour analysis
    analyze = client.post("/api/dead-hour/analyze")
    assert analyze.status_code == 200
    plan = analyze.json()
    assert plan["can_discount"] is True
    assert plan["proposed_price"] >= plan["min_price"]
    assert "SIMULATED DEMO CAMPAIGN" in plan["simulated_campaign_preview"]

    # Apply approved discount
    apply_res = client.post(
        "/api/dead-hour/apply",
        json={"product_id": plan["product_id"], "discount_pct": plan["suggested_discount_pct"], "approved": True},
    )
    assert apply_res.status_code == 200
    updated = apply_res.json()
    assert updated["dead_hour_active"] is True
    assert updated["effective_price"] == plan["proposed_price"]

    # Poster immediately reflects Dead-Hour price
    poster_after = client.get("/api/poster").json()
    assert poster_after["dead_hour_active"] is True
    assert poster_after["effective_price"] == plan["proposed_price"]


def test_16_state_persistence_across_restarts(db_path: Path) -> None:
    app1 = create_app(Database(db_path))
    c1 = TestClient(app1)
    c1.post(
        "/api/inventory/confirm",
        json={
            "vendor_name": "Madurai Biriyani Point",
            "product_name": "Hot Mutton Biryani",
            "quantity": 25,
            "unit": "plates",
            "listed_price": 140,
            "min_price": 120,
            "availability": "Ready Now",
            "delivery_info": "Local 3 km delivery",
        },
    )
    c1.post(
        "/api/orders",
        json={
            "buyer_name": "Senthil",
            "quantity": 4,
            "unit_price": 130,
            "fulfillment_mode": "delivery",
            "idempotency_key": "persist-order-1",
        },
    )

    # Simulate fresh process / server restart using same SQLite DB path
    app2 = create_app(Database(db_path))
    c2 = TestClient(app2)
    inv = c2.get("/api/inventory").json()["active"]
    orders = c2.get("/api/orders").json()

    assert inv["product_name"] == "Hot Mutton Biryani"
    assert inv["quantity"] == 21
    assert len(orders) == 1
    assert orders[0]["buyer_name"] == "Senthil"
    assert orders[0]["total_amount"] == 520.0
