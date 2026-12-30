from __future__ import annotations

import json
import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

DEFAULT_DATABASE = Path(os.environ.get("LOGISTICS_DB_PATH", "var/logistics.db"))


def utc_now() -> str:
    """Return a sortable, timezone-aware UTC timestamp for persisted events."""
    return datetime.now(UTC).isoformat(timespec="microseconds")


def connect(database_path: str | Path | None = None) -> sqlite3.Connection:
    """Open a short-lived SQLite connection with safe local database defaults."""
    selected = Path(database_path) if database_path is not None else DEFAULT_DATABASE
    if str(selected) != ":memory:":
        selected.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(selected), timeout=15, isolation_level=None)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 15000")
    if str(selected) != ":memory:":
        connection.execute("PRAGMA journal_mode = WAL")
    return connection


@contextmanager
def transaction(database_path: str | Path | None = None) -> Iterator[sqlite3.Connection]:
    """Run a write transaction that serializes inventory-changing operations."""
    connection = connect(database_path)
    try:
        connection.execute("BEGIN IMMEDIATE")
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def read_connection(database_path: str | Path | None = None) -> sqlite3.Connection:
    """Create a read connection; callers own and must close the returned handle."""
    return connect(database_path)


def encode(value: Any) -> str:
    """Serialize JSON values consistently for hashing, display, and audit records."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def decode(value: str | None, default: Any = None) -> Any:
    """Decode a persisted JSON value without leaking parser details to callers."""
    if value is None:
        return default
    try:
        return json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return default


SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    address TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active'
);
CREATE TABLE IF NOT EXISTS products (
    id TEXT PRIMARY KEY,
    sku TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
    cold_min REAL,
    cold_max REAL,
    serialized INTEGER NOT NULL DEFAULT 0 CHECK (serialized IN (0, 1)),
    status TEXT NOT NULL DEFAULT 'active'
);
CREATE TABLE IF NOT EXISTS warehouses (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    address TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS inventory (
    id TEXT PRIMARY KEY,
    product_id TEXT NOT NULL REFERENCES products(id),
    warehouse_id TEXT NOT NULL REFERENCES warehouses(id),
    lot_number TEXT NOT NULL,
    serial_number TEXT,
    quantity INTEGER NOT NULL CHECK (quantity >= 0),
    reserved_quantity INTEGER NOT NULL DEFAULT 0 CHECK (reserved_quantity >= 0),
    location TEXT NOT NULL,
    expires_on TEXT,
    temperature_c REAL,
    CHECK (reserved_quantity <= quantity),
    UNIQUE(product_id, warehouse_id, lot_number, serial_number)
);
CREATE TABLE IF NOT EXISTS master_records (
    id TEXT PRIMARY KEY,
    resource TEXT NOT NULL,
    name TEXT NOT NULL,
    reference TEXT NOT NULL,
    status TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(resource, reference)
);
CREATE TABLE IF NOT EXISTS orders (
    id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL REFERENCES customers(id),
    external_reference TEXT NOT NULL,
    status TEXT NOT NULL,
    currency TEXT NOT NULL DEFAULT 'BRL',
    total_cents INTEGER NOT NULL CHECK(total_cents >= 0),
    shipping_address TEXT NOT NULL,
    created_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(customer_id, external_reference)
);
CREATE TABLE IF NOT EXISTS order_lines (
    id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id TEXT NOT NULL REFERENCES products(id),
    sku TEXT NOT NULL,
    product_name TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    unit_price_cents INTEGER NOT NULL CHECK(unit_price_cents >= 0)
);
CREATE TABLE IF NOT EXISTS idempotency_records (
    principal_id TEXT NOT NULL,
    key_value TEXT NOT NULL,
    body_hash TEXT NOT NULL,
    order_id TEXT NOT NULL REFERENCES orders(id),
    created_at TEXT NOT NULL,
    PRIMARY KEY(principal_id, key_value)
);
CREATE TABLE IF NOT EXISTS allocations (
    id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL REFERENCES orders(id),
    inventory_id TEXT NOT NULL REFERENCES inventory(id),
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    picked_quantity INTEGER NOT NULL DEFAULT 0 CHECK(picked_quantity >= 0),
    UNIQUE(order_id, inventory_id)
);
CREATE TABLE IF NOT EXISTS shipments (
    id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL UNIQUE REFERENCES orders(id),
    carrier_id TEXT NOT NULL,
    fleet_vehicle_id TEXT NOT NULL,
    route_id TEXT NOT NULL,
    tracking_number TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    dispatched_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tracking_events (
    id TEXT PRIMARY KEY,
    shipment_id TEXT NOT NULL REFERENCES shipments(id),
    event_code TEXT NOT NULL,
    description TEXT NOT NULL,
    location TEXT NOT NULL,
    occurred_at TEXT NOT NULL,
    actor_id TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sensor_readings (
    id TEXT PRIMARY KEY,
    shipment_id TEXT NOT NULL REFERENCES shipments(id),
    product_id TEXT NOT NULL REFERENCES products(id),
    temperature_c REAL NOT NULL,
    within_range INTEGER NOT NULL CHECK(within_range IN (0, 1)),
    recorded_at TEXT NOT NULL,
    device_id TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS proofs_of_delivery (
    id TEXT PRIMARY KEY,
    shipment_id TEXT NOT NULL UNIQUE REFERENCES shipments(id),
    recipient_name TEXT NOT NULL,
    delivered_at TEXT NOT NULL,
    condition TEXT NOT NULL,
    notes TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS invoices (
    id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL UNIQUE REFERENCES orders(id),
    invoice_number TEXT NOT NULL UNIQUE,
    amount_cents INTEGER NOT NULL CHECK(amount_cents >= 0),
    status TEXT NOT NULL,
    issued_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS payment_transactions (
    id TEXT PRIMARY KEY,
    invoice_id TEXT NOT NULL REFERENCES invoices(id),
    external_reference TEXT NOT NULL UNIQUE,
    amount_cents INTEGER NOT NULL CHECK(amount_cents >= 0),
    status TEXT NOT NULL,
    received_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS reconciliation_runs (
    id TEXT PRIMARY KEY,
    transaction_count INTEGER NOT NULL,
    matched_count INTEGER NOT NULL,
    unmatched_count INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    created_by TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_id TEXT NOT NULL,
    actor_role TEXT NOT NULL,
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    details_json TEXT NOT NULL,
    occurred_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS notifications (
    id TEXT PRIMARY KEY,
    recipient_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    message TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    read_at TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_inventory_product_expiry
    ON inventory(product_id, expires_on, warehouse_id);
CREATE INDEX IF NOT EXISTS idx_orders_customer_created
    ON orders(customer_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_tracking_shipment_time
    ON tracking_events(shipment_id, occurred_at);
CREATE INDEX IF NOT EXISTS idx_audit_entity_time
    ON audit_log(entity_type, entity_id, occurred_at);
CREATE INDEX IF NOT EXISTS idx_notifications_recipient_time
    ON notifications(recipient_id, created_at DESC);
"""


def initialize(database_path: str | Path | None = None) -> None:
    """Create schema and deterministic synthetic reference data, once per database."""
    connection = connect(database_path)
    try:
        connection.executescript(SCHEMA)
        seed_demo_data(connection)
    finally:
        connection.close()


def seed_demo_data(connection: sqlite3.Connection) -> None:
    """Load reproducible catalog and stock data used by the local demo interface."""
    connection.execute(
        "INSERT OR IGNORE INTO customers(id,name,email,address) VALUES(?,?,?,?)",
        ("customer-demo", "Acme Clínica Demonstrativa", "compras@example.test", "Av. Paulista 1000, São Paulo, SP"),
    )
    products = [
        ("product-cold", "VAC-001", "Vacina demonstrativa", 12990, 2.0, 8.0, 0, "active"),
        ("product-serial", "SENSOR-009", "Sensor serializado", 45900, None, None, 1, "active"),
        ("product-box", "BOX-010", "Kit de embalagem térmica", 2490, None, None, 0, "active"),
    ]
    connection.executemany(
        "INSERT OR IGNORE INTO products(id,sku,name,price_cents,cold_min,cold_max,serialized,status) VALUES(?,?,?,?,?,?,?,?)",
        products,
    )
    connection.execute(
        "INSERT OR IGNORE INTO warehouses(id,code,name,address) VALUES(?,?,?,?)",
        ("warehouse-sp", "SP-01", "Centro de Distribuição São Paulo", "Rod. Anhanguera km 18, São Paulo, SP"),
    )
    stock = [
        ("stock-vac-a", "product-cold", "warehouse-sp", "LOT-VAC-2027-01", None, 60, 0, "A-01-01", "2027-12-31", 5.0),
        ("stock-vac-b", "product-cold", "warehouse-sp", "LOT-VAC-2027-03", None, 40, 0, "A-01-02", "2028-03-31", 4.5),
        (
            "stock-sensor-01",
            "product-serial",
            "warehouse-sp",
            "LOT-SENSOR-01",
            "SN-SENSOR-1001",
            1,
            0,
            "B-02-01",
            None,
            None,
        ),
        (
            "stock-sensor-02",
            "product-serial",
            "warehouse-sp",
            "LOT-SENSOR-01",
            "SN-SENSOR-1002",
            1,
            0,
            "B-02-02",
            None,
            None,
        ),
        ("stock-box", "product-box", "warehouse-sp", "LOT-BOX-01", None, 100, 0, "C-01-01", None, None),
    ]
    connection.executemany(
        """INSERT OR IGNORE INTO inventory
        (id,product_id,warehouse_id,lot_number,serial_number,quantity,reserved_quantity,location,expires_on,temperature_c)
        VALUES(?,?,?,?,?,?,?,?,?,?)""",
        stock,
    )
    now = utc_now()
    seed_records = [
        ("suppliers", "supplier-demo", "Distribuidora BioSegura", "SUP-BIO-01", {"lead_days": 4, "incoterm": "DAP"}),
        (
            "purchase_orders",
            "po-demo",
            "Compra inicial de demonstração",
            "PO-DEMO-001",
            {
                "supplier_id": "supplier-demo",
                "status": "received",
                "currency": "BRL",
                "lines": [
                    {"sku": "VAC-001", "ordered_quantity": 100, "received_quantity": 100, "unit_cost_cents": 8000},
                    {"sku": "BOX-010", "ordered_quantity": 100, "received_quantity": 100, "unit_cost_cents": 1200},
                ],
            },
        ),
        (
            "locations",
            "location-a0101",
            "Rua A posição 01-01",
            "A-01-01",
            {"warehouse_id": "warehouse-sp", "zone": "cold"},
        ),
        (
            "routes",
            "route-demo",
            "Rota São Paulo capital",
            "RTE-SP-CAP",
            {"distance_km": 34, "stops": ["SP-01", "customer-demo"]},
        ),
        (
            "fleet",
            "vehicle-demo",
            "Van refrigerada demo",
            "FLEET-THERM-01",
            {"plate": "ABC1D23", "capacity_kg": 850, "reefer": True},
        ),
        (
            "carriers",
            "carrier-demo",
            "Transportadora Simulada",
            "CARRIER-DEMO",
            {"service": "cold-chain-express", "simulated": True},
        ),
        (
            "customs_documents",
            "customs-demo",
            "Declaração sintética de importação",
            "DI-DEMO-001",
            {"kind": "DI", "status": "validated", "country_of_origin": "BR"},
        ),
    ]
    for resource, record_id, name, reference, payload in seed_records:
        record_status = "received" if resource == "purchase_orders" else "active"
        connection.execute(
            """INSERT OR IGNORE INTO master_records
            (id,resource,name,reference,status,payload_json,created_at,updated_at)
            VALUES(?,?,?,?,?,?,?,?)""",
            (record_id, resource, name, reference, record_status, encode(payload), now, now),
        )
