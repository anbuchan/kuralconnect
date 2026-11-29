"""Promotional poster & QR generation service for KuralConnect."""

from __future__ import annotations

import base64
import html
import io

import segno

from app.models import PosterPayload, ProductState


def build_qr_svg_data_uri(payload: str, dark: str = "#111318", light: str = "#ffffff") -> str:
    """Render a real, scannable QR code as an inline SVG data URI."""
    qr = segno.make(payload, error="m")
    buf = io.BytesIO()
    qr.save(buf, kind="svg", xmldecl=False, scale=4, border=2, dark=dark, light=light)
    encoded = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def build_poster_payload(product: ProductState, base_url: str) -> PosterPayload:
    clean_base = base_url.rstrip("/")
    order_url = f"{clean_base}/?product={product.id}#buyer-assistant"
    qr_uri = build_qr_svg_data_uri(order_url)
    return PosterPayload(
        vendor_name=product.vendor_name,
        product_name=product.product_name,
        listed_price=product.listed_price,
        effective_price=product.effective_price,
        quantity=product.quantity,
        unit=product.unit,
        availability=product.availability,
        delivery_info=product.delivery_info,
        promo_message=product.promo_message,
        dead_hour_active=product.dead_hour_active,
        dead_hour_discount_pct=product.dead_hour_discount_pct,
        order_url=order_url,
        qr_svg_data_uri=qr_uri,
        updated_at=product.updated_at,
    )


def render_poster_svg(poster: PosterPayload) -> str:
    """Return a high-contrast downloadable/embeddable SVG promotional poster."""
    vendor = html.escape(poster.vendor_name)
    product = html.escape(poster.product_name)
    promo = html.escape(poster.promo_message)
    delivery = html.escape(poster.delivery_info)
    avail = html.escape(poster.availability)
    order_url = html.escape(poster.order_url)
    price_str = (
        f"₹{int(poster.effective_price)}"
        if float(poster.effective_price).is_integer()
        else f"₹{poster.effective_price:.2f}"
    )
    was_str = (
        f"₹{int(poster.listed_price)}"
        if float(poster.listed_price).is_integer()
        else f"₹{poster.listed_price:.2f}"
    )
    badge = (
        f"DEAD-HOUR FLASH • {poster.dead_hour_discount_pct}% OFF"
        if poster.dead_hour_active
        else "FRESH LOCAL DROP • VOICE VERIFIED"
    )
    price_sub = (
        f"Was {was_str} per {html.escape(poster.unit)}"
        if poster.dead_hour_active and poster.effective_price < poster.listed_price
        else f"Per {html.escape(poster.unit)}"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="1000" viewBox="0 0 800 1000">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#111318"/>
      <stop offset="100%" stop-color="#1d222c"/>
    </linearGradient>
    <linearGradient id="gold" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#f59e0b"/>
      <stop offset="100%" stop-color="#fbbf24"/>
    </linearGradient>
  </defs>
  <rect width="800" height="1000" rx="28" fill="url(#bg)"/>
  <rect x="28" y="28" width="744" height="944" rx="22" fill="none" stroke="#f59e0b" stroke-opacity="0.35" stroke-width="2"/>
  <rect x="64" y="68" width="430" height="42" rx="21" fill="#f59e0b" fill-opacity="0.16" stroke="#f59e0b" stroke-opacity="0.5"/>
  <text x="86" y="95" fill="#fbbf24" font-family="Segoe UI, Arial, sans-serif" font-size="18" font-weight="700" letter-spacing="1.2">{html.escape(badge)}</text>
  <text x="64" y="168" fill="#9ca3af" font-family="Segoe UI, Arial, sans-serif" font-size="24" font-weight="600">{vendor}</text>
  <text x="64" y="246" fill="#f9fafb" font-family="Segoe UI, Arial, sans-serif" font-size="52" font-weight="800">{product}</text>
  <rect x="64" y="294" width="672" height="190" rx="20" fill="#181c24" stroke="#2d3340" stroke-width="2"/>
  <text x="96" y="348" fill="#9ca3af" font-family="Segoe UI, Arial, sans-serif" font-size="20" font-weight="600">TODAY'S OFFER PRICE</text>
  <text x="96" y="426" fill="url(#gold)" font-family="Segoe UI, Arial, sans-serif" font-size="78" font-weight="800">{price_str}</text>
  <text x="96" y="462" fill="#d1d5db" font-family="Segoe UI, Arial, sans-serif" font-size="22">{price_sub}</text>
  <rect x="470" y="330" width="234" height="114" rx="16" fill="#10b981" fill-opacity="0.14" stroke="#10b981" stroke-opacity="0.45"/>
  <text x="494" y="372" fill="#34d399" font-family="Segoe UI, Arial, sans-serif" font-size="18" font-weight="700">{avail}</text>
  <text x="494" y="418" fill="#f9fafb" font-family="Segoe UI, Arial, sans-serif" font-size="34" font-weight="800">{poster.quantity} {html.escape(poster.unit)}</text>
  <text x="64" y="548" fill="#fde68a" font-family="Segoe UI, Arial, sans-serif" font-size="25" font-weight="600">{promo}</text>
  <text x="64" y="600" fill="#d1d5db" font-family="Segoe UI, Arial, sans-serif" font-size="22">Delivery: {delivery}</text>
  <rect x="64" y="654" width="672" height="240" rx="20" fill="#ffffff"/>
  <image href="{poster.qr_svg_data_uri}" x="88" y="674" width="200" height="200"/>
  <text x="316" y="734" fill="#111827" font-family="Segoe UI, Arial, sans-serif" font-size="28" font-weight="800">Scan to Order Live</text>
  <text x="316" y="776" fill="#4b5563" font-family="Segoe UI, Arial, sans-serif" font-size="20">Chat or bargain directly with our</text>
  <text x="316" y="806" fill="#4b5563" font-family="Segoe UI, Arial, sans-serif" font-size="20">KuralConnect AI Sales Assistant</text>
  <text x="316" y="854" fill="#b45309" font-family="Segoe UI, Arial, sans-serif" font-size="16" font-weight="600">{order_url}</text>
  <text x="64" y="942" fill="#6b7280" font-family="Segoe UI, Arial, sans-serif" font-size="18">Powered by KuralConnect • Turning Every Vendor's Voice into Local Customers</text>
</svg>"""
