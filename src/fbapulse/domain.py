from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class Marketplace(str, Enum):
    US = "US"
    AZ = "AZ"
    TR = "TR"


class SizeTier(str, Enum):
    STANDARD = "STANDARD"
    OVERSIZE = "OVERSIZE"


class RestockUrgency(str, Enum):
    CRITICAL = "CRITICAL"
    REORDER_SOON = "REORDER_SOON"
    HEALTHY = "HEALTHY"
    OVERSTOCKED = "OVERSTOCKED"


class ProductCreate(BaseModel):
    sku: str = Field(min_length=3, max_length=40)
    title: str = Field(min_length=10, max_length=250)
    category: str = Field(min_length=2, max_length=60)
    marketplace: Marketplace = Marketplace.US
    size_tier: SizeTier = SizeTier.STANDARD
    sale_price: float = Field(gt=0)
    unit_cost: float = Field(ge=0)
    inbound_shipping: float = Field(ge=0, default=1.25)
    weight_kg: float = Field(gt=0, default=0.45)
    referral_fee_rate: float = Field(ge=0.05, le=0.45, default=0.15)
    stock_units: int = Field(ge=0, default=120)
    daily_sales_7d: float = Field(ge=0, default=4.5)
    daily_sales_30d: float = Field(ge=0, default=3.8)
    lead_time_days: int = Field(ge=1, le=120, default=21)
    bullet_points: list[str] = Field(default_factory=list)
    target_keywords: list[str] = Field(default_factory=list)


class MarginBreakdown(BaseModel):
    referral_fee: float
    fulfillment_fee: float
    storage_fee: float
    total_amazon_fees: float
    landed_cost: float
    net_profit: float
    net_margin_pct: float
    roi_pct: float
    breakeven_acos_pct: float


class ListingAiAudit(BaseModel):
    seo_score: int
    keyword_coverage_pct: float
    matched_keywords: list[str]
    missing_keywords: list[str]
    recommendations: list[str]


class RestockForecast(BaseModel):
    weighted_daily_velocity: float
    days_of_cover: float
    reorder_point_units: int
    recommended_order_qty: int
    urgency: RestockUrgency


class ProductIntelligence(BaseModel):
    product: ProductCreate
    margin: MarginBreakdown
    seo_audit: ListingAiAudit
    restock: RestockForecast
