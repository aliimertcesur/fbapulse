from __future__ import annotations

from fbapulse.domain import Marketplace, ProductCreate, SizeTier

_BULLETS = [
    "Commercial-grade materials engineered for long-term daily durability.",
    "Ergonomic precision profile improves comfort across home and travel.",
    "Compact lightweight build packs cleanly into carry-on bags.",
    "Strict multi-point quality inspection with retail-ready packaging.",
]


def default_catalog() -> list[ProductCreate]:
    return [
        ProductCreate(
            sku="FBA-US-THERMO-01",
            title=(
                "Insulated Stainless Steel Travel Mug Vacuum Flask Leakproof "
                "Coffee Tumbler 500ml with Thermal Lid"
            ),
            category="Kitchen & Dining",
            marketplace=Marketplace.US,
            sale_price=29.99,
            unit_cost=5.80,
            inbound_shipping=1.40,
            stock_units=185,
            daily_sales_7d=5.4,
            daily_sales_30d=4.8,
            bullet_points=_BULLETS,
            target_keywords=["insulated travel mug", "stainless steel", "coffee tumbler"],
        ),
        ProductCreate(
            sku="FBA-US-STAND-02",
            title=(
                "Ergonomic Aluminum Laptop Stand Foldable Portable Riser Desk Mount "
                "for MacBook Pro 13-16 Inch"
            ),
            category="Office Electronics",
            marketplace=Marketplace.US,
            sale_price=36.50,
            unit_cost=7.90,
            inbound_shipping=1.85,
            weight_kg=0.68,
            stock_units=48,
            daily_sales_7d=4.2,
            daily_sales_30d=3.6,
            lead_time_days=24,
            bullet_points=_BULLETS,
            target_keywords=["aluminum laptop stand", "portable riser", "desk mount"],
        ),
        ProductCreate(
            sku="FBA-AZ-CABLE-03",
            title="Modular Cable Management Box Under Desk Power Strip Organizer",
            category="Home Office",
            marketplace=Marketplace.AZ,
            sale_price=24.90,
            unit_cost=4.60,
            inbound_shipping=1.30,
            stock_units=76,
            daily_sales_7d=3.1,
            daily_sales_30d=2.8,
            lead_time_days=18,
            bullet_points=_BULLETS[:2],
            target_keywords=["cable management box", "desk organizer", "surge cover"],
        ),
        ProductCreate(
            sku="FBA-TR-YOGA-04",
            title=(
                "Extra Thick Non-Slip TPE Yoga Mat 8mm High Density Fitness Pad "
                "with Alignment Lines and Carry Strap"
            ),
            category="Sports & Outdoors",
            marketplace=Marketplace.TR,
            size_tier=SizeTier.OVERSIZE,
            sale_price=44.00,
            unit_cost=9.20,
            inbound_shipping=2.60,
            weight_kg=1.25,
            stock_units=140,
            daily_sales_7d=3.8,
            daily_sales_30d=3.5,
            lead_time_days=14,
            bullet_points=_BULLETS,
            target_keywords=["non slip yoga mat", "tpe fitness pad", "carry strap"],
        ),
    ]
