from __future__ import annotations

import math
import sqlite3
import uuid
from dataclasses import dataclass
from typing import Any

from .database import decode, encode, read_connection, transaction, utc_now


@dataclass(frozen=True)
class ResourceRule:
    """Declarative validation rules for a first-class master-data resource."""

    required: tuple[str, ...]
    writable_roles: tuple[str, ...] = ("admin",)


RESOURCE_RULES: dict[str, ResourceRule] = {
    "suppliers": ResourceRule(("name", "reference", "payload")),
    "locations": ResourceRule(("name", "reference", "payload"), ("admin", "warehouse_operator")),
    "routes": ResourceRule(("name", "reference", "payload")),
    "fleet": ResourceRule(("name", "reference", "payload")),
    "carriers": ResourceRule(("name", "reference", "payload")),
    "customs_documents": ResourceRule(("name", "reference", "payload"), ("admin", "warehouse_operator")),
}


def _record_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "resource": row["resource"],
        "name": row["name"],
        "reference": row["reference"],
        "status": row["status"],
        "payload": decode(row["payload_json"], {}),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def list_resource(resource: str, limit: int = 100) -> list[dict[str, Any]]:
    """Return a bounded resource view assembled from normalized workflow tables."""
    if resource == "products":
        connection = read_connection()
        try:
            rows = connection.execute("SELECT * FROM products ORDER BY sku LIMIT ?", (limit,)).fetchall()
            return [
                {
                    "id": row["id"],
                    "sku": row["sku"],
                    "name": row["name"],
                    "price_cents": row["price_cents"],
                    "cold_min": row["cold_min"],
                    "cold_max": row["cold_max"],
                    "serialized": bool(row["serialized"]),
                    "status": row["status"],
                }
                for row in rows
            ]
        finally:
            connection.close()
    if resource == "warehouses":
        connection = read_connection()
        try:
            rows = connection.execute("SELECT * FROM warehouses ORDER BY code LIMIT ?", (limit,)).fetchall()
            return [dict(row) for row in rows]
        finally:
            connection.close()
    if resource == "customers":
        connection = read_connection()
        try:
            rows = connection.execute(
                "SELECT id,name,email,address,status FROM customers ORDER BY name LIMIT ?",
                (limit,),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            connection.close()
    if resource == "inventory":
        connection = read_connection()
        try:
            rows = connection.execute(
                """SELECT i.*,p.sku,p.name AS product_name,w.code AS warehouse_code,
                i.quantity-i.reserved_quantity AS available_quantity
                FROM inventory i JOIN products p ON p.id=i.product_id
                JOIN warehouses w ON w.id=i.warehouse_id ORDER BY p.sku,i.expires_on LIMIT ?""",
                (limit,),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            connection.close()
    if resource in RESOURCE_RULES or resource in {"purchase_orders", "receipts", "proofs_of_delivery", "returns"}:
        connection = read_connection()
        try:
            rows = connection.execute(
                "SELECT * FROM master_records WHERE resource=? ORDER BY created_at DESC LIMIT ?",
                (resource, limit),
            ).fetchall()
            return [_record_dict(row) for row in rows]
        finally:
            connection.close()
    raise ValueError(f"Unknown catalog resource: {resource}")


def create_master_record(resource: str, values: dict[str, Any], principal: Any) -> dict[str, Any]:
    """Validate and persist a supplier, purchase, location, route, fleet, or carrier."""
    rule = RESOURCE_RULES.get(resource)
    if rule is None:
        raise ValueError("Resource is not writable through master-data registration")
    if principal.role not in rule.writable_roles:
        raise PermissionError("Role is not allowed to register this resource")
    missing = [field for field in rule.required if field not in values]
    if missing:
        raise ValueError(f"Required fields missing: {', '.join(missing)}")
    name = str(values["name"]).strip()
    reference = str(values["reference"]).strip()
    payload = values["payload"]
    if not name or len(name) > 160 or not reference or len(reference) > 80:
        raise ValueError("Name and reference must be non-empty and within their length limits")
    if not isinstance(payload, dict):
        raise ValueError("Payload must be a JSON object")
    if len(encode(payload)) > 16000:
        raise ValueError("Payload is too large")
    now = utc_now()
    record_id = f"{resource[:-1] if resource.endswith('s') else resource}-{uuid.uuid4().hex[:12]}"
    status = str(values.get("status", "active")).strip().lower()
    if status not in {"active", "draft", "inactive", "received", "validated"}:
        raise ValueError("Unsupported master-data status")
    with transaction() as connection:
        try:
            connection.execute(
                """INSERT INTO master_records
                (id,resource,name,reference,status,payload_json,created_at,updated_at)
                VALUES(?,?,?,?,?,?,?,?)""",
                (record_id, resource, name, reference, status, encode(payload), now, now),
            )
        except sqlite3.IntegrityError as error:
            raise ValueError("Reference already exists for this resource") from error
        connection.execute(
            """INSERT INTO audit_log
            (actor_id,actor_role,action,entity_type,entity_id,details_json,occurred_at)
            VALUES(?,?,?,?,?,?,?)""",
            (
                principal.id,
                principal.role,
                "master_record.created",
                resource,
                record_id,
                encode({"reference": reference}),
                now,
            ),
        )
        row = connection.execute("SELECT * FROM master_records WHERE id=?", (record_id,)).fetchone()
    return _record_dict(row)


def create_product(values: dict[str, Any], principal: Any) -> dict[str, Any]:
    """Register a sellable product and its optional temperature envelope."""
    if principal.role != "admin":
        raise PermissionError("Only an administrator can register products")
    name = str(values.get("name", "")).strip()
    sku = str(values.get("sku", "")).strip().upper()
    price = values.get("price_cents")
    cold_min = values.get("cold_min")
    cold_max = values.get("cold_max")
    serialized = bool(values.get("serialized", False))
    if not name or len(name) > 160 or not sku or len(sku) > 48:
        raise ValueError("Product name and SKU are required and length-limited")
    if isinstance(price, bool) or not isinstance(price, int) or price < 0:
        raise ValueError("price_cents must be a non-negative integer")
    if (cold_min is None) != (cold_max is None):
        raise ValueError("Both cold_min and cold_max are required for cold-chain products")
    if cold_min is not None and (float(cold_min) > float(cold_max) or float(cold_min) < -80 or float(cold_max) > 60):
        raise ValueError("Temperature envelope is invalid")
    if cold_min is not None and (not math.isfinite(float(cold_min)) or not math.isfinite(float(cold_max))):
        raise ValueError("Temperature envelope must use finite values")
    product_id = f"product-{uuid.uuid4().hex[:12]}"
    with transaction() as connection:
        try:
            connection.execute(
                """INSERT INTO products(id,sku,name,price_cents,cold_min,cold_max,serialized)
                VALUES(?,?,?,?,?,?,?)""",
                (product_id, sku, name, price, cold_min, cold_max, int(serialized)),
            )
        except sqlite3.IntegrityError as error:
            raise ValueError("SKU already exists") from error
        now = utc_now()
        connection.execute(
            """INSERT INTO audit_log
            (actor_id,actor_role,action,entity_type,entity_id,details_json,occurred_at)
            VALUES(?,?,?,?,?,?,?)""",
            (principal.id, principal.role, "product.created", "product", product_id, encode({"sku": sku}), now),
        )
        row = connection.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
    return {
        "id": row["id"],
        "sku": row["sku"],
        "name": row["name"],
        "price_cents": row["price_cents"],
        "cold_min": row["cold_min"],
        "cold_max": row["cold_max"],
        "serialized": bool(row["serialized"]),
        "status": row["status"],
    }


def create_warehouse(values: dict[str, Any], principal: Any) -> dict[str, Any]:
    """Register a distribution center with a unique operational code."""
    if principal.role != "admin":
        raise PermissionError("Only an administrator can register a warehouse")
    name = str(values.get("name", "")).strip()
    code = str(values.get("code", "")).strip().upper()
    address = str(values.get("address", "")).strip()
    if not name or len(name) > 160 or not code or len(code) > 40 or not address or len(address) > 240:
        raise ValueError("Warehouse name, code, and address are required and length-limited")
    warehouse_id = f"warehouse-{uuid.uuid4().hex[:12]}"
    with transaction() as connection:
        try:
            connection.execute(
                "INSERT INTO warehouses(id,code,name,address) VALUES(?,?,?,?)",
                (warehouse_id, code, name, address),
            )
        except sqlite3.IntegrityError as error:
            raise ValueError("Warehouse code already exists") from error
        now = utc_now()
        connection.execute(
            """INSERT INTO audit_log
            (actor_id,actor_role,action,entity_type,entity_id,details_json,occurred_at)
            VALUES(?,?,?,?,?,?,?)""",
            (principal.id, principal.role, "warehouse.created", "warehouse", warehouse_id, encode({"code": code}), now),
        )
        row = connection.execute("SELECT * FROM warehouses WHERE id=?", (warehouse_id,)).fetchone()
    return dict(row)


def create_customer(values: dict[str, Any], principal: Any) -> dict[str, Any]:
    """Register a customer account without allowing callers to set its identifier."""
    if principal.role != "admin":
        raise PermissionError("Only an administrator can register a customer")
    name = str(values.get("name", "")).strip()
    email = str(values.get("email", "")).strip().lower()
    address = str(values.get("address", "")).strip()
    if not name or len(name) > 160 or "@" not in email or len(email) > 180 or not address or len(address) > 300:
        raise ValueError("Customer name, email, and address are required and must be valid")
    customer_id = f"customer-{uuid.uuid4().hex[:12]}"
    with transaction() as connection:
        try:
            connection.execute(
                "INSERT INTO customers(id,name,email,address) VALUES(?,?,?,?)", (customer_id, name, email, address)
            )
        except sqlite3.IntegrityError as error:
            raise ValueError("Customer email already exists") from error
        now = utc_now()
        connection.execute(
            """INSERT INTO audit_log
            (actor_id,actor_role,action,entity_type,entity_id,details_json,occurred_at)
            VALUES(?,?,?,?,?,?,?)""",
            (principal.id, principal.role, "customer.created", "customer", customer_id, encode({"email": email}), now),
        )
        return {"id": customer_id, "name": name, "email": email, "address": address, "status": "active"}
