"""Strict Pydantic schemas for KuralConnect API and domain logic."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator


class VoiceParseRequest(BaseModel):
    transcript: str = Field(..., min_length=1, max_length=1000)
    language: Literal["ta-IN", "hi-IN", "en-IN", "auto"] = "auto"
    vendor_name: Optional[str] = Field(default=None, max_length=120)
    delivery_info: Optional[str] = Field(default=None, max_length=240)

    @field_validator("transcript")
    @classmethod
    def strip_transcript(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Transcript cannot be empty.")
        return cleaned


class ExtractedInventoryData(BaseModel):
    vendor_name: str
    product_name: str
    quantity: Optional[int] = Field(default=None, ge=0)
    unit: str = "pcs"
    listed_price: Optional[float] = Field(default=None, gt=0)
    min_price: Optional[float] = Field(default=None, gt=0)
    availability: str = "Ready Now"
    delivery_info: str
    original_transcript: str


class VoiceParseResponse(BaseModel):
    extracted: ExtractedInventoryData
    is_ambiguous: bool
    needs_confirmation: bool = True
    ambiguity_reasons: list[str] = Field(default_factory=list)
    confirmation_prompt: str
    speech_readback: str
    confidence: float = Field(ge=0.0, le=1.0)


class InventoryConfirmRequest(BaseModel):
    vendor_name: str = Field(..., min_length=1, max_length=120)
    product_name: str = Field(..., min_length=1, max_length=120)
    quantity: int = Field(..., ge=0, le=100000)
    unit: str = Field(..., min_length=1, max_length=40)
    listed_price: float = Field(..., gt=0, le=1000000)
    min_price: float = Field(..., gt=0, le=1000000)
    availability: str = Field(default="Ready Now", min_length=1, max_length=80)
    delivery_info: str = Field(default="", max_length=240)
    promo_message: Optional[str] = Field(default=None, max_length=240)
    original_transcript: str = Field(default="", max_length=1000)

    @field_validator("vendor_name", "product_name", "unit", "availability", "delivery_info")
    @classmethod
    def clean_text(cls, v: str) -> str:
        return " ".join(v.strip().split())

    @model_validator(mode="after")
    def check_price_floor(self) -> "InventoryConfirmRequest":
        if self.min_price > self.listed_price:
            raise ValueError(
                f"Minimum bargaining price (₹{self.min_price:g}) cannot exceed listed price (₹{self.listed_price:g})."
            )
        return self


class ProductState(BaseModel):
    id: int
    vendor_name: str
    product_name: str
    quantity: int
    unit: str
    listed_price: float
    effective_price: float
    min_price: float
    availability: str
    delivery_info: str
    promo_message: str
    dead_hour_active: bool
    dead_hour_discount_pct: int
    original_transcript: str
    updated_at: str


class OrderCreateRequest(BaseModel):
    product_id: Optional[int] = None
    buyer_name: str = Field(default="Local Customer", min_length=1, max_length=80)
    quantity: int = Field(..., gt=0, le=1000)
    unit_price: Optional[float] = Field(default=None, gt=0, le=1000000)
    fulfillment_mode: Literal["pickup", "delivery"] = "pickup"
    idempotency_key: str = Field(..., min_length=4, max_length=120)
    notes: str = Field(default="", max_length=200)

    @field_validator("buyer_name", "idempotency_key", "notes")
    @classmethod
    def strip_fields(cls, v: str) -> str:
        return v.strip()


class OrderRecord(BaseModel):
    order_id: str
    product_id: int
    vendor_name: str
    product_name: str
    buyer_name: str
    quantity: int
    unit: str
    unit_price: float
    total_amount: float
    fulfillment_mode: str
    status: str
    demo_upi_reference: str
    demo_upi_uri: str
    demo_qr_svg_data_uri: str
    is_demo_payment: bool = True
    idempotency_key: str
    created_at: str


class AssistantMessageRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=500)
    session_id: str = Field(default="default", min_length=1, max_length=80)
    buyer_name: str = Field(default="Local Customer", min_length=1, max_length=80)
    product_id: Optional[int] = None
    idempotency_key: Optional[str] = Field(default=None, max_length=120)

    @field_validator("message", "session_id", "buyer_name")
    @classmethod
    def strip_msg(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Field cannot be blank.")
        return cleaned


class AssistantMessageResponse(BaseModel):
    reply: str
    intent: str
    agreed_unit_price: float
    suggested_quantity: Optional[int] = None
    order_created: Optional[OrderRecord] = None
    duplicate_prevented: bool = False
    inventory: ProductState
    speech_text: str


class DeadHourAnalyzeResponse(BaseModel):
    product_id: int
    product_name: str
    current_price: float
    min_price: float
    available_stock: int
    simulated_idle_minutes: int
    simulated_orders_last_hour: int
    suggested_discount_pct: int
    proposed_price: float
    savings_amount: float
    margin_above_min: float
    impact_explanation: str
    simulated_campaign_preview: str
    can_discount: bool


class DeadHourApplyRequest(BaseModel):
    product_id: Optional[int] = None
    discount_pct: int = Field(..., ge=1, le=60)
    approved: bool = True


class PosterPayload(BaseModel):
    vendor_name: str
    product_name: str
    listed_price: float
    effective_price: float
    quantity: int
    unit: str
    availability: str
    delivery_info: str
    promo_message: str
    dead_hour_active: bool
    dead_hour_discount_pct: int
    order_url: str
    qr_svg_data_uri: str
    updated_at: str
