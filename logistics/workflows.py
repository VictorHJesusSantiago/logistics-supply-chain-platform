from __future__ import annotations

import hashlib
import sqlite3
import uuid
from datetime import date
from typing import Any

from .auth import Principal
from .database import decode, encode, read_connection, transaction, utc_now


class DomainError(Exception):
    """A safe business-rule failure with an HTTP status suitable for the API."""

    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def _audit(
    connection: sqlite3.Connection,
    principal: Principal,
    action: str,
    entity_type: str,
    entity_id: str,
    details: dict[str, Any] | None = None,
) -> None:
    connection.execute(
        """INSERT INTO audit_log
        (actor_id,actor_role,action,entity_type,entity_id,details_json,occurred_at)
        VALUES(?,?,?,?,?,?,?)""",
        (principal.id, principal.role, action, entity_type, entity_id, encode(details or {}), utc_now()),
    )


def _notify(
    connection: sqlite3.Connection, recipient: str, event_type: str, message: str, entity_type: str, entity_id: str
) -> None:
    connection.execute(
        """INSERT INTO notifications
        (id,recipient_id,event_type,message,entity_type,entity_id,created_at)
        VALUES(?,?,?,?,?,?,?)""",
        (f"notice-{uuid.uuid4().hex[:12]}", recipient, event_type, message, entity_type, entity_id, utc_now()),
    )


def _order_dict(connection: sqlite3.Connection, order_id: str) -> dict[str, Any] | None:
    row = connection.execute(
        """SELECT o.*,c.name AS customer_name FROM orders o
        JOIN customers c ON c.id=o.customer_id WHERE o.id=?""",
        (order_id,),
    ).fetchone()
    if row is None:
        return None
    result = dict(row)
    result["lines"] = [
        dict(line)
        for line in connection.execute(
            """SELECT l.id,l.product_id,l.sku,l.product_name,l.quantity,l.unit_price_cents,
        l.quantity*l.unit_price_cents AS line_total_cents FROM order_lines l WHERE l.order_id=?""",
            (order_id,),
        ).fetchall()
    ]
    result["allocations"] = [
        dict(item)
        for item in connection.execute(
            """SELECT a.id,a.inventory_id,a.quantity,a.picked_quantity,i.lot_number,i.serial_number,i.location
        FROM allocations a JOIN inventory i ON i.id=a.inventory_id WHERE a.order_id=?""",
            (order_id,),
        ).fetchall()
    ]
    shipment = connection.execute("SELECT * FROM shipments WHERE order_id=?", (order_id,)).fetchone()
    result["shipment"] = dict(shipment) if shipment else None
    result["tracking_events"] = []
    if shipment:
        result["tracking_events"] = [
            dict(item)
            for item in connection.execute(
                "SELECT * FROM tracking_events WHERE shipment_id=? ORDER BY occurred_at,id",
                (shipment["id"],),
            ).fetchall()
        ]
    invoice = connection.execute("SELECT * FROM invoices WHERE order_id=?", (order_id,)).fetchone()
    result["invoice"] = dict(invoice) if invoice else None
    proof = connection.execute(
        """SELECT p.* FROM proofs_of_delivery p
        JOIN shipments s ON s.id=p.shipment_id WHERE s.order_id=?""",
        (order_id,),
    ).fetchone()
    result["proof_of_delivery"] = dict(proof) if proof else None
    return result


def list_orders(principal: Principal, limit: int = 100) -> list[dict[str, Any]]:
    connection = read_connection()
    try:
        query = "SELECT id FROM orders"
        parameters: tuple[Any, ...] = ()
        if principal.role == "customer":
            query += " WHERE customer_id=?"
            parameters = (principal.customer_id,)
        query += " ORDER BY created_at DESC LIMIT ?"
        parameters += (limit,)
        return [order for row in connection.execute(query, parameters) if (order := _order_dict(connection, row["id"]))]
    finally:
        connection.close()


def get_order(order_id: str, principal: Principal) -> dict[str, Any]:
    connection = read_connection()
    try:
        order = _order_dict(connection, order_id)
        if order is None:
            raise DomainError(404, "Order not found")
        if principal.role == "customer" and principal.customer_id != order["customer_id"]:
            raise DomainError(403, "Customer access is limited to its own orders")
        return order
    finally:
        connection.close()


def create_order(principal: Principal, key: str, request: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    """Create an order atomically; repeated keys return the original result."""
    if not key or len(key) > 128 or not key.strip():
        raise DomainError(400, "A non-empty Idempotency-Key of at most 128 characters is required")
    lines = request.get("lines") or []
    if not lines or len(lines) > 50:
        raise DomainError(422, "An order must contain between one and fifty product lines")
    customer_id = principal.customer_id if principal.role == "customer" else request.get("customer_id", "customer-demo")
    generated_reference = hashlib.sha256(f"{principal.id}:{key}".encode()).hexdigest()[:10].upper()
    external_reference = str(request.get("external_reference") or f"WEB-{generated_reference}").strip()
    address = str(request.get("shipping_address") or "Av. Paulista 1000, São Paulo, SP").strip()
    if len(external_reference) > 80 or not external_reference or len(address) > 300 or not address:
        raise DomainError(422, "Order reference or shipping address is invalid")
    normalized: dict[str, int] = {}
    for line in lines:
        sku = str(line.get("sku", "")).strip().upper()
        quantity = line.get("quantity")
        if not sku or isinstance(quantity, bool) or not isinstance(quantity, int) or not 1 <= quantity <= 1000:
            raise DomainError(422, "Each order line needs a SKU and quantity between 1 and 1000")
        normalized[sku] = normalized.get(sku, 0) + quantity
        if normalized[sku] > 1000:
            raise DomainError(422, "Combined SKU quantity cannot exceed 1000")
    canonical = {
        "customer_id": customer_id,
        "external_reference": external_reference,
        "shipping_address": address,
        "lines": sorted(normalized.items()),
    }
    body_hash = hashlib.sha256(encode(canonical).encode("utf-8")).hexdigest()
    with transaction() as connection:
        existing = connection.execute(
            "SELECT body_hash,order_id FROM idempotency_records WHERE principal_id=? AND key_value=?",
            (principal.id, key),
        ).fetchone()
        if existing:
            if existing["body_hash"] != body_hash:
                raise DomainError(409, "Idempotency-Key was already used with a different request")
            return _order_dict(connection, existing["order_id"]), True
        customer = connection.execute(
            "SELECT id FROM customers WHERE id=? AND status='active'", (customer_id,)
        ).fetchone()
        if customer is None:
            raise DomainError(422, "Customer is unknown or inactive")
        products: list[tuple[sqlite3.Row, int]] = []
        for sku, quantity in sorted(normalized.items()):
            product = connection.execute("SELECT * FROM products WHERE sku=? AND status='active'", (sku,)).fetchone()
            if product is None:
                raise DomainError(422, f"SKU {sku} is unknown or inactive")
            products.append((product, quantity))
        order_id = f"order-{uuid.uuid4().hex[:12]}"
        now = utc_now()
        total = sum(product["price_cents"] * quantity for product, quantity in products)
        try:
            connection.execute(
                """INSERT INTO orders
                (id,customer_id,external_reference,status,total_cents,shipping_address,created_by,created_at,updated_at)
                VALUES(?,?,?,'created',?,?,?,?,?)""",
                (order_id, customer_id, external_reference, total, address, principal.id, now, now),
            )
        except sqlite3.IntegrityError as error:
            raise DomainError(409, "Order reference already exists for this customer") from error
        for product, quantity in products:
            connection.execute(
                """INSERT INTO order_lines
                (id,order_id,product_id,sku,product_name,quantity,unit_price_cents)
                VALUES(?,?,?,?,?,?,?)""",
                (
                    f"line-{uuid.uuid4().hex[:12]}",
                    order_id,
                    product["id"],
                    product["sku"],
                    product["name"],
                    quantity,
                    product["price_cents"],
                ),
            )
        connection.execute(
            "INSERT INTO idempotency_records VALUES(?,?,?,?,?)",
            (principal.id, key, body_hash, order_id, now),
        )
        _audit(
            connection,
            principal,
            "order.created",
            "order",
            order_id,
            {"line_count": len(products), "total_cents": total},
        )
        _notify(connection, customer_id, "order.created", f"Order {external_reference} was created", "order", order_id)
        return _order_dict(connection, order_id), False


def reserve_order(order_id: str, principal: Principal) -> dict[str, Any]:
    """Reserve stock by earliest expiry, keeping lot and serial traceability."""
    with transaction() as connection:
        order = connection.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
        if not order:
            raise DomainError(404, "Order not found")
        if order["status"] in {
            "reserved",
            "picked",
            "packed",
            "dispatched",
            "in_transit",
            "out_for_delivery",
            "delivered",
            "invoiced",
        }:
            return _order_dict(connection, order_id)
        if order["status"] != "created":
            raise DomainError(409, f"Cannot reserve an order in {order['status']} state")
        lines = connection.execute("SELECT * FROM order_lines WHERE order_id=?", (order_id,)).fetchall()
        planned: list[tuple[sqlite3.Row, sqlite3.Row, int]] = []
        for line in lines:
            remaining = line["quantity"]
            candidates = connection.execute(
                """SELECT i.*,p.cold_min,p.cold_max FROM inventory i JOIN products p ON p.id=i.product_id
                WHERE i.product_id=? AND i.quantity>i.reserved_quantity
                AND (i.expires_on IS NULL OR i.expires_on>=?)
                ORDER BY CASE WHEN i.expires_on IS NULL THEN 1 ELSE 0 END,i.expires_on,i.id""",
                (line["product_id"], date.today().isoformat()),
            ).fetchall()
            for stock in candidates:
                if stock["cold_min"] is not None and stock["temperature_c"] is not None:
                    if not stock["cold_min"] <= stock["temperature_c"] <= stock["cold_max"]:
                        continue
                available = stock["quantity"] - stock["reserved_quantity"]
                allocated = min(remaining, available)
                if allocated:
                    planned.append((line, stock, allocated))
                    remaining -= allocated
                if remaining == 0:
                    break
            if remaining:
                raise DomainError(409, f"Insufficient eligible stock for SKU {line['sku']}")
        for _, stock, quantity in planned:
            connection.execute(
                "INSERT INTO allocations(id,order_id,inventory_id,quantity) VALUES(?,?,?,?)",
                (f"allocation-{uuid.uuid4().hex[:12]}", order_id, stock["id"], quantity),
            )
            connection.execute(
                "UPDATE inventory SET reserved_quantity=reserved_quantity+? WHERE id=?", (quantity, stock["id"])
            )
        now = utc_now()
        connection.execute("UPDATE orders SET status='reserved',updated_at=? WHERE id=?", (now, order_id))
        _audit(connection, principal, "stock.reserved", "order", order_id, {"allocation_count": len(planned)})
        _notify(connection, order["customer_id"], "order.reserved", "Stock has been reserved", "order", order_id)
        return _order_dict(connection, order_id)


def pick_order(order_id: str, principal: Principal) -> dict[str, Any]:
    """Confirm warehouse picking against the exact reserved stock allocations."""
    with transaction() as connection:
        order = connection.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
        if not order:
            raise DomainError(404, "Order not found")
        if order["status"] in {
            "picked",
            "packed",
            "dispatched",
            "in_transit",
            "out_for_delivery",
            "delivered",
            "invoiced",
        }:
            return _order_dict(connection, order_id)
        if order["status"] != "reserved":
            raise DomainError(409, "Stock must be reserved before picking")
        allocations = connection.execute("SELECT * FROM allocations WHERE order_id=?", (order_id,)).fetchall()
        if not allocations:
            raise DomainError(409, "No inventory allocations were found")
        connection.execute("UPDATE allocations SET picked_quantity=quantity WHERE order_id=?", (order_id,))
        now = utc_now()
        connection.execute("UPDATE orders SET status='picked',updated_at=? WHERE id=?", (now, order_id))
        _audit(
            connection,
            principal,
            "warehouse.picked",
            "order",
            order_id,
            {"line_count": len(allocations), "locations": sorted({item["inventory_id"] for item in allocations})},
        )
        _notify(connection, order["customer_id"], "order.picked", "Warehouse picking is complete", "order", order_id)
        return _order_dict(connection, order_id)


def pack_order(order_id: str, principal: Principal) -> dict[str, Any]:
    """Seal a pick ticket using cold-chain packaging for temperature-controlled goods."""
    with transaction() as connection:
        order = connection.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
        if not order:
            raise DomainError(404, "Order not found")
        if order["status"] in {"packed", "dispatched", "in_transit", "out_for_delivery", "delivered", "invoiced"}:
            return _order_dict(connection, order_id)
        if order["status"] != "picked":
            raise DomainError(409, "An order must be picked before packing")
        cold = (
            connection.execute(
                """SELECT COUNT(*) FROM order_lines l JOIN products p ON p.id=l.product_id
            WHERE l.order_id=? AND p.cold_min IS NOT NULL""",
                (order_id,),
            ).fetchone()[0]
            > 0
        )
        now = utc_now()
        connection.execute("UPDATE orders SET status='packed',updated_at=? WHERE id=?", (now, order_id))
        _audit(
            connection,
            principal,
            "warehouse.packed",
            "order",
            order_id,
            {"packaging": "insulated-with-simulated-gel" if cold else "standard", "cold_chain": cold},
        )
        _notify(
            connection,
            order["customer_id"],
            "order.packed",
            "Shipment is packed and ready to dispatch",
            "order",
            order_id,
        )
        return _order_dict(connection, order_id)


def dispatch_order(order_id: str, principal: Principal, values: dict[str, Any]) -> dict[str, Any]:
    """Assign an active route, vehicle, and carrier, then create the shipment."""
    with transaction() as connection:
        order = connection.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
        if not order:
            raise DomainError(404, "Order not found")
        existing = connection.execute("SELECT id FROM shipments WHERE order_id=?", (order_id,)).fetchone()
        if existing:
            return _order_dict(connection, order_id)
        if order["status"] != "packed":
            raise DomainError(409, "An order must be packed before dispatch")
        carrier_id = str(values.get("carrier_id", "carrier-demo"))
        vehicle_id = str(values.get("fleet_vehicle_id", "vehicle-demo"))
        route_id = str(values.get("route_id", "route-demo"))
        for resource, record_id in (("carriers", carrier_id), ("fleet", vehicle_id), ("routes", route_id)):
            if not connection.execute(
                "SELECT 1 FROM master_records WHERE resource=? AND id=? AND status='active'", (resource, record_id)
            ).fetchone():
                raise DomainError(422, f"Selected {resource[:-1]} is not active")
        shipment_id = f"shipment-{uuid.uuid4().hex[:12]}"
        tracking = f"TRK-{uuid.uuid4().hex[:10].upper()}"
        now = utc_now()
        connection.execute(
            """INSERT INTO shipments
            (id,order_id,carrier_id,fleet_vehicle_id,route_id,tracking_number,status,dispatched_at,updated_at)
            VALUES(?,?,?,?,?,?,'dispatched',?,?)""",
            (shipment_id, order_id, carrier_id, vehicle_id, route_id, tracking, now, now),
        )
        connection.execute("UPDATE orders SET status='dispatched',updated_at=? WHERE id=?", (now, order_id))
        connection.execute(
            """INSERT INTO tracking_events
            (id,shipment_id,event_code,description,location,occurred_at,actor_id)
            VALUES(?,?,'dispatched','Shipment dispatched from distribution center','São Paulo, SP',?,?)""",
            (f"track-{uuid.uuid4().hex[:12]}", shipment_id, now, principal.id),
        )
        _audit(
            connection,
            principal,
            "shipment.dispatched",
            "shipment",
            shipment_id,
            {"order_id": order_id, "carrier_id": carrier_id, "route_id": route_id},
        )
        _notify(
            connection,
            order["customer_id"],
            "shipment.dispatched",
            f"Shipment {tracking} has left the warehouse",
            "shipment",
            shipment_id,
        )
        return _order_dict(connection, order_id)


def add_tracking_event(order_id: str, principal: Principal, values: dict[str, Any]) -> dict[str, Any]:
    """Append an ordered carrier event and advance the shipment state safely."""
    event_code = str(values.get("event_code", "")).lower()
    transitions = {"in_transit": "in_transit", "out_for_delivery": "out_for_delivery", "exception": "exception"}
    if event_code not in transitions:
        raise DomainError(422, "Tracking event must be in_transit, out_for_delivery, or exception")
    with transaction() as connection:
        order = connection.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
        shipment = connection.execute("SELECT * FROM shipments WHERE order_id=?", (order_id,)).fetchone()
        if order is None or shipment is None:
            raise DomainError(404, "Shipment not found")
        if principal.role == "carrier" and principal.carrier_id != shipment["carrier_id"]:
            raise DomainError(403, "Carrier is not assigned to this shipment")
        if order["status"] in {"delivered", "invoiced", "returned"}:
            raise DomainError(409, "Delivered shipment cannot accept more movement events")
        now = utc_now()
        location = str(values.get("location") or "Rota simulada, São Paulo, SP").strip()[:160]
        description = str(values.get("description") or event_code.replace("_", " ").title()).strip()[:240]
        connection.execute(
            """INSERT INTO tracking_events
            (id,shipment_id,event_code,description,location,occurred_at,actor_id)
            VALUES(?,?,?,?,?,?,?)""",
            (f"track-{uuid.uuid4().hex[:12]}", shipment["id"], event_code, description, location, now, principal.id),
        )
        next_state = transitions[event_code]
        connection.execute("UPDATE shipments SET status=?,updated_at=? WHERE id=?", (next_state, now, shipment["id"]))
        connection.execute("UPDATE orders SET status=?,updated_at=? WHERE id=?", (next_state, now, order_id))
        _audit(connection, principal, "tracking.event_recorded", "shipment", shipment["id"], {"event_code": event_code})
        _notify(connection, order["customer_id"], f"shipment.{event_code}", description, "shipment", shipment["id"])
        return _order_dict(connection, order_id)


def record_sensor_reading(order_id: str, principal: Principal, values: dict[str, Any]) -> dict[str, Any]:
    """Record a synthetic logger reading and create an alert when limits are breached."""
    temperature = values.get("temperature_c")
    if isinstance(temperature, bool) or not isinstance(temperature, (float, int)) or not -100 <= temperature <= 100:
        raise DomainError(422, "Temperature must be a finite value between -100 and 100 C")
    with transaction() as connection:
        shipment = connection.execute("SELECT * FROM shipments WHERE order_id=?", (order_id,)).fetchone()
        if not shipment:
            raise DomainError(404, "Shipment not found")
        if principal.role == "carrier" and principal.carrier_id != shipment["carrier_id"]:
            raise DomainError(403, "Carrier is not assigned to this shipment")
        products = connection.execute(
            """SELECT DISTINCT p.* FROM order_lines l JOIN products p ON p.id=l.product_id
            WHERE l.order_id=? AND p.cold_min IS NOT NULL""",
            (order_id,),
        ).fetchall()
        if not products:
            raise DomainError(409, "This shipment contains no cold-chain product")
        selected = next((product for product in products if values.get("product_id") == product["id"]), products[0])
        within = selected["cold_min"] <= float(temperature) <= selected["cold_max"]
        reading_id = f"sensor-{uuid.uuid4().hex[:12]}"
        now = utc_now()
        device = str(values.get("device_id") or "LOGGER-DEMO-01").strip()[:80]
        connection.execute(
            """INSERT INTO sensor_readings
            (id,shipment_id,product_id,temperature_c,within_range,recorded_at,device_id)
            VALUES(?,?,?,?,?,?,?)""",
            (reading_id, shipment["id"], selected["id"], float(temperature), int(within), now, device),
        )
        if not within:
            _notify(
                connection,
                "user-admin",
                "cold_chain.alert",
                f"Temperature {temperature} C breached SKU {selected['sku']} range {selected['cold_min']}–{selected['cold_max']} C",
                "shipment",
                shipment["id"],
            )
            _audit(
                connection,
                principal,
                "cold_chain.temperature_breach",
                "shipment",
                shipment["id"],
                {"product_id": selected["id"], "temperature_c": float(temperature)},
            )
        else:
            _audit(
                connection,
                principal,
                "cold_chain.reading_recorded",
                "shipment",
                shipment["id"],
                {"product_id": selected["id"], "within_range": True},
            )
        return {
            "id": reading_id,
            "shipment_id": shipment["id"],
            "product_id": selected["id"],
            "temperature_c": float(temperature),
            "minimum_c": selected["cold_min"],
            "maximum_c": selected["cold_max"],
            "within_range": within,
            "recorded_at": now,
        }


def record_delivery(order_id: str, principal: Principal, values: dict[str, Any]) -> dict[str, Any]:
    """Persist proof of delivery and consume reserved inventory exactly once."""
    recipient = str(values.get("recipient_name", "")).strip()
    condition = str(values.get("condition", "good")).strip().lower()
    if not recipient or len(recipient) > 120 or condition not in {"good", "damaged", "temperature_exception"}:
        raise DomainError(422, "Recipient and a valid delivery condition are required")
    with transaction() as connection:
        order = connection.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
        shipment = connection.execute("SELECT * FROM shipments WHERE order_id=?", (order_id,)).fetchone()
        if order is None or shipment is None:
            raise DomainError(404, "Shipment not found")
        if principal.role == "carrier" and principal.carrier_id != shipment["carrier_id"]:
            raise DomainError(403, "Carrier is not assigned to this shipment")
        existing = connection.execute(
            "SELECT * FROM proofs_of_delivery WHERE shipment_id=?", (shipment["id"],)
        ).fetchone()
        if existing:
            return {
                "id": existing["id"],
                "shipment_id": existing["shipment_id"],
                "recipient_name": existing["recipient_name"],
                "delivered_at": existing["delivered_at"],
                "condition": existing["condition"],
                "notes": existing["notes"],
            }
        if order["status"] not in {"dispatched", "in_transit", "out_for_delivery"}:
            raise DomainError(409, "Shipment is not ready for delivery")
        now = utc_now()
        proof_id = f"pod-{uuid.uuid4().hex[:12]}"
        notes = str(values.get("notes", "")).strip()[:500]
        connection.execute(
            """INSERT INTO proofs_of_delivery
            (id,shipment_id,recipient_name,delivered_at,condition,notes) VALUES(?,?,?,?,?,?)""",
            (proof_id, shipment["id"], recipient, now, condition, notes),
        )
        allocations = connection.execute("SELECT * FROM allocations WHERE order_id=?", (order_id,)).fetchall()
        for allocation in allocations:
            connection.execute(
                "UPDATE inventory SET quantity=quantity-?,reserved_quantity=reserved_quantity-? WHERE id=?",
                (allocation["quantity"], allocation["quantity"], allocation["inventory_id"]),
            )
        connection.execute("UPDATE shipments SET status='delivered',updated_at=? WHERE id=?", (now, shipment["id"]))
        connection.execute("UPDATE orders SET status='delivered',updated_at=? WHERE id=?", (now, order_id))
        connection.execute(
            """INSERT INTO tracking_events
            (id,shipment_id,event_code,description,location,occurred_at,actor_id)
            VALUES(?,?,'delivered','Proof of delivery recorded','Customer destination',?,?)""",
            (f"track-{uuid.uuid4().hex[:12]}", shipment["id"], now, principal.id),
        )
        _audit(
            connection,
            principal,
            "delivery.proof_recorded",
            "shipment",
            shipment["id"],
            {"condition": condition, "allocation_count": len(allocations)},
        )
        _notify(
            connection,
            order["customer_id"],
            "shipment.delivered",
            "Shipment delivered; proof of delivery is available",
            "shipment",
            shipment["id"],
        )
        return {
            "id": proof_id,
            "shipment_id": shipment["id"],
            "recipient_name": recipient,
            "delivered_at": now,
            "condition": condition,
            "notes": notes,
        }


def issue_invoice(order_id: str, principal: Principal) -> dict[str, Any]:
    """Issue a single synthetic customer invoice after proof of delivery exists."""
    with transaction() as connection:
        order = connection.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
        if not order:
            raise DomainError(404, "Order not found")
        existing = connection.execute("SELECT * FROM invoices WHERE order_id=?", (order_id,)).fetchone()
        if existing:
            return dict(existing)
        proof = connection.execute(
            "SELECT p.id FROM proofs_of_delivery p JOIN shipments s ON s.id=p.shipment_id WHERE s.order_id=?",
            (order_id,),
        ).fetchone()
        if not proof:
            raise DomainError(409, "An invoice can only be issued after proof of delivery")
        invoice_id = f"invoice-{uuid.uuid4().hex[:12]}"
        number = f"INV-{date.today():%Y%m}-{uuid.uuid4().hex[:6].upper()}"
        now = utc_now()
        amount = order["total_cents"]
        connection.execute(
            "INSERT INTO invoices(id,order_id,invoice_number,amount_cents,status,issued_at) VALUES(?,?,?,?,?,?)",
            (invoice_id, order_id, number, amount, "issued", now),
        )
        connection.execute("UPDATE orders SET status='invoiced',updated_at=? WHERE id=?", (now, order_id))
        _audit(
            connection,
            principal,
            "billing.invoice_issued",
            "invoice",
            invoice_id,
            {"order_id": order_id, "amount_cents": amount},
        )
        _notify(
            connection,
            order["customer_id"],
            "billing.invoice_issued",
            f"Invoice {number} is ready",
            "invoice",
            invoice_id,
        )
        return dict(connection.execute("SELECT * FROM invoices WHERE id=?", (invoice_id,)).fetchone())


def record_payment(invoice_id: str, principal: Principal, values: dict[str, Any]) -> dict[str, Any]:
    """Import one synthetic bank remittance using a unique external statement key."""
    amount = values.get("amount_cents")
    reference = str(values.get("external_reference", "")).strip()
    if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0 or not reference or len(reference) > 120:
        raise DomainError(422, "Payment needs a non-negative amount and a statement reference")
    payment_id = f"payment-{uuid.uuid4().hex[:12]}"
    with transaction() as connection:
        invoice = connection.execute("SELECT * FROM invoices WHERE id=?", (invoice_id,)).fetchone()
        if not invoice:
            raise DomainError(404, "Invoice not found")
        try:
            connection.execute(
                """INSERT INTO payment_transactions
                (id,invoice_id,external_reference,amount_cents,status,received_at)
                VALUES(?,?,?,?,?,?)""",
                (payment_id, invoice_id, reference, amount, "unreconciled", utc_now()),
            )
        except sqlite3.IntegrityError as error:
            raise DomainError(409, "Statement reference was already imported") from error
        _audit(
            connection,
            principal,
            "billing.payment_imported",
            "invoice",
            invoice_id,
            {"external_reference": reference, "amount_cents": amount},
        )
        return dict(connection.execute("SELECT * FROM payment_transactions WHERE id=?", (payment_id,)).fetchone())


def reconcile_payments(principal: Principal) -> dict[str, Any]:
    """Match imported transactions to invoices by exact amount and set settlement state."""
    with transaction() as connection:
        payments = connection.execute(
            """SELECT t.*,i.amount_cents AS invoice_amount FROM payment_transactions t
            JOIN invoices i ON i.id=t.invoice_id WHERE t.status='unreconciled' ORDER BY t.received_at"""
        ).fetchall()
        matched = 0
        for payment in payments:
            if payment["amount_cents"] == payment["invoice_amount"]:
                connection.execute("UPDATE payment_transactions SET status='matched' WHERE id=?", (payment["id"],))
                connection.execute("UPDATE invoices SET status='paid' WHERE id=?", (payment["invoice_id"],))
                matched += 1
            else:
                connection.execute(
                    "UPDATE payment_transactions SET status='amount_mismatch' WHERE id=?", (payment["id"],)
                )
        run_id = f"reconciliation-{uuid.uuid4().hex[:12]}"
        now = utc_now()
        count = len(payments)
        unmatched = count - matched
        connection.execute(
            """INSERT INTO reconciliation_runs
            (id,transaction_count,matched_count,unmatched_count,created_at,created_by)
            VALUES(?,?,?,?,?,?)""",
            (run_id, count, matched, unmatched, now, principal.id),
        )
        _audit(
            connection,
            principal,
            "billing.reconciliation_completed",
            "reconciliation",
            run_id,
            {"transaction_count": count, "matched_count": matched, "unmatched_count": unmatched},
        )
        return {
            "id": run_id,
            "transaction_count": count,
            "matched_count": matched,
            "unmatched_count": unmatched,
            "created_at": now,
        }


def receive_stock(principal: Principal, values: dict[str, Any]) -> dict[str, Any]:
    """Post a purchase receipt into lot/serial inventory and a warehouse location."""
    product_id = str(values.get("product_id", ""))
    warehouse_id = str(values.get("warehouse_id", "warehouse-sp"))
    lot_number = str(values.get("lot_number", "")).strip()
    serial = str(values.get("serial_number") or "").strip() or None
    location = str(values.get("location", "")).strip()
    quantity = values.get("quantity")
    if isinstance(quantity, bool) or not isinstance(quantity, int) or not 1 <= quantity <= 10000:
        raise DomainError(422, "Receipt quantity must be between 1 and 10000")
    if not lot_number or len(lot_number) > 80 or not location or len(location) > 80:
        raise DomainError(422, "Lot number and putaway location are required")
    receipt_id = f"receipt-{uuid.uuid4().hex[:12]}"
    now = utc_now()
    with transaction() as connection:
        product = connection.execute("SELECT * FROM products WHERE id=? AND status='active'", (product_id,)).fetchone()
        warehouse = connection.execute("SELECT * FROM warehouses WHERE id=?", (warehouse_id,)).fetchone()
        if not product or not warehouse:
            raise DomainError(422, "Product or warehouse does not exist")
        if product["serialized"] and (quantity != 1 or not serial):
            raise DomainError(422, "Serialized products require one unique serial number per receipt")
        if not product["serialized"] and serial:
            raise DomainError(422, "Serial number is only accepted for a serialized product")
        inventory_id = f"stock-{uuid.uuid4().hex[:12]}"
        try:
            connection.execute(
                """INSERT INTO inventory
                (id,product_id,warehouse_id,lot_number,serial_number,quantity,reserved_quantity,location,expires_on,temperature_c)
                VALUES(?,?,?,?,?,?,0,?,?,?)""",
                (
                    inventory_id,
                    product_id,
                    warehouse_id,
                    lot_number,
                    serial,
                    quantity,
                    location,
                    values.get("expires_on"),
                    values.get("temperature_c"),
                ),
            )
        except sqlite3.IntegrityError as error:
            raise DomainError(409, "Lot and serial combination already exists in this warehouse") from error
        payload = {
            "product_id": product_id,
            "warehouse_id": warehouse_id,
            "inventory_id": inventory_id,
            "quantity": quantity,
            "lot_number": lot_number,
            "serial_number": serial,
            "location": location,
        }
        connection.execute(
            """INSERT INTO master_records
            (id,resource,name,reference,status,payload_json,created_at,updated_at)
            VALUES(?,?,?,?,?,?,?,?)""",
            (
                receipt_id,
                "receipts",
                f"Receipt for {product['sku']}",
                lot_number,
                "received",
                encode(payload),
                now,
                now,
            ),
        )
        _audit(connection, principal, "warehouse.receipt_posted", "receipt", receipt_id, payload)
        _notify(
            connection,
            "user-admin",
            "warehouse.receipt_posted",
            f"{quantity} units of {product['sku']} received",
            "receipt",
            receipt_id,
        )
        return {"id": receipt_id, **payload, "created_at": now}


def create_purchase_order(principal: Principal, values: dict[str, Any]) -> dict[str, Any]:
    """Create a draft purchase order with supplier and catalog-validated lines."""
    if principal.role != "admin":
        raise DomainError(403, "Only administrators can create a purchase order")
    reference = str(values.get("reference", "")).strip().upper()
    supplier_id = str(values.get("supplier_id", "")).strip()
    lines = values.get("lines") or []
    if not reference or len(reference) > 80 or not lines or len(lines) > 50:
        raise DomainError(422, "Purchase order needs a reference and one to fifty product lines")
    normalized: dict[str, tuple[int, int]] = {}
    for line in lines:
        sku = str(line.get("sku", "")).strip().upper()
        quantity = line.get("quantity")
        unit_cost = line.get("unit_cost_cents")
        if not sku or isinstance(quantity, bool) or not isinstance(quantity, int) or not 1 <= quantity <= 10000:
            raise DomainError(422, "Purchase quantity must be between 1 and 10000")
        if isinstance(unit_cost, bool) or not isinstance(unit_cost, int) or unit_cost < 0:
            raise DomainError(422, "Unit cost must be a non-negative integer in cents")
        old_quantity, old_cost = normalized.get(sku, (0, unit_cost))
        if old_cost != unit_cost:
            raise DomainError(422, f"All lines for SKU {sku} must use the same unit cost")
        normalized[sku] = (old_quantity + quantity, unit_cost)
    with transaction() as connection:
        supplier = connection.execute(
            "SELECT id FROM master_records WHERE resource='suppliers' AND id=? AND status='active'",
            (supplier_id,),
        ).fetchone()
        if supplier is None:
            raise DomainError(422, "Supplier is unknown or inactive")
        purchase_lines = []
        for sku, (quantity, unit_cost) in sorted(normalized.items()):
            product = connection.execute("SELECT id FROM products WHERE sku=? AND status='active'", (sku,)).fetchone()
            if product is None:
                raise DomainError(422, f"SKU {sku} is unknown or inactive")
            purchase_lines.append(
                {
                    "product_id": product["id"],
                    "sku": sku,
                    "ordered_quantity": quantity,
                    "received_quantity": 0,
                    "unit_cost_cents": unit_cost,
                }
            )
        purchase_id = f"purchase-{uuid.uuid4().hex[:12]}"
        now = utc_now()
        payload = {"supplier_id": supplier_id, "status": "draft", "currency": "BRL", "lines": purchase_lines}
        try:
            connection.execute(
                """INSERT INTO master_records
                (id,resource,name,reference,status,payload_json,created_at,updated_at)
                VALUES(?,'purchase_orders',?,?, 'draft',?,?,?)""",
                (purchase_id, f"Purchase {reference}", reference, encode(payload), now, now),
            )
        except sqlite3.IntegrityError as error:
            raise DomainError(409, "Purchase order reference already exists") from error
        _audit(
            connection,
            principal,
            "purchasing.order_created",
            "purchase_order",
            purchase_id,
            {"reference": reference, "line_count": len(purchase_lines)},
        )
        return {
            "id": purchase_id,
            "name": f"Purchase {reference}",
            "reference": reference,
            "status": "draft",
            "payload": payload,
            "created_at": now,
        }


def approve_purchase_order(purchase_id: str, principal: Principal) -> dict[str, Any]:
    """Approve a valid draft PO; replaying approval is safe and returns current state."""
    with transaction() as connection:
        row = connection.execute(
            "SELECT * FROM master_records WHERE id=? AND resource='purchase_orders'",
            (purchase_id,),
        ).fetchone()
        if not row:
            raise DomainError(404, "Purchase order not found")
        payload = decode(row["payload_json"], {})
        if row["status"] in {"approved", "partially_received", "received"}:
            return {"id": row["id"], "reference": row["reference"], "status": row["status"], "payload": payload}
        if row["status"] != "draft":
            raise DomainError(409, f"Cannot approve a purchase order in {row['status']} state")
        now = utc_now()
        payload["status"] = "approved"
        connection.execute(
            "UPDATE master_records SET status='approved',payload_json=?,updated_at=? WHERE id=?",
            (encode(payload), now, purchase_id),
        )
        _audit(
            connection,
            principal,
            "purchasing.order_approved",
            "purchase_order",
            purchase_id,
            {"reference": row["reference"]},
        )
        _notify(
            connection,
            "user-admin",
            "purchasing.order_approved",
            f"Purchase order {row['reference']} approved for receiving",
            "purchase_order",
            purchase_id,
        )
        return {"id": row["id"], "reference": row["reference"], "status": "approved", "payload": payload}


def receive_purchase_order(principal: Principal, purchase_id: str, values: dict[str, Any]) -> dict[str, Any]:
    """Receive an approved PO line and atomically post it into lot/serial stock."""
    sku = str(values.get("sku", "")).strip().upper()
    lot = str(values.get("lot_number", "")).strip()
    location = str(values.get("location", "")).strip()
    serial = str(values.get("serial_number") or "").strip() or None
    quantity = values.get("quantity")
    if (
        not sku
        or not lot
        or not location
        or isinstance(quantity, bool)
        or not isinstance(quantity, int)
        or not 1 <= quantity <= 10000
    ):
        raise DomainError(422, "SKU, lot, location, and a positive receipt quantity are required")
    warehouse_id = str(values.get("warehouse_id", "warehouse-sp"))
    now = utc_now()
    with transaction() as connection:
        purchase = connection.execute(
            "SELECT * FROM master_records WHERE id=? AND resource='purchase_orders'",
            (purchase_id,),
        ).fetchone()
        if purchase is None:
            raise DomainError(404, "Purchase order not found")
        payload = decode(purchase["payload_json"], {})
        if purchase["status"] not in {"approved", "partially_received"}:
            raise DomainError(409, "Purchase order must be approved and not fully received")
        line = next((item for item in payload.get("lines", []) if item["sku"] == sku), None)
        if line is None:
            raise DomainError(422, f"SKU {sku} is not part of this purchase order")
        outstanding = line["ordered_quantity"] - line["received_quantity"]
        if quantity > outstanding:
            raise DomainError(409, f"Receipt exceeds outstanding quantity of {outstanding} for SKU {sku}")
        product = connection.execute("SELECT * FROM products WHERE id=?", (line["product_id"],)).fetchone()
        warehouse = connection.execute("SELECT id FROM warehouses WHERE id=?", (warehouse_id,)).fetchone()
        if not product or not warehouse:
            raise DomainError(422, "Product or warehouse is unknown")
        if product["serialized"] and (quantity != 1 or not serial):
            raise DomainError(422, "Serialized products require one unique serial number per PO receipt")
        if not product["serialized"] and serial:
            raise DomainError(422, "Serial number is only accepted for serialized products")
        inventory_id = f"stock-{uuid.uuid4().hex[:12]}"
        try:
            connection.execute(
                """INSERT INTO inventory
                (id,product_id,warehouse_id,lot_number,serial_number,quantity,reserved_quantity,location,expires_on,temperature_c)
                VALUES(?,?,?,?,?,?,0,?,?,?)""",
                (
                    inventory_id,
                    product["id"],
                    warehouse_id,
                    lot,
                    serial,
                    quantity,
                    location,
                    values.get("expires_on"),
                    values.get("temperature_c"),
                ),
            )
        except sqlite3.IntegrityError as error:
            raise DomainError(409, "Lot or serial already exists in this warehouse") from error
        receipt_id = f"receipt-{uuid.uuid4().hex[:12]}"
        receipt = {
            "purchase_order_id": purchase_id,
            "sku": sku,
            "product_id": product["id"],
            "warehouse_id": warehouse_id,
            "inventory_id": inventory_id,
            "quantity": quantity,
            "lot_number": lot,
            "serial_number": serial,
            "location": location,
        }
        connection.execute(
            """INSERT INTO master_records
            (id,resource,name,reference,status,payload_json,created_at,updated_at)
            VALUES(?, 'receipts', ?, ?, 'received', ?, ?, ?)""",
            (receipt_id, f"PO receipt {sku}", receipt_id.upper(), encode(receipt), now, now),
        )
        line["received_quantity"] += quantity
        fully_received = all(item["received_quantity"] == item["ordered_quantity"] for item in payload["lines"])
        status_value = "received" if fully_received else "partially_received"
        payload["status"] = status_value
        connection.execute(
            "UPDATE master_records SET status=?,payload_json=?,updated_at=? WHERE id=?",
            (status_value, encode(payload), now, purchase_id),
        )
        _audit(
            connection,
            principal,
            "purchasing.receipt_posted",
            "purchase_order",
            purchase_id,
            {"receipt_id": receipt_id, "sku": sku, "quantity": quantity},
        )
        _notify(
            connection,
            "user-admin",
            "purchasing.receipt_posted",
            f"{quantity} units of {sku} received against {purchase['reference']}",
            "receipt",
            receipt_id,
        )
        return {"id": receipt_id, **receipt, "purchase_order_status": status_value, "created_at": now}


def request_return(principal: Principal, values: dict[str, Any]) -> dict[str, Any]:
    """Open an RMA for a delivered order with quantities bounded by shipped goods."""
    order_id = str(values.get("order_id", ""))
    reason = str(values.get("reason", "")).strip()
    requested = values.get("lines") or []
    if not reason or len(reason) > 300 or not requested or len(requested) > 50:
        raise DomainError(422, "Return needs a reason and at least one line")
    with transaction() as connection:
        order = connection.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
        if not order:
            raise DomainError(404, "Order not found")
        if principal.role == "customer" and principal.customer_id != order["customer_id"]:
            raise DomainError(403, "Customer access is limited to its own orders")
        if order["status"] not in {"delivered", "invoiced"}:
            raise DomainError(409, "Returns can only be opened for delivered orders")
        normalized: list[dict[str, Any]] = []
        for item in requested:
            sku = str(item.get("sku", "")).strip().upper()
            quantity = item.get("quantity")
            shipped = connection.execute(
                "SELECT quantity,product_id FROM order_lines WHERE order_id=? AND sku=?",
                (order_id, sku),
            ).fetchone()
            if (
                not shipped
                or isinstance(quantity, bool)
                or not isinstance(quantity, int)
                or not 1 <= quantity <= shipped["quantity"]
            ):
                raise DomainError(422, f"Return quantity is invalid for SKU {sku}")
            already = connection.execute(
                """SELECT COALESCE(SUM(CAST(json_extract(value,'$.quantity') AS INTEGER)),0)
                FROM master_records m,json_each(m.payload_json,'$.lines')
                WHERE m.resource='returns' AND json_extract(m.payload_json,'$.order_id')=?
                AND json_extract(m.payload_json,'$.status') IN ('requested','received')
                AND json_extract(value,'$.sku')=?""",
                (order_id, sku),
            ).fetchone()[0]
            if already + quantity > shipped["quantity"]:
                raise DomainError(409, f"Return quantity exceeds the remaining amount for SKU {sku}")
            normalized.append({"sku": sku, "quantity": quantity, "product_id": shipped["product_id"]})
        return_id = f"return-{uuid.uuid4().hex[:12]}"
        now = utc_now()
        payload = {"order_id": order_id, "reason": reason, "status": "requested", "lines": normalized}
        connection.execute(
            """INSERT INTO master_records
            (id,resource,name,reference,status,payload_json,created_at,updated_at)
            VALUES(?,?,?,?,?,?,?,?)""",
            (
                return_id,
                "returns",
                f"Return for {order['external_reference']}",
                return_id.upper(),
                "requested",
                encode(payload),
                now,
                now,
            ),
        )
        _audit(
            connection,
            principal,
            "returns.requested",
            "return",
            return_id,
            {"order_id": order_id, "line_count": len(normalized)},
        )
        _notify(
            connection,
            order["customer_id"],
            "returns.requested",
            "Return request received for inspection",
            "return",
            return_id,
        )
        return {"id": return_id, **payload, "created_at": now}


def receive_return(return_id: str, principal: Principal, values: dict[str, Any]) -> dict[str, Any]:
    """Inspect a return and restock only units accepted as sellable inventory."""
    condition = str(values.get("condition", "")).strip().lower()
    if condition not in {"sellable", "quarantine", "damaged"}:
        raise DomainError(422, "Condition must be sellable, quarantine, or damaged")
    now = utc_now()
    with transaction() as connection:
        record = connection.execute(
            "SELECT * FROM master_records WHERE id=? AND resource='returns'",
            (return_id,),
        ).fetchone()
        if not record:
            raise DomainError(404, "Return request not found")
        payload = decode(record["payload_json"], {})
        if payload.get("status") == "received":
            return {"id": return_id, **payload, "updated_at": record["updated_at"]}
        if payload.get("status") != "requested":
            raise DomainError(409, "Return has already been inspected")
        if condition == "sellable":
            for item in payload["lines"]:
                product = connection.execute("SELECT * FROM products WHERE id=?", (item["product_id"],)).fetchone()
                for index in range(item["quantity"]):
                    inventory_id = f"stock-{uuid.uuid4().hex[:12]}"
                    serial = None
                    if product["serialized"]:
                        original = connection.execute(
                            """SELECT i.serial_number FROM order_lines l
                            JOIN allocations a ON a.order_id=l.order_id
                            JOIN inventory i ON i.id=a.inventory_id
                            WHERE l.order_id=? AND l.product_id=? ORDER BY i.id LIMIT 1 OFFSET ?""",
                            (payload["order_id"], product["id"], index),
                        ).fetchone()
                        serial = original["serial_number"] if original else None
                    connection.execute(
                        """INSERT INTO inventory
                        (id,product_id,warehouse_id,lot_number,serial_number,quantity,reserved_quantity,location,expires_on,temperature_c)
                        VALUES(?,?, 'warehouse-sp', ?,?,1,0,'RETURNS-QA',NULL,NULL)""",
                        (inventory_id, product["id"], f"RET-{return_id[-6:].upper()}", serial),
                    )
        payload["status"] = "received"
        payload["inspection_condition"] = condition
        connection.execute(
            "UPDATE master_records SET status='received',payload_json=?,updated_at=? WHERE id=?",
            (encode(payload), now, return_id),
        )
        _audit(connection, principal, "returns.inspected", "return", return_id, {"condition": condition})
        _notify(
            connection,
            "user-admin",
            "returns.inspected",
            f"Return {return_id} inspected as {condition}",
            "return",
            return_id,
        )
        return {"id": return_id, **payload, "updated_at": now}


def list_shipments(principal: Principal, limit: int = 100) -> list[dict[str, Any]]:
    """Return shipments restricted to the carrier assigned to the caller."""
    connection = read_connection()
    try:
        query = "SELECT * FROM shipments"
        parameters: tuple[Any, ...] = ()
        if principal.role == "carrier":
            query += " WHERE carrier_id=?"
            parameters = (principal.carrier_id,)
        query += " ORDER BY dispatched_at DESC LIMIT ?"
        parameters += (limit,)
        return [dict(row) for row in connection.execute(query, parameters)]
    finally:
        connection.close()


def list_notifications(principal: Principal, limit: int = 100) -> list[dict[str, Any]]:
    """Return notices addressed to this actor, with customers restricted by identity."""
    connection = read_connection()
    try:
        recipient = principal.customer_id or principal.id
        rows = connection.execute(
            "SELECT * FROM notifications WHERE recipient_id=? ORDER BY created_at DESC LIMIT ?",
            (recipient, limit),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def list_audit_events(limit: int = 100) -> list[dict[str, Any]]:
    """Read a bounded, newest-first audit trail for administrative review."""
    connection = read_connection()
    try:
        rows = connection.execute(
            "SELECT * FROM audit_log ORDER BY occurred_at DESC,id DESC LIMIT ?", (limit,)
        ).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["details"] = decode(item.pop("details_json"), {})
            result.append(item)
        return result
    finally:
        connection.close()


def dashboard_summary() -> dict[str, Any]:
    """Aggregate live operations, service health signals, and cold-chain alerts."""
    connection = read_connection()
    try:
        orders = connection.execute("SELECT status,COUNT(*) AS count FROM orders GROUP BY status").fetchall()
        stock = connection.execute(
            """SELECT COALESCE(SUM(quantity),0) AS units,COALESCE(SUM(reserved_quantity),0) AS reserved
            FROM inventory"""
        ).fetchone()
        low_stock = connection.execute(
            """SELECT p.sku,p.name,COALESCE(SUM(i.quantity-i.reserved_quantity),0) AS available
            FROM products p LEFT JOIN inventory i ON i.product_id=p.id
            GROUP BY p.id HAVING available<10 ORDER BY available,p.sku"""
        ).fetchall()
        cold_alerts = connection.execute("SELECT COUNT(*) FROM sensor_readings WHERE within_range=0").fetchone()[0]
        invoices = connection.execute(
            "SELECT status,COUNT(*) AS count,COALESCE(SUM(amount_cents),0) AS amount_cents FROM invoices GROUP BY status"
        ).fetchall()
        shipment_count = connection.execute("SELECT COUNT(*) FROM shipments").fetchone()[0]
        return {
            "orders_by_status": {row["status"]: row["count"] for row in orders},
            "inventory_units": stock["units"],
            "reserved_units": stock["reserved"],
            "low_stock": [dict(row) for row in low_stock],
            "cold_chain_alerts": cold_alerts,
            "shipments": shipment_count,
            "invoices_by_status": [dict(row) for row in invoices],
        }
    finally:
        connection.close()
