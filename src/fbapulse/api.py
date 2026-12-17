from __future__ import annotations

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from fbapulse.domain import Marketplace, ProductCreate, ProductIntelligence, RestockUrgency
from fbapulse.engines import analyze_product
from fbapulse.repository import SQLiteCatalogRepository

STATIC_HTML = Path(__file__).resolve().parent / "static" / "index.html"


class PortfolioSummary(BaseModel):
    total_skus: int
    avg_net_margin_pct: float
    avg_roi_pct: float
    avg_seo_score: float
    critical_restock_count: int
    estimated_monthly_profit: float


def get_repo() -> SQLiteCatalogRepository:
    repo = SQLiteCatalogRepository(os.environ.get("FBAPULSE_DB_PATH", "fbapulse.db"))
    repo.seed_defaults()
    return repo


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    get_repo()
    yield


app = FastAPI(
    title="FbaPulse Seller Intelligence API",
    version="1.0.0",
    description="Amazon FBA unit-economics, AI listing SEO scorer & restock forecasting service.",
    lifespan=lifespan,
)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def serve_dashboard() -> str:
    if STATIC_HTML.exists():
        return STATIC_HTML.read_text(encoding="utf-8")
    return "<h1>FbaPulse API Running</h1>"


@app.get("/api/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "version": "1.0.0"}


@app.get("/api/products", response_model=list[ProductIntelligence])
def list_catalog(marketplace: Optional[Marketplace] = None) -> list[ProductIntelligence]:
    items = get_repo().list_all(marketplace=marketplace)
    return [analyze_product(item) for item in items]


@app.get("/api/summary", response_model=PortfolioSummary)
def portfolio_summary(marketplace: Optional[Marketplace] = None) -> PortfolioSummary:
    records = list_catalog(marketplace=marketplace)
    if not records:
        return PortfolioSummary(
            total_skus=0,
            avg_net_margin_pct=0.0,
            avg_roi_pct=0.0,
            avg_seo_score=0.0,
            critical_restock_count=0,
            estimated_monthly_profit=0.0,
        )
    n = len(records)
    monthly = sum(r.margin.net_profit * r.restock.weighted_daily_velocity * 30.0 for r in records)
    crit = sum(1 for r in records if r.restock.urgency == RestockUrgency.CRITICAL)
    return PortfolioSummary(
        total_skus=n,
        avg_net_margin_pct=round(sum(r.margin.net_margin_pct for r in records) / n, 1),
        avg_roi_pct=round(sum(r.margin.roi_pct for r in records) / n, 1),
        avg_seo_score=round(sum(r.seo_audit.seo_score for r in records) / n, 1),
        critical_restock_count=crit,
        estimated_monthly_profit=round(monthly, 2),
    )


@app.post("/api/products", response_model=ProductIntelligence, status_code=201)
def upsert_catalog_product(payload: ProductCreate) -> ProductIntelligence:
    saved = get_repo().upsert(payload)
    return analyze_product(saved)


@app.post("/api/simulate", response_model=ProductIntelligence)
def simulate_product(payload: ProductCreate) -> ProductIntelligence:
    return analyze_product(payload)
