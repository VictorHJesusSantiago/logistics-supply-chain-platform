from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response, status
from pydantic import BaseModel, Field

from .auth import (
    Principal,
    current_principal,
    permissions_for,
    require_permissions,
    require_roles,
    role_description,
)
from .catalog import create_customer, create_master_record, create_product, create_warehouse, list_resource
from .database import decode, read_connection
from .workflows import (
    DomainError,
    add_tracking_event,
    approve_purchase_order,
    create_order,
    create_purchase_order,
    dashboard_summary,
    dispatch_order,
    get_order,
    issue_invoice,
    list_audit_events,
    list_notifications,
    list_orders,
    list_shipments,
    pack_order,
    pick_order,
    receive_purchase_order,
    receive_return,
    receive_stock,
    reconcile_payments,
    record_delivery,
    record_payment,
    record_sensor_reading,
    request_return,
    reserve_order,
)

router = APIRouter(prefix="/api")
ADMIN = require_roles("admin")
WAREHOUSE = require_roles("admin", "warehouse_operator")
DISPATCH = require_roles("admin", "warehouse_operator")
CARRIER = require_roles("admin", "carrier")
OPS_READ = require_roles("admin", "warehouse_operator", "carrier")
BILLING = require_permissions("billing.manage")
AUDIT = require_permissions("audit.read")
ORDER_CREATE = require_permissions("orders.create")


class OrderLineInput(BaseModel):
    sku: str = Field(min_length=1, max_length=48)
    quantity: int = Field(ge=1, le=1000)


class OrderInput(BaseModel):
    lines: list[OrderLineInput] = Field(min_length=1, max_length=50)
    customer_id: str | None = Field(default=None, max_length=80)
    external_reference: str | None = Field(default=None, max_length=80)
    shipping_address: str | None = Field(default=None, max_length=300)


class RecordInput(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    reference: str = Field(min_length=1, max_length=80)
    payload: dict[str, Any]
    status: str = "active"


class ProductInput(BaseModel):
    sku: str = Field(min_length=1, max_length=48)
    name: str = Field(min_length=1, max_length=160)
    price_cents: int = Field(ge=0)
    cold_min: float | None = None
    cold_max: float | None = None
    serialized: bool = False


class WarehouseInput(BaseModel):
    code: str = Field(min_length=1, max_length=40)
    name: str = Field(min_length=1, max_length=160)
    address: str = Field(min_length=1, max_length=240)


class CustomerInput(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    email: str = Field(min_length=3, max_length=180)
    address: str = Field(min_length=1, max_length=300)


class DispatchInput(BaseModel):
    carrier_id: str = "carrier-demo"
    fleet_vehicle_id: str = "vehicle-demo"
    route_id: str = "route-demo"


class TrackingInput(BaseModel):
    event_code: str
    location: str | None = Field(default=None, max_length=160)
    description: str | None = Field(default=None, max_length=240)


class SensorInput(BaseModel):
    temperature_c: float = Field(ge=-100, le=100)
    product_id: str | None = None
    device_id: str | None = Field(default=None, max_length=80)


class DeliveryInput(BaseModel):
    recipient_name: str = Field(min_length=1, max_length=120)
    condition: str = "good"
    notes: str = Field(default="", max_length=500)


class ReceiptInput(BaseModel):
    product_id: str
    warehouse_id: str = "warehouse-sp"
    lot_number: str = Field(min_length=1, max_length=80)
    serial_number: str | None = Field(default=None, max_length=120)
    quantity: int = Field(ge=1, le=10000)
    location: str = Field(min_length=1, max_length=80)
    expires_on: str | None = None
    temperature_c: float | None = None


class PaymentInput(BaseModel):
    amount_cents: int = Field(ge=0)
    external_reference: str = Field(min_length=1, max_length=120)


class ReturnLineInput(BaseModel):
    sku: str = Field(min_length=1, max_length=48)
    quantity: int = Field(ge=1, le=1000)


class ReturnInput(BaseModel):
    order_id: str
    reason: str = Field(min_length=1, max_length=300)
    lines: list[ReturnLineInput] = Field(min_length=1, max_length=50)


class ReturnInspectionInput(BaseModel):
    condition: str


class PurchaseLineInput(BaseModel):
    sku: str = Field(min_length=1, max_length=48)
    quantity: int = Field(ge=1, le=10000)
    unit_cost_cents: int = Field(ge=0)


class PurchaseOrderInput(BaseModel):
    supplier_id: str = Field(min_length=1, max_length=80)
    reference: str = Field(min_length=1, max_length=80)
    lines: list[PurchaseLineInput] = Field(min_length=1, max_length=50)


class PurchaseReceiptInput(BaseModel):
    sku: str = Field(min_length=1, max_length=48)
    quantity: int = Field(ge=1, le=10000)
    lot_number: str = Field(min_length=1, max_length=80)
    location: str = Field(min_length=1, max_length=80)
    warehouse_id: str = "warehouse-sp"
    serial_number: str | None = Field(default=None, max_length=120)
    expires_on: str | None = None
    temperature_c: float | None = None


@router.get("/health")
def health() -> dict[str, str]:
    """Expose an unauthenticated local health check without database details."""
    return {"status": "ok", "service": "logistics-supply-chain-platform"}


@router.get("/session")
def session(principal: Principal = Depends(current_principal)) -> dict[str, Any]:
    """Return the minimum identity context needed by the web dashboard."""
    return {
        "id": principal.id,
        "role": principal.role,
        "description": role_description(principal),
        "permissions": permissions_for(principal),
        "customer_id": principal.customer_id,
        "carrier_id": principal.carrier_id,
    }


@router.get("/dashboard")
def dashboard(principal: Principal = Depends(OPS_READ)) -> dict[str, Any]:
    """Summarize workload, available stock, shipments, billing, and sensor alerts."""
    return dashboard_summary()


@router.get("/data/{resource}")
def read_resource(
    resource: str, limit: int = Query(default=100, ge=1, le=500), principal: Principal = Depends(current_principal)
) -> list[dict[str, Any]]:
    """Read master data and operational records with role-aware tenant scope."""
    if resource == "orders":
        return list_orders(principal, limit)
    if resource == "shipments":
        if principal.role == "customer":
            raise HTTPException(403, "Shipment list is available to operations and the assigned carrier")
        return list_shipments(principal, limit)
    if resource == "notifications":
        return list_notifications(principal, limit)
    if resource in {"audit", "audit_log"}:
        if principal.role != "admin":
            raise HTTPException(403, "Audit history is restricted to administrators")
        return list_audit_events(limit)
    if principal.role == "customer" and resource not in {
        "products",
        "warehouses",
        "proofs_of_delivery",
        "invoices",
        "returns",
    }:
        raise HTTPException(403, "Customer access is limited to product and warehouse catalogs")
    if resource == "customers" and principal.role not in {"admin", "warehouse_operator"}:
        raise HTTPException(403, "Customer directory is restricted to operations")
    if resource in {
        "receipts",
        "proofs_of_delivery",
        "invoices",
        "tracking",
        "cold_chain",
        "payments",
        "reconciliations",
        "returns",
    }:
        if principal.role not in {"admin", "warehouse_operator", "carrier", "customer"}:
            raise HTTPException(403, "Operational records are not available to this role")
        return _read_operational_resource(resource, limit, principal)
    try:
        return list_resource(resource, limit)
    except ValueError as error:
        raise HTTPException(404, str(error)) from error


def _read_operational_resource(resource: str, limit: int, principal: Principal) -> list[dict[str, Any]]:
    """Map dashboard resource names to explicit relational query projections."""
    connection = read_connection()
    try:
        if resource == "receipts":
            rows = connection.execute(
                "SELECT * FROM master_records WHERE resource='receipts' ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [_master_projection(row) for row in rows]
        if resource == "proofs_of_delivery":
            query = """SELECT p.*,s.order_id,s.tracking_number,o.customer_id FROM proofs_of_delivery p
            JOIN shipments s ON s.id=p.shipment_id JOIN orders o ON o.id=s.order_id"""
            parameters: tuple[object, ...] = ()
            if principal.role == "customer":
                query += " WHERE o.customer_id=?"
                parameters = (principal.customer_id,)
            query += " ORDER BY p.delivered_at DESC LIMIT ?"
            rows = connection.execute(query, (*parameters, limit)).fetchall()
            return [dict(row) for row in rows]
        if resource == "invoices":
            query = """SELECT i.*,o.customer_id,o.external_reference FROM invoices i
            JOIN orders o ON o.id=i.order_id"""
            parameters: tuple[object, ...] = ()
            if principal.role == "customer":
                query += " WHERE o.customer_id=?"
                parameters = (principal.customer_id,)
            query += " ORDER BY i.issued_at DESC LIMIT ?"
            rows = connection.execute(query, (*parameters, limit)).fetchall()
            if principal.role == "carrier":
                return []
            return [dict(row) for row in rows]
        if resource == "returns":
            rows = connection.execute(
                "SELECT * FROM master_records WHERE resource='returns' ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
            records = [_master_projection(row) for row in rows]
            if principal.role == "customer":
                records = [
                    record
                    for record in records
                    if connection.execute(
                        "SELECT 1 FROM orders WHERE id=? AND customer_id=?",
                        (record["payload"].get("order_id"), principal.customer_id),
                    ).fetchone()
                ]
            return records
        if resource == "tracking":
            query = """SELECT t.*,s.order_id,s.tracking_number,s.carrier_id FROM tracking_events t
            JOIN shipments s ON s.id=t.shipment_id ORDER BY t.occurred_at DESC LIMIT ?"""
            rows = connection.execute(query, (limit,)).fetchall()
            if principal.role == "carrier":
                rows = [row for row in rows if row["carrier_id"] == principal.carrier_id]
            return [dict(row) for row in rows]
        if resource == "cold_chain":
            query = """SELECT r.*,p.sku,s.order_id,s.tracking_number FROM sensor_readings r
            JOIN products p ON p.id=r.product_id JOIN shipments s ON s.id=r.shipment_id
            ORDER BY r.recorded_at DESC LIMIT ?"""
            rows = connection.execute(query, (limit,)).fetchall()
            if principal.role == "carrier":
                rows = [
                    row
                    for row in rows
                    if connection.execute(
                        "SELECT carrier_id FROM shipments WHERE id=?",
                        (row["shipment_id"],),
                    ).fetchone()[0]
                    == principal.carrier_id
                ]
            return [dict(row) for row in rows]
        if resource == "payments":
            if principal.role != "admin":
                raise HTTPException(403, "Imported remittances are restricted to administrators")
            return [
                dict(row)
                for row in connection.execute(
                    "SELECT * FROM payment_transactions ORDER BY received_at DESC LIMIT ?",
                    (limit,),
                )
            ]
        if resource == "reconciliations":
            if principal.role != "admin":
                raise HTTPException(403, "Financial reconciliation is restricted to administrators")
            return [
                dict(row)
                for row in connection.execute(
                    "SELECT * FROM reconciliation_runs ORDER BY created_at DESC LIMIT ?",
                    (limit,),
                )
            ]
        return []
    finally:
        connection.close()


def _master_projection(row: sqlite3.Row) -> dict[str, Any]:
    """Convert a stored JSON master row into the stable public record shape."""
    return {
        "id": row["id"],
        "resource": row["resource"],
        "name": row["name"],
        "reference": row["reference"],
        "status": row["status"],
        "payload": decode(row["payload_json"], {}),
        "created_at": row["created_at"],
    }


@router.post("/data/products", status_code=status.HTTP_201_CREATED)
def register_product(body: ProductInput, principal: Principal = Depends(ADMIN)) -> dict[str, Any]:
    """Create a product with price, serial tracking, and cold-chain limits."""
    return _domain(lambda: create_product(body.model_dump(), principal))


@router.post("/data/warehouses", status_code=status.HTTP_201_CREATED)
def register_warehouse(body: WarehouseInput, principal: Principal = Depends(ADMIN)) -> dict[str, Any]:
    """Create a new distribution center in the normalized warehouse table."""
    return _domain(lambda: create_warehouse(body.model_dump(), principal))


@router.post("/data/customers", status_code=status.HTTP_201_CREATED)
def register_customer(body: CustomerInput, principal: Principal = Depends(ADMIN)) -> dict[str, Any]:
    """Create a customer account with a stable identity and shipping destination."""
    return _domain(lambda: create_customer(body.model_dump(), principal))


@router.post("/data/{resource}", status_code=status.HTTP_201_CREATED)
def register_master_data(
    resource: str, body: RecordInput, principal: Principal = Depends(current_principal)
) -> dict[str, Any]:
    """Create a supplier, purchase, location, route, carrier, fleet, or customs record."""
    try:
        return create_master_record(resource, body.model_dump(), principal)
    except PermissionError as error:
        raise HTTPException(403, str(error)) from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error


@router.get("/orders")
def orders(principal: Principal = Depends(current_principal)) -> list[dict[str, Any]]:
    """List operational orders while applying customer-specific data isolation."""
    return list_orders(principal)


@router.post("/orders", status_code=status.HTTP_201_CREATED)
def create_customer_order(
    body: OrderInput,
    response: Response,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    principal: Principal = Depends(ORDER_CREATE),
) -> dict[str, Any]:
    """Create a deterministic order response from a caller-supplied idempotency key."""
    payload = body.model_dump(exclude_none=True)
    order, replayed = _domain(lambda: create_order(principal, idempotency_key or "", payload))
    response.status_code = status.HTTP_200_OK if replayed else status.HTTP_201_CREATED
    response.headers["Idempotency-Replayed"] = str(replayed).lower()
    return order


@router.get("/orders/{order_id}")
def order_detail(order_id: str, principal: Principal = Depends(current_principal)) -> dict[str, Any]:
    """Read an order and its lines, lot allocation, shipment, tracking, and invoice."""
    return _domain(lambda: get_order(order_id, principal))


@router.post("/orders/{order_id}/reserve")
def reserve(order_id: str, principal: Principal = Depends(WAREHOUSE)) -> dict[str, Any]:
    """Reserve eligible lot or serial stock with earliest-expiry-first allocation."""
    return _domain(lambda: reserve_order(order_id, principal))


@router.post("/orders/{order_id}/pick")
def pick(order_id: str, principal: Principal = Depends(WAREHOUSE)) -> dict[str, Any]:
    """Confirm item picking from reserved stock locations."""
    return _domain(lambda: pick_order(order_id, principal))


@router.post("/orders/{order_id}/pack")
def pack(order_id: str, principal: Principal = Depends(WAREHOUSE)) -> dict[str, Any]:
    """Complete standard or insulated cold-chain packaging for the order."""
    return _domain(lambda: pack_order(order_id, principal))


@router.post("/orders/{order_id}/dispatch")
def dispatch(order_id: str, body: DispatchInput, principal: Principal = Depends(DISPATCH)) -> dict[str, Any]:
    """Assign a carrier, route, and fleet vehicle and issue a tracking number."""
    return _domain(lambda: dispatch_order(order_id, principal, body.model_dump()))


@router.post("/orders/{order_id}/tracking")
def tracking(order_id: str, body: TrackingInput, principal: Principal = Depends(CARRIER)) -> dict[str, Any]:
    """Accept a scoped carrier movement event and notify the order customer."""
    return _domain(lambda: add_tracking_event(order_id, principal, body.model_dump()))


@router.post("/orders/{order_id}/sensors")
def sensor(order_id: str, body: SensorInput, principal: Principal = Depends(CARRIER)) -> dict[str, Any]:
    """Record a simulated temperature sensor reading and raise range alerts."""
    return _domain(lambda: record_sensor_reading(order_id, principal, body.model_dump()))


@router.post("/orders/{order_id}/delivery")
def delivery(order_id: str, body: DeliveryInput, principal: Principal = Depends(CARRIER)) -> dict[str, Any]:
    """Record recipient, item condition, proof of delivery, and inventory consumption."""
    return _domain(lambda: record_delivery(order_id, principal, body.model_dump()))


@router.post("/orders/{order_id}/invoice", status_code=status.HTTP_201_CREATED)
def invoice(order_id: str, principal: Principal = Depends(BILLING)) -> dict[str, Any]:
    """Issue an invoice once the shipment has a proof-of-delivery record."""
    return _domain(lambda: issue_invoice(order_id, principal))


@router.post("/invoices/{invoice_id}/payments", status_code=status.HTTP_201_CREATED)
def import_payment(invoice_id: str, body: PaymentInput, principal: Principal = Depends(BILLING)) -> dict[str, Any]:
    """Import a synthetic bank statement line for later financial reconciliation."""
    return _domain(lambda: record_payment(invoice_id, principal, body.model_dump()))


@router.post("/reconciliation/run")
def reconciliation(principal: Principal = Depends(BILLING)) -> dict[str, Any]:
    """Match imported payments to invoices by exact amount and preserve run totals."""
    return reconcile_payments(principal)


@router.post("/receipts", status_code=status.HTTP_201_CREATED)
def receipt(body: ReceiptInput, principal: Principal = Depends(WAREHOUSE)) -> dict[str, Any]:
    """Post inbound purchase receipt into a lot, serial, and warehouse location."""
    return _domain(lambda: receive_stock(principal, body.model_dump()))


@router.post("/purchase-orders", status_code=status.HTTP_201_CREATED)
def purchase_order(body: PurchaseOrderInput, principal: Principal = Depends(ADMIN)) -> dict[str, Any]:
    """Create a draft purchase request with a real supplier and product lines."""
    return _domain(lambda: create_purchase_order(principal, body.model_dump()))


@router.post("/purchase-orders/{purchase_id}/approve")
def approve_purchase(purchase_id: str, principal: Principal = Depends(ADMIN)) -> dict[str, Any]:
    """Approve a draft purchase order before warehouse receiving begins."""
    return _domain(lambda: approve_purchase_order(purchase_id, principal))


@router.post("/purchase-orders/{purchase_id}/receive", status_code=status.HTTP_201_CREATED)
def receive_purchase(
    purchase_id: str, body: PurchaseReceiptInput, principal: Principal = Depends(WAREHOUSE)
) -> dict[str, Any]:
    """Receive a bounded purchase line into the warehouse lot or serial ledger."""
    return _domain(lambda: receive_purchase_order(principal, purchase_id, body.model_dump()))


@router.post("/returns", status_code=status.HTTP_201_CREATED)
def new_return(
    body: ReturnInput, principal: Principal = Depends(require_roles("admin", "warehouse_operator", "customer"))
) -> dict[str, Any]:
    """Open a customer return request for an eligible delivered order."""
    return _domain(lambda: request_return(principal, body.model_dump()))


@router.post("/returns/{return_id}/receive")
def inspect_return(
    return_id: str, body: ReturnInspectionInput, principal: Principal = Depends(WAREHOUSE)
) -> dict[str, Any]:
    """Inspect returned items and place sellable units back into controlled stock."""
    return _domain(lambda: receive_return(return_id, principal, body.model_dump()))


@router.get("/shipments")
def shipments(principal: Principal = Depends(OPS_READ)) -> list[dict[str, Any]]:
    """List only shipments assigned to the carrier identity when one is used."""
    return list_shipments(principal)


@router.get("/notifications")
def notifications(principal: Principal = Depends(current_principal)) -> list[dict[str, Any]]:
    """List notifications addressed to the current actor and shared admin inbox."""
    return list_notifications(principal)


@router.get("/audit")
def audit(principal: Principal = Depends(AUDIT)) -> list[dict[str, Any]]:
    """Expose the immutable append-only audit view to administrators."""
    return list_audit_events()


@router.get("/reports/stock-aging")
def stock_aging(principal: Principal = Depends(WAREHOUSE)) -> list[dict[str, Any]]:
    """Report lot availability ordered by expiry for FEFO warehouse operations."""
    return list_resource("inventory", 500)


def _domain(operation):
    """Translate known business failures into stable HTTP error responses."""
    try:
        return operation()
    except DomainError as error:
        raise HTTPException(error.status_code, error.detail) from error
    except PermissionError as error:
        raise HTTPException(403, str(error)) from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
