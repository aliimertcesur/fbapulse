# FbaPulse

<p>
  <img src="https://github.com/aliimertcesur/fbapulse/actions/workflows/ci.yml/badge.svg?branch=main" alt="Python CI" />
  <img src="https://img.shields.io/badge/Python-3.9%2B%20%7C%203.12-3776AB?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License" />
</p>

**FbaPulse** is an AI-assisted **Amazon FBA product catalog, unit-economics margin simulator, A9 listing SEO scorer, and inventory restock forecasting API & console** built with **Python**, **FastAPI**, **SQLite**, and **Pydantic v2**.

## Console & OpenAPI Preview

| Seller Intelligence & Launch Simulator | OpenAPI 3.1 Swagger Explorer |
| :---: | :---: |
| <img src="docs/screenshots/dashboard.png" width="440" alt="FbaPulse Console" /> | <img src="docs/screenshots/openapi.png" width="440" alt="OpenAPI Docs" /> |

## Key Engineering Highlights

- **Amazon FBA Unit-Economics Engine (`engines.py`)**: Computes referral fees (with `$0.30` minimum floor), weight-tiered `STANDARD` / `OVERSIZE` fulfillment fees, monthly storage costs, landed COGS, net margin, ROI %, and break-even PPC ACOS %.
- **Token-Weighted AI Listing SEO Scorer**: Evaluates product titles and benefit bullets against high-intent target keywords using A9 hero-prefix weighting (`first 80 chars` boost) and structural conversion heuristics.
- **Velocity-Weighted Restock Forecaster**: Combines 7-day (`65%`) and 30-day (`35%`) sales velocity to compute days of cover, lead-time reorder thresholds, and `CRITICAL` / `REORDER_SOON` alerts.
- **Multi-Marketplace SQLite Catalog (`US`, `AZ`, `TR`)**: Hybrid relational + Pydantic JSON schema supporting atomic `ON CONFLICT(sku) DO UPDATE` upserts and marketplace filtering.
- **Automated Quality Gate**: Verified on every push via `Ruff` static analysis and **11 `Pytest` unit & `TestClient` integration tests** on Ubuntu Python 3.12 CI.

## Quick Start

    python3 -m venv .venv
    .venv/bin/pip install -e ".[dev]"
    .venv/bin/ruff check src tests
    .venv/bin/pytest -v
    .venv/bin/uvicorn fbapulse.api:app --reload

Open `http://127.0.0.1:8000` for the Seller Console or `http://127.0.0.1:8000/docs` for interactive OpenAPI documentation.

## License

Released under the [MIT License](LICENSE).
