from __future__ import annotations

from support import ScopedApiTestCase


class AuthorizationAndIdempotencyTests(ScopedApiTestCase):
    """Check role boundaries, tenant isolation, and replay conflict semantics."""

    def test_every_protected_api_requires_a_known_bearer_token(self) -> None:
        without_token = self.client.get("/api/orders")
        self.assertEqual(without_token.status_code, 401)
        with_unknown = self.client.get("/api/orders", headers={"Authorization": "Bearer not-a-demo-token"})
        self.assertEqual(with_unknown.status_code, 401)
        malformed = self.client.get("/api/orders", headers={"Authorization": "Basic abc"})
        self.assertEqual(malformed.status_code, 401)
        public_health = self.client.get("/api/health")
        self.assertEqual(public_health.status_code, 200)

    def test_warehouse_role_can_receive_but_cannot_issue_an_invoice(self) -> None:
        order = self.new_order()
        packed = self.advance_to_packed(order["id"])
        self.assertEqual(packed["status"], "packed")
        denied_invoice = self.api_post(f"/api/orders/{order['id']}/invoice", {}, "warehouse")
        self.assertEqual(denied_invoice.status_code, 403)
        denied_customer_admin = self.api_post(
            "/api/data/products",
            {
                "sku": "DENIED-01",
                "name": "Should not exist",
                "price_cents": 200,
            },
            "warehouse",
        )
        self.assertEqual(denied_customer_admin.status_code, 403)

    def test_customer_can_only_read_its_own_orders(self) -> None:
        other_customer = self.api_post(
            "/api/data/customers",
            {
                "name": "Cliente privativo",
                "email": "tenant@example.test",
                "address": "Rua Privada 1",
            },
            "admin",
        )
        self.assertEqual(other_customer.status_code, 201, other_customer.text)
        foreign = self.api_post(
            "/api/orders",
            {
                "customer_id": other_customer.json()["id"],
                "external_reference": "FOREIGN-ORDER",
                "lines": [{"sku": "VAC-001", "quantity": 1}],
            },
            "admin",
            {"Idempotency-Key": "admin-foreign-order"},
        )
        self.assertEqual(foreign.status_code, 201, foreign.text)
        denied = self.api_get(f"/api/orders/{foreign.json()['id']}", "customer")
        self.assertEqual(denied.status_code, 403)
        own = self.new_order(role="customer", key="own-customer-order", reference="OWN-CUSTOMER-ORDER")
        own_detail = self.api_get(f"/api/orders/{own['id']}", "customer")
        self.assertEqual(own_detail.status_code, 200)
        self.assertEqual(own_detail.json()["customer_id"], "customer-demo")

    def test_customer_identity_cannot_be_overridden_in_order_payload(self) -> None:
        new_customer = self.api_post(
            "/api/data/customers",
            {
                "name": "Conta de outra empresa",
                "email": "other@example.test",
                "address": "Alameda 900",
            },
        ).json()
        response = self.api_post(
            "/api/orders",
            {
                "customer_id": new_customer["id"],
                "external_reference": "FORGED-TENANT",
                "lines": [{"sku": "VAC-001", "quantity": 1}],
            },
            "customer",
            {"Idempotency-Key": "customer-forged-identity"},
        )
        self.assertEqual(response.status_code, 201, response.text)
        self.assertEqual(response.json()["customer_id"], "customer-demo")

    def test_idempotency_key_replays_identical_order_and_rejects_changed_body(self) -> None:
        key = "replay-me-once"
        first = self.api_post(
            "/api/orders",
            {
                "external_reference": "REPLAY-001",
                "lines": [{"sku": "VAC-001", "quantity": 2}],
            },
            "admin",
            {"Idempotency-Key": key},
        )
        self.assertEqual(first.status_code, 201)
        self.assertEqual(first.headers["Idempotency-Replayed"], "false")
        replay = self.api_post(
            "/api/orders",
            {
                "external_reference": "REPLAY-001",
                "lines": [{"sku": "VAC-001", "quantity": 2}],
            },
            "admin",
            {"Idempotency-Key": key},
        )
        self.assertEqual(replay.status_code, 200)
        self.assertEqual(replay.headers["Idempotency-Replayed"], "true")
        self.assertEqual(first.json()["id"], replay.json()["id"])
        changed = self.api_post(
            "/api/orders",
            {
                "external_reference": "REPLAY-001",
                "lines": [{"sku": "VAC-001", "quantity": 3}],
            },
            "admin",
            {"Idempotency-Key": key},
        )
        self.assertEqual(changed.status_code, 409)
        self.assertIn("different request", changed.json()["detail"])

    def test_idempotency_keys_are_scoped_to_each_principal(self) -> None:
        shared_key = "shared-key"
        admin_order = self.api_post(
            "/api/orders",
            {
                "external_reference": "SHARED-ADMIN",
                "lines": [{"sku": "VAC-001", "quantity": 1}],
            },
            "admin",
            {"Idempotency-Key": shared_key},
        )
        customer_order = self.api_post(
            "/api/orders",
            {
                "external_reference": "SHARED-CUSTOMER",
                "lines": [{"sku": "VAC-001", "quantity": 1}],
            },
            "customer",
            {"Idempotency-Key": shared_key},
        )
        self.assertEqual(admin_order.status_code, 201)
        self.assertEqual(customer_order.status_code, 201)
        self.assertNotEqual(admin_order.json()["id"], customer_order.json()["id"])

    def test_carrier_may_only_update_shipments_assigned_to_its_carrier(self) -> None:
        other_carrier = self.api_post(
            "/api/data/carriers",
            {
                "name": "Transportadora Alternativa",
                "reference": "CARRIER-ALT",
                "payload": {"simulated": True},
            },
        )
        self.assertEqual(other_carrier.status_code, 201, other_carrier.text)
        order = self.new_order(reference="OTHER-CARRIER-ORDER")
        self.advance_to_packed(order["id"])
        self.dispatch_order(order["id"], other_carrier.json()["id"])
        forbidden_event = self.api_post(
            f"/api/orders/{order['id']}/tracking",
            {
                "event_code": "in_transit",
                "location": "Unauthorized location",
            },
            "carrier",
        )
        self.assertEqual(forbidden_event.status_code, 403)
        self.assertEqual(self.api_get(f"/api/orders/{order['id']}").json()["status"], "dispatched")

    def test_customer_cannot_read_audit_or_operational_stock_records(self) -> None:
        audit = self.api_get("/api/audit", "customer")
        inventory = self.api_get("/api/data/inventory", "customer")
        shipments = self.api_get("/api/shipments", "customer")
        self.assertEqual(audit.status_code, 403)
        self.assertEqual(inventory.status_code, 403)
        self.assertEqual(shipments.status_code, 403)

    def test_session_lists_explicit_role_permissions_and_descriptions(self) -> None:
        admin = self.api_get("/api/session", "admin").json()
        operator = self.api_get("/api/session", "warehouse").json()
        carrier = self.api_get("/api/session", "carrier").json()
        customer = self.api_get("/api/session", "customer").json()
        self.assertIn("audit.read", admin["permissions"])
        self.assertIn("inventory.receive", operator["permissions"])
        self.assertIn("tracking.update_assigned", carrier["permissions"])
        self.assertIn("orders.read_own", customer["permissions"])
        self.assertNotIn("billing.manage", customer["permissions"])
        self.assertTrue(customer["description"])
