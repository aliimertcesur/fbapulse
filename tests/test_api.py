from __future__ import annotations

import os
from pathlib import Path

from fastapi.testclient import TestClient

from fbapulse.api import app


def _client(tmp_path: Path) -> TestClient:
    os.environ["FBAPULSE_DB_PATH"] = str(tmp_path / "test_fba.db")
    return TestClient(app)


def test_health_and_dashboard_route(tmp_path: Path) -> None:
    client = _client(tmp_path)
    assert client.get("/api/health").json()["status"] == "ok"
    assert client.get("/").status_code == 200


def test_seeded_catalog_and_marketplace_filter(tmp_path: Path) -> None:
    client = _client(tmp_path)
    assert len(client.get("/api/products").json()) == 4
    az_items = client.get("/api/products?marketplace=AZ").json()
    assert len(az_items) == 1
    assert az_items[0]["product"]["sku"] == "FBA-AZ-CABLE-03"


def test_portfolio_summary_aggregates_kpis(tmp_path: Path) -> None:
    client = _client(tmp_path)
    summary = client.get("/api/summary").json()
    assert summary["total_skus"] == 4
    assert summary["estimated_monthly_profit"] > 2000.0
    assert summary["critical_restock_count"] >= 1


def test_upsert_and_stateless_simulation(tmp_path: Path) -> None:
    client = _client(tmp_path)
    payload = {
        "sku": "FBA-AZ-LAMP-09",
        "title": (
            "Rechargeable LED Desk Lamp Cordless Touch Dimmable Reading Light "
            "with USB-C Fast Charging Port"
        ),
        "category": "Lighting",
        "marketplace": "AZ",
        "sale_price": 32.0,
        "unit_cost": 6.5,
        "inbound_shipping": 1.5,
        "target_keywords": ["led desk lamp", "dimmable reading light"],
    }
    sim = client.post("/api/simulate", json=payload)
    assert sim.status_code == 200
    assert sim.json()["margin"]["net_profit"] > 12.0
    created = client.post("/api/products", json=payload)
    assert created.status_code == 201
    assert len(client.get("/api/products").json()) == 5
