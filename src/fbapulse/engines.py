from __future__ import annotations

import math
import re

from fbapulse.domain import (
    ListingAiAudit,
    MarginBreakdown,
    ProductCreate,
    ProductIntelligence,
    RestockForecast,
    RestockUrgency,
    SizeTier,
)


def calculate_fba_margin(item: ProductCreate) -> MarginBreakdown:
    ref_fee = round(max(0.30, item.sale_price * item.referral_fee_rate), 2)
    if item.size_tier == SizeTier.STANDARD:
        fba_fee = round(3.85 + max(0.0, item.weight_kg - 0.5) * 1.40, 2)
        storage = 0.45
    else:
        fba_fee = round(9.60 + max(0.0, item.weight_kg - 1.0) * 2.10, 2)
        storage = 1.15
    fees = round(ref_fee + fba_fee + storage, 2)
    landed = round(item.unit_cost + item.inbound_shipping, 2)
    profit = round(item.sale_price - fees - landed, 2)
    margin_pct = round((profit / item.sale_price) * 100.0, 2)
    roi_pct = round((profit / landed) * 100.0, 2) if landed > 0 else 0.0
    return MarginBreakdown(
        referral_fee=ref_fee,
        fulfillment_fee=fba_fee,
        storage_fee=storage,
        total_amazon_fees=fees,
        landed_cost=landed,
        net_profit=profit,
        net_margin_pct=margin_pct,
        roi_pct=roi_pct,
        breakeven_acos_pct=max(0.0, margin_pct),
    )


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def score_listing_ai(
    title: str,
    bullet_points: list[str],
    target_keywords: list[str],
) -> ListingAiAudit:
    t_toks = _tokens(title)
    h_toks = _tokens(title[:80])
    b_toks = _tokens(" ".join(bullet_points))
    matched, missing, weighted = [], [], 0.0
    for kw in [k.strip() for k in target_keywords if k.strip()]:
        kt = _tokens(kw)
        if not kt:
            continue
        in_t, in_b = kt <= t_toks, kt <= b_toks
        if in_t or in_b:
            matched.append(kw)
            pts = (0.7 if in_t else 0.0) + (0.3 if in_b else 0.0)
            weighted += min(1.0, pts + (0.2 if kt <= h_toks else 0.0))
        else:
            missing.append(kw)

    total = len(matched) + len(missing)
    cov = (len(matched) / total) if total else 1.0
    tfidf = (weighted / total) if total else 0.8
    recs: list[str] = []
    struct = 25 if 80 <= len(title) <= 185 else 0
    if not struct:
        recs.append("Keep title between 80 and 185 characters for A9 indexing.")
    if len(bullet_points) >= 4 and all(len(b.strip()) >= 35 for b in bullet_points[:4]):
        struct += 25
    else:
        recs.append("Add at least 4 benefit-driven bullets (35+ characters each).")
    if missing:
        preview = ", ".join(missing[:3])
        recs.append(f"Embed missing high-intent keywords: {preview}.")

    return ListingAiAudit(
        seo_score=max(0, min(100, round(tfidf * 50.0 + struct))),
        keyword_coverage_pct=round(cov * 100.0, 1),
        matched_keywords=matched,
        missing_keywords=missing,
        recommendations=recs,
    )


def forecast_restock(item: ProductCreate, safety_days: int = 7) -> RestockForecast:
    vel = round(0.65 * item.daily_sales_7d + 0.35 * item.daily_sales_30d, 2)
    if vel <= 0:
        urg = RestockUrgency.OVERSTOCKED if item.stock_units > 0 else RestockUrgency.HEALTHY
        return RestockForecast(
            weighted_daily_velocity=0.0,
            days_of_cover=999.0,
            reorder_point_units=0,
            recommended_order_qty=0,
            urgency=urg,
        )
    cover = round(item.stock_units / vel, 1)
    reorder_pt = math.ceil(vel * (item.lead_time_days + safety_days))
    order_qty = max(0, math.ceil(vel * (item.lead_time_days + 45)) - item.stock_units)
    if cover <= item.lead_time_days:
        urg = RestockUrgency.CRITICAL
    elif cover <= item.lead_time_days + safety_days:
        urg = RestockUrgency.REORDER_SOON
    elif cover > 120:
        urg = RestockUrgency.OVERSTOCKED
    else:
        urg = RestockUrgency.HEALTHY
    return RestockForecast(
        weighted_daily_velocity=vel,
        days_of_cover=cover,
        reorder_point_units=reorder_pt,
        recommended_order_qty=order_qty,
        urgency=urg,
    )


def analyze_product(item: ProductCreate) -> ProductIntelligence:
    return ProductIntelligence(
        product=item,
        margin=calculate_fba_margin(item),
        seo_audit=score_listing_ai(item.title, item.bullet_points, item.target_keywords),
        restock=forecast_restock(item),
    )
