from __future__ import annotations

from fbapulse.domain import Marketplace, ProductCreate, RestockUrgency, SizeTier
from fbapulse.engines import (
    analyze_product,
    calculate_fba_margin,
    forecast_restock,
    score_listing_ai,
)


def _sample_product(**overrides: object) -> ProductCreate:
    base: dict[str, object] = {
        "sku": "FBA-US-THERMO-01",
        "title": (
            "Insulated Stainless Steel Travel Mug Vacuum Flask Leakproof "
            "Coffee Tumbler 500ml with Thermal Lid"
        ),
        "category": "Kitchen & Dining",
        "marketplace": Marketplace.US,
        "size_tier": SizeTier.STANDARD,
        "sale_price": 29.99,
        "unit_cost": 6.40,
        "inbound_shipping": 1.60,
        "weight_kg": 0.48,
        "stock_units": 90,
        "daily_sales_7d": 5.0,
        "daily_sales_30d": 4.0,
        "lead_time_days": 21,
        "bullet_points": [
            "Double-wall vacuum insulated stainless steel keeps drinks hot for 12 hours.",
            "Leakproof BPA-free flip lid fits standard car cup holders effortlessly.",
            "Powder-coated sweat-proof exterior ensures a secure ergonomic grip.",
            "Dishwasher-safe coffee tumbler engineered for daily commuting and travel.",
        ],
        "target_keywords": ["insulated travel mug", "stainless steel", "coffee tumbler"],
    }
    base.update(overrides)
    return ProductCreate(**base)


def test_fba_margin_standard_tier_profit_and_roi() -> None:
    margin = calculate_fba_margin(_sample_product())
    assert margin.referral_fee == 4.50
    assert margin.fulfillment_fee == 3.85
    assert margin.landed_cost == 8.00
    assert margin.net_profit == 13.19
    assert margin.roi_pct > 150.0


def test_fba_margin_oversize_heavy_item() -> None:
    margin = calculate_fba_margin(_sample_product(size_tier=SizeTier.OVERSIZE, weight_kg=3.0))
    assert margin.fulfillment_fee == 13.80
    assert margin.storage_fee == 1.15


def test_ai_listing_scorer_high_quality_listing() -> None:
    item = _sample_product()
    audit = score_listing_ai(item.title, item.bullet_points, item.target_keywords)
    assert audit.seo_score >= 85
    assert audit.keyword_coverage_pct == 100.0
    assert audit.missing_keywords == []


def test_ai_listing_scorer_flags_short_title_and_missing_keywords() -> None:
    audit = score_listing_ai("Short Mug Title", ["Tiny bullet"], ["vacuum flask", "thermal lid"])
    assert audit.seo_score < 40
    assert len(audit.missing_keywords) == 2
    assert len(audit.recommendations) == 3


def test_restock_forecast_critical_when_cover_below_lead_time() -> None:
    item = _sample_product(stock_units=40, daily_sales_7d=4.0, daily_sales_30d=4.0)
    forecast = forecast_restock(item)
    assert forecast.days_of_cover == 10.0
    assert forecast.urgency == RestockUrgency.CRITICAL
    assert forecast.recommended_order_qty > 200


def test_analyze_product_combines_all_intelligence_layers() -> None:
    intel = analyze_product(_sample_product(marketplace=Marketplace.AZ))
    assert intel.product.marketplace == Marketplace.AZ
    assert intel.margin.net_profit > 0
    assert intel.seo_audit.seo_score >= 85
