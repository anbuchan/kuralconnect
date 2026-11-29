"""Conversational AI Buyer Sales Assistant with strict business guardrails."""

from __future__ import annotations

import re
import uuid
from typing import Optional

from app.database import Database, InsufficientStockError, PriceBelowMinimumError
from app.models import (
    AssistantMessageRequest,
    AssistantMessageResponse,
    OrderCreateRequest,
    ProductState,
)
from app.poster_service import build_qr_svg_data_uri

AVAILABILITY_WORDS = {
    "available",
    "availability",
    "stock",
    "left",
    "how many",
    "ready",
    "irukka",
    "iruku",
    "evlo stock",
    "இருக்கா",
    "எவ்வளவு இருக்கு",
}

PRICE_WORDS = {
    "price",
    "cost",
    "rate",
    "how much",
    "enna vilai",
    "evalo",
    "evlo",
    "vilai",
    "விலை",
    "எவ்வளவு",
}

BARGAIN_WORDS = {
    "bargain",
    "discount",
    "reduce",
    "less",
    "offer",
    "give it for",
    "give for",
    "for",
    "make it",
    "can you do",
    "will you take",
    "final price",
    "last price",
    "kammi",
    "kuraichu",
    "thariya",
    "kedaikuma",
    "குறைத்து",
    "தருவீங்களா",
}

CONFIRM_WORDS = {
    "confirm",
    "book",
    "place order",
    "order now",
    "buy",
    "take",
    "ok confirm",
    "okay confirm",
    "yes confirm",
    "done",
    "finalize",
    "உறுதி",
}

DELIVERY_WORDS = {
    "delivery",
    "deliver",
    "pickup",
    "where",
    "location",
    "address",
}


def _fmt_price(amount: float) -> str:
    return f"₹{int(amount)}" if float(amount).is_integer() else f"₹{amount:.2f}"


def _extract_price_offer(msg: str) -> Optional[float]:
    # Explicit currency match: ₹120, rs 120, 120 rupees, 120 rooba
    m = re.search(r"(?:₹|rs\.?)\s*(\d+(?:\.\d+)?)", msg, re.IGNORECASE)
    if m:
        return float(m.group(1))
    m2 = re.search(r"(\d+(?:\.\d+)?)\s*(?:rupees|rupee|rooba|rubai|inr|rs|ரூபாய்|ரூபா)\b", msg, re.IGNORECASE)
    if m2:
        return float(m2.group(1))
    # Bargain phrasing: "for 120", "at 120", "make it 120", "120 ku"
    m3 = re.search(r"(?:for|at|make it|take|offer|ku)\s+(\d+(?:\.\d+)?)\b", msg, re.IGNORECASE)
    if m3:
        return float(m3.group(1))
    m4 = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:ku|kedaikuma|thariya)\b", msg, re.IGNORECASE)
    if m4:
        return float(m4.group(1))
    return None


def _extract_quantity_request(msg: str, unit_hint: str) -> Optional[int]:
    unit_pattern = rf"(?:boxes|box|plates|plate|muzham|packets|packet|packs|pack|pcs|pc|pieces|piece|kg|kilos|kilo|bottles|bottle|cups|cup|{re.escape(unit_hint)})"
    m = re.search(rf"\b(\d+)\s*{unit_pattern}\b", msg, re.IGNORECASE)
    if m:
        return int(m.group(1))
    m2 = re.search(
        r"(?:confirm|book|order|want|need|give me|buy|send|take)\s+(?:me\s+)?(\d+)\b(?!\s*(?:rupees|rooba|rs|inr|₹))",
        msg,
        re.IGNORECASE,
    )
    if m2:
        return int(m2.group(1))
    # Standalone integer when not preceded by currency/bargain cues
    tokens = re.findall(r"\b\d+\b", msg)
    if len(tokens) == 1 and not re.search(r"(?:₹|rs|rupee|rooba|for\s+\d+|at\s+\d+|make it\s+\d+)", msg, re.IGNORECASE):
        return int(tokens[0])
    return None


def handle_assistant_message(db: Database, req: AssistantMessageRequest) -> AssistantMessageResponse:
    product: ProductState = db.get_active_product(req.product_id)
    agreed_price, pending_qty = db.get_or_create_session(req.session_id, product)
    msg = req.message.strip()
    lowered = msg.lower()

    has_confirm = any(w in lowered for w in CONFIRM_WORDS)
    offered_price = _extract_price_offer(msg)
    requested_qty = _extract_quantity_request(msg, product.unit)

    # 1. Price bargaining (handled separately from quantity)
    if offered_price is not None and (any(w in lowered for w in BARGAIN_WORDS) or not has_confirm):
        if offered_price < product.min_price:
            floor_price = product.min_price
            db.update_session_state(req.session_id, product.id, floor_price, requested_qty or pending_qty)
            reply = (
                f"Sorry! The vendor's minimum price is {_fmt_price(floor_price)}. "
                f"I can confirm your order at {_fmt_price(floor_price)}."
            )
            return AssistantMessageResponse(
                reply=reply,
                intent="bargain_rejected_counter",
                agreed_unit_price=floor_price,
                suggested_quantity=requested_qty or pending_qty,
                inventory=product,
                speech_text=reply,
            )

        accepted_price = min(offered_price, product.effective_price)
        db.update_session_state(req.session_id, product.id, accepted_price, requested_qty or pending_qty)
        if not has_confirm:
            qty_note = ""
            if requested_qty:
                total = accepted_price * requested_qty
                qty_note = f" For {requested_qty} {product.unit}, total is {_fmt_price(total)}."
            reply = (
                f"Deal! I can offer {product.product_name} at {_fmt_price(accepted_price)} per {product.unit}.{qty_note} "
                f"Reply 'Confirm {requested_qty or 1}' to place your order."
            )
            return AssistantMessageResponse(
                reply=reply,
                intent="bargain_accepted",
                agreed_unit_price=accepted_price,
                suggested_quantity=requested_qty or pending_qty,
                inventory=product,
                speech_text=reply,
            )
        agreed_price = accepted_price

    # 2. Order confirmation (only deducts inventory here inside atomic transaction)
    if has_confirm:
        qty_to_order = requested_qty if requested_qty is not None else pending_qty
        if qty_to_order is None or qty_to_order <= 0:
            reply = (
                f"How many {product.unit} of {product.product_name} would you like to confirm "
                f"at {_fmt_price(agreed_price)} per {product.unit}? (Available: {product.quantity} {product.unit})"
            )
            return AssistantMessageResponse(
                reply=reply,
                intent="clarify_quantity",
                agreed_unit_price=agreed_price,
                inventory=product,
                speech_text=reply,
            )

        if product.quantity == 0:
            reply = f"Sorry, {product.product_name} is currently out of stock."
            return AssistantMessageResponse(
                reply=reply,
                intent="out_of_stock",
                agreed_unit_price=agreed_price,
                suggested_quantity=qty_to_order,
                inventory=product,
                speech_text=reply,
            )

        if qty_to_order > product.quantity:
            reply = (
                f"Sorry, only {product.quantity} {product.unit} of {product.product_name} are left in stock. "
                f"Would you like to confirm {product.quantity} {product.unit} instead?"
            )
            return AssistantMessageResponse(
                reply=reply,
                intent="insufficient_stock",
                agreed_unit_price=agreed_price,
                suggested_quantity=product.quantity,
                inventory=product,
                speech_text=reply,
            )

        idem_key = req.idempotency_key or f"chat-{req.session_id}-{uuid.uuid4().hex[:12]}"
        fulfillment = "delivery" if "delivery" in lowered or "deliver" in lowered else "pickup"
        try:
            order_record, duplicate_prevented = db.create_order_atomic(
                OrderCreateRequest(
                    product_id=product.id,
                    buyer_name=req.buyer_name,
                    quantity=qty_to_order,
                    unit_price=agreed_price,
                    fulfillment_mode=fulfillment,
                    idempotency_key=idem_key,
                ),
                qr_builder=build_qr_svg_data_uri,
            )
        except InsufficientStockError as exc:
            reply = str(exc)
            return AssistantMessageResponse(
                reply=reply,
                intent="insufficient_stock",
                agreed_unit_price=agreed_price,
                inventory=db.get_active_product(product.id),
                speech_text=reply,
            )
        except PriceBelowMinimumError as exc:
            reply = str(exc)
            return AssistantMessageResponse(
                reply=reply,
                intent="bargain_rejected_counter",
                agreed_unit_price=product.min_price,
                inventory=db.get_active_product(product.id),
                speech_text=reply,
            )

        updated_product = db.get_active_product(product.id)
        db.update_session_state(req.session_id, product.id, updated_product.effective_price, None)
        if duplicate_prevented:
            reply = (
                f"Your order {order_record.order_id} for {order_record.quantity} {order_record.unit} "
                f"was already confirmed (duplicate submission prevented). Total: {_fmt_price(order_record.total_amount)}."
            )
        else:
            reply = (
                f"Order {order_record.order_id} confirmed! {order_record.quantity} {order_record.unit} of "
                f"{order_record.product_name} at {_fmt_price(order_record.unit_price)} each = "
                f"{_fmt_price(order_record.total_amount)}. Demo payment reference: {order_record.demo_upi_reference} "
                f"(SIMULATED DEMO — not a real payment). Remaining stock: {updated_product.quantity} {updated_product.unit}."
            )
        return AssistantMessageResponse(
            reply=reply,
            intent="order_confirmed",
            agreed_unit_price=order_record.unit_price,
            suggested_quantity=order_record.quantity,
            order_created=order_record,
            duplicate_prevented=duplicate_prevented,
            inventory=updated_product,
            speech_text=reply,
        )

    # 3. Quantity inquiry (without confirmation yet — do not deduct!)
    if requested_qty is not None:
        if product.quantity == 0:
            reply = f"Sorry, {product.product_name} is currently out of stock."
            return AssistantMessageResponse(
                reply=reply,
                intent="out_of_stock",
                agreed_unit_price=agreed_price,
                inventory=product,
                speech_text=reply,
            )
        if requested_qty > product.quantity:
            reply = (
                f"Only {product.quantity} {product.unit} of {product.product_name} are available right now "
                f"at {_fmt_price(agreed_price)} per {product.unit}. Say 'Confirm {product.quantity}' if you want all remaining stock."
            )
            db.update_session_state(req.session_id, product.id, agreed_price, product.quantity)
            return AssistantMessageResponse(
                reply=reply,
                intent="insufficient_stock",
                agreed_unit_price=agreed_price,
                suggested_quantity=product.quantity,
                inventory=product,
                speech_text=reply,
            )
        total = agreed_price * requested_qty
        db.update_session_state(req.session_id, product.id, agreed_price, requested_qty)
        reply = (
            f"Yes! {requested_qty} {product.unit} of {product.product_name} are available at "
            f"{_fmt_price(agreed_price)} each (Total: {_fmt_price(total)}). "
            f"Say 'Confirm {requested_qty}' to lock your order."
        )
        return AssistantMessageResponse(
            reply=reply,
            intent="quantity_quote",
            agreed_unit_price=agreed_price,
            suggested_quantity=requested_qty,
            inventory=product,
            speech_text=reply,
        )

    # 4. Availability query
    if any(w in lowered for w in AVAILABILITY_WORDS):
        if product.quantity > 0:
            reply = (
                f"Yes! {product.product_name} from {product.vendor_name} is {product.availability} — "
                f"{product.quantity} {product.unit} available at {_fmt_price(agreed_price)} per {product.unit}. "
                f"{product.delivery_info}."
            )
        else:
            reply = f"Sorry, {product.product_name} is currently out of stock."
        return AssistantMessageResponse(
            reply=reply,
            intent="availability_check",
            agreed_unit_price=agreed_price,
            inventory=product,
            speech_text=reply,
        )

    # 5. Price query
    if any(w in lowered for w in PRICE_WORDS):
        offer_note = (
            f" (Dead-Hour Rescue {product.dead_hour_discount_pct}% off from {_fmt_price(product.listed_price)})"
            if product.dead_hour_active
            else ""
        )
        reply = (
            f"{product.product_name} is currently {_fmt_price(product.effective_price)} per {product.unit}{offer_note}. "
            f"We have {product.quantity} {product.unit} in stock. You can also make a reasonable offer or say 'Confirm 2'."
        )
        return AssistantMessageResponse(
            reply=reply,
            intent="price_check",
            agreed_unit_price=agreed_price,
            inventory=product,
            speech_text=reply,
        )

    # 6. Delivery info query
    if any(w in lowered for w in DELIVERY_WORDS):
        reply = f"Fulfillment for {product.product_name}: {product.delivery_info}. Current price: {_fmt_price(agreed_price)} per {product.unit}."
        return AssistantMessageResponse(
            reply=reply,
            intent="delivery_check",
            agreed_unit_price=agreed_price,
            inventory=product,
            speech_text=reply,
        )

    # Default helpful response
    reply = (
        f"Welcome to {product.vendor_name}! We have {product.quantity} {product.unit} of {product.product_name} "
        f"ready at {_fmt_price(agreed_price)} per {product.unit}. Ask about stock, make an offer (e.g. 'Can you give it for ₹135?'), "
        f"or say 'Confirm 2' to place an order."
    )
    return AssistantMessageResponse(
        reply=reply,
        intent="general_help",
        agreed_unit_price=agreed_price,
        inventory=product,
        speech_text=reply,
    )
