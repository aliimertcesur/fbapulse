from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

from fbapulse.domain import Marketplace, ProductCreate
from fbapulse.seed_data import default_catalog


class SQLiteCatalogRepository:
    def __init__(self, db_path: Optional[str] = None) -> None:
        self._db_path = str(Path(db_path or "fbapulse.db"))
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS products ("
                "sku TEXT PRIMARY KEY, marketplace TEXT NOT NULL, "
                "category TEXT NOT NULL, sale_price REAL NOT NULL, "
                "payload_json TEXT NOT NULL)"
            )

    def upsert(self, item: ProductCreate) -> ProductCreate:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO products VALUES (?, ?, ?, ?, ?) "
                "ON CONFLICT(sku) DO UPDATE SET marketplace=excluded.marketplace, "
                "category=excluded.category, sale_price=excluded.sale_price, "
                "payload_json=excluded.payload_json",
                (
                    item.sku,
                    item.marketplace.value,
                    item.category,
                    item.sale_price,
                    item.model_dump_json(),
                ),
            )
        return item

    def list_all(self, marketplace: Optional[Marketplace] = None) -> list[ProductCreate]:
        sql = "SELECT payload_json FROM products"
        params: tuple[str, ...] = ()
        if marketplace is not None:
            sql += " WHERE marketplace = ?"
            params = (marketplace.value,)
        sql += " ORDER BY sku ASC"
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [ProductCreate.model_validate_json(r["payload_json"]) for r in rows]

    def seed_defaults(self) -> None:
        if not self.list_all():
            for item in default_catalog():
                self.upsert(item)
