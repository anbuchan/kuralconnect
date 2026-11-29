"""FastAPI application entrypoint for KuralConnect."""

from __future__ import annotations

from typing import Optional

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import APP_NAME, APP_TAGLINE, APP_VERSION, DB_PATH, STATIC_DIR
from app.database import (
    Database,
    InsufficientStockError,
    NotFoundError,
    PriceBelowMinimumError,
)
from app.dead_hour_service import analyze_dead_hour
from app.models import (
    AssistantMessageRequest,
    AssistantMessageResponse,
    DeadHourAnalyzeResponse,
    DeadHourApplyRequest,
    InventoryConfirmRequest,
    OrderCreateRequest,
    OrderRecord,
    PosterPayload,
    ProductState,
    VoiceParseRequest,
    VoiceParseResponse,
)
from app.nlp_parser import parse_vendor_transcript
from app.poster_service import build_poster_payload, build_qr_svg_data_uri, render_poster_svg
from app.sales_assistant import handle_assistant_message


def create_app(database: Optional[Database] = None) -> FastAPI:
    app = FastAPI(title=APP_NAME, version=APP_VERSION, description=APP_TAGLINE)
    db = database or Database(DB_PATH)
    app.state.db = db

    if STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", include_in_schema=False)
    def serve_index() -> FileResponse:
        index_path = STATIC_DIR / "index.html"
        if not index_path.exists():
            raise HTTPException(status_code=404, detail="Frontend bundle not found.")
        return FileResponse(str(index_path))

    @app.get("/favicon.ico", include_in_schema=False)
    def serve_favicon() -> Response:
        svg_icon = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            '<rect width="64" height="64" rx="14" fill="#f5b942"/>'
            '<text x="32" y="44" text-anchor="middle" font-size="36" font-weight="800" fill="#091510">கு</text>'
            "</svg>"
        )
        return Response(content=svg_icon, media_type="image/svg+xml")

    @app.get("/health")
    def health_check() -> dict[str, str]:
        active = db.get_active_product()
        return {
            "status": "ok",
            "app": APP_NAME,
            "version": APP_VERSION,
            "mode": "deterministic-local",
            "active_product": active.product_name,
        }

    @app.post("/api/voice/parse", response_model=VoiceParseResponse)
    def parse_voice(req: VoiceParseRequest) -> VoiceParseResponse:
        active = db.get_active_product()
        vendor = req.vendor_name or active.vendor_name
        delivery = req.delivery_info or active.delivery_info
        return parse_vendor_transcript(req.transcript, vendor_name=vendor, delivery_info=delivery)

    @app.get("/api/inventory", response_model=dict)
    def get_inventory() -> dict:
        active = db.get_active_product()
        products = db.list_products()
        return {"active": active.model_dump(), "items": [p.model_dump() for p in products]}

    @app.post("/api/inventory/confirm", response_model=ProductState)
    def confirm_inventory(req: InventoryConfirmRequest) -> ProductState:
        return db.upsert_confirmed_inventory(req)

    @app.post("/api/inventory/activate/{product_id}", response_model=ProductState)
    def activate_inventory_item(product_id: int) -> ProductState:
        try:
            return db.activate_product(product_id)
        except NotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.get("/api/orders", response_model=list[OrderRecord])
    def list_orders() -> list[OrderRecord]:
        return db.list_orders_with_qr(build_qr_svg_data_uri)

    @app.post("/api/orders", response_model=dict)
    def create_order(req: OrderCreateRequest) -> dict:
        try:
            order, duplicate_prevented = db.create_order_atomic(req, qr_builder=build_qr_svg_data_uri)
        except NotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except InsufficientStockError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        except PriceBelowMinimumError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

        active = db.get_active_product(order.product_id)
        return {
            "order": order.model_dump(),
            "duplicate_prevented": duplicate_prevented,
            "inventory": active.model_dump(),
        }

    @app.post("/api/assistant/message", response_model=AssistantMessageResponse)
    def assistant_message(req: AssistantMessageRequest) -> AssistantMessageResponse:
        try:
            return handle_assistant_message(db, req)
        except NotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.get("/api/poster", response_model=PosterPayload)
    def get_poster(request: Request, product_id: Optional[int] = None) -> PosterPayload:
        try:
            product = db.get_active_product(product_id)
        except NotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        base_url = str(request.base_url).rstrip("/")
        return build_poster_payload(product, base_url)

    @app.get("/api/poster/svg")
    def get_poster_svg(request: Request, product_id: Optional[int] = None) -> Response:
        try:
            product = db.get_active_product(product_id)
        except NotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        base_url = str(request.base_url).rstrip("/")
        poster = build_poster_payload(product, base_url)
        svg = render_poster_svg(poster)
        return Response(content=svg, media_type="image/svg+xml")

    @app.post("/api/dead-hour/analyze", response_model=DeadHourAnalyzeResponse)
    def dead_hour_analyze(product_id: Optional[int] = None) -> DeadHourAnalyzeResponse:
        try:
            product = db.get_active_product(product_id)
        except NotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return analyze_dead_hour(product)

    @app.post("/api/dead-hour/apply", response_model=ProductState)
    def dead_hour_apply(req: DeadHourApplyRequest) -> ProductState:
        if not req.approved:
            return db.clear_dead_hour_discount(req.product_id)
        try:
            return db.apply_dead_hour_discount(req.product_id, req.discount_pct)
        except NotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/api/dead-hour/clear", response_model=ProductState)
    def dead_hour_clear(product_id: Optional[int] = None) -> ProductState:
        try:
            return db.clear_dead_hour_discount(product_id)
        except NotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    return app


app = create_app()
