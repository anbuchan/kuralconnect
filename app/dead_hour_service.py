"""Dead-Hour Rescue analysis and simulated local campaign preview."""

from __future__ import annotations

from app.database import compute_effective_price
from app.models import DeadHourAnalyzeResponse, ProductState


def analyze_dead_hour(product: ProductState) -> DeadHourAnalyzeResponse:
    """Simulate a low-sales window and compute a margin-safe discount suggestion."""
    simulated_idle_minutes = 45
    simulated_orders_last_hour = 0

    headroom = round(product.listed_price - product.min_price, 2)
    if headroom <= 0 or product.quantity <= 0:
        return DeadHourAnalyzeResponse(
            product_id=product.id,
            product_name=product.product_name,
            current_price=product.listed_price,
            min_price=product.min_price,
            available_stock=product.quantity,
            simulated_idle_minutes=simulated_idle_minutes,
            simulated_orders_last_hour=simulated_orders_last_hour,
            suggested_discount_pct=0,
            proposed_price=product.listed_price,
            savings_amount=0.0,
            margin_above_min=0.0,
            impact_explanation=(
                "Listed price is already at your minimum bargaining floor (or stock is zero). "
                "No automatic price cut recommended."
            ),
            simulated_campaign_preview=(
                f"[SIMULATED DEMO CAMPAIGN — NO REAL MESSAGES SENT] "
                f"Fresh {product.product_name} available now at {product.vendor_name}!"
            ),
            can_discount=False,
        )

    # Pick a clean 10% (or largest integer % up to 15% that stays >= min_price)
    max_safe_pct = int((headroom / product.listed_price) * 100)
    suggested_pct = min(15, max(5, max_safe_pct)) if max_safe_pct >= 5 else max(1, max_safe_pct)
    proposed = compute_effective_price(product.listed_price, product.min_price, suggested_pct, True)
    savings = round(product.listed_price - proposed, 2)
    margin_above_min = round(proposed - product.min_price, 2)

    cur_txt = f"₹{int(product.listed_price) if product.listed_price.is_integer() else product.listed_price}"
    prop_txt = f"₹{int(proposed) if proposed.is_integer() else proposed}"
    min_txt = f"₹{int(product.min_price) if product.min_price.is_integer() else product.min_price}"
    sav_txt = f"₹{int(savings) if savings.is_integer() else savings}"
    buf_txt = f"₹{int(margin_above_min) if margin_above_min.is_integer() else margin_above_min}"

    impact_explanation = (
        f"Simulated slow window: {simulated_idle_minutes} mins with {simulated_orders_last_hour} orders and "
        f"{product.quantity} {product.unit} unsold. A {suggested_pct}% flash rescue drops price from {cur_txt} "
        f"to {prop_txt} ({sav_txt} off for buyers), while staying {buf_txt} above your {min_txt} minimum floor."
    )
    campaign_preview = (
        f"[SIMULATED DEMO CAMPAIGN — NO REAL MESSAGES SENT] "
        f"Evening Flash Deal from {product.vendor_name}: {product.product_name} now {prop_txt}/{product.unit} "
        f"(was {cur_txt})! Only {product.quantity} {product.unit} left. {product.delivery_info}."
    )

    return DeadHourAnalyzeResponse(
        product_id=product.id,
        product_name=product.product_name,
        current_price=product.listed_price,
        min_price=product.min_price,
        available_stock=product.quantity,
        simulated_idle_minutes=simulated_idle_minutes,
        simulated_orders_last_hour=simulated_orders_last_hour,
        suggested_discount_pct=suggested_pct,
        proposed_price=proposed,
        savings_amount=savings,
        margin_above_min=margin_above_min,
        impact_explanation=impact_explanation,
        simulated_campaign_preview=campaign_preview,
        can_discount=True,
    )
