from __future__ import annotations

from support import ScopedApiTestCase


class ContractAndInterfaceTests(ScopedApiTestCase):
    """Verify the panel bundle, documented routes, and validation contracts."""

    def test_panel_and_static_assets_are_served_without_external_dependencies(self) -> None:
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn("Northstar", page.text)
        self.assertIn("/static/app.js", page.text)
        self.assertIn("/static/styles.css", page.text)
        self.assertNotIn("fonts.googleapis.com", page.text)

        script = self.client.get("/static/app.js")
        stylesheet = self.client.get("/static/styles.css")
        self.assertEqual(script.status_code, 200)
        self.assertIn("Idempotency-Key", script.text)
        self.assertIn("out_for_delivery", script.text)
        self.assertEqual(stylesheet.status_code, 200)
        self.assertIn("prefers-reduced-motion", stylesheet.text)

    def test_openapi_contract_exposes_complete_order_workflow(self) -> None:
        schema = self.client.get("/api/openapi.json")
        self.assertEqual(schema.status_code, 200)
        paths = schema.json()["paths"]
        expected = {
            "/api/orders",
            "/api/orders/{order_id}/reserve",
            "/api/orders/{order_id}/pick",
            "/api/orders/{order_id}/pack",
            "/api/orders/{order_id}/dispatch",
            "/api/orders/{order_id}/tracking",
            "/api/orders/{order_id}/sensors",
            "/api/orders/{order_id}/delivery",
            "/api/orders/{order_id}/invoice",
            "/api/reconciliation/run",
            "/api/receipts",
            "/api/returns",
            "/api/purchase-orders",
            "/api/purchase-orders/{purchase_id}/approve",
        }
        self.assertTrue(expected.issubset(set(paths)))
        self.assertIn("post", paths["/api/orders/{order_id}/tracking"])
        self.assertIn("get", paths["/api/data/{resource}"])

    def test_missing_idempotency_key_and_invalid_order_lines_are_rejected(self) -> None:
        no_key = self.api_post(
            "/api/orders",
            {
                "external_reference": "NO-KEY",
                "lines": [{"sku": "VAC-001", "quantity": 1}],
            },
        )
        self.assertEqual(no_key.status_code, 400)
        zero = self.api_post(
            "/api/orders",
            {
                "external_reference": "ZERO-QUANTITY",
                "lines": [{"sku": "VAC-001", "quantity": 0}],
            },
            "admin",
            {"Idempotency-Key": "invalid-quantity"},
        )
        self.assertEqual(zero.status_code, 422)
        too_many = self.api_post(
            "/api/orders",
            {
                "external_reference": "TOO-MANY",
                "lines": [{"sku": "VAC-001", "quantity": 1001}],
            },
            "admin",
            {"Idempotency-Key": "too-many-quantity"},
        )
        self.assertEqual(too_many.status_code, 422)

    def test_missing_product_does_not_create_partial_order_or_audit_entry(self) -> None:
        before = len(self.api_get("/api/audit").json())
        response = self.api_post(
            "/api/orders",
            {
                "external_reference": "UNKNOWN-SKU",
                "lines": [{"sku": "MISSING-000", "quantity": 1}],
            },
            "admin",
            {"Idempotency-Key": "unknown-product"},
        )
        self.assertEqual(response.status_code, 422)
        self.assertIn("unknown or inactive", response.json()["detail"])
        self.assertEqual(self.api_get("/api/orders").json(), [])
        self.assertEqual(len(self.api_get("/api/audit").json()), before)

    def test_unknown_resources_and_invalid_tracking_codes_return_client_errors(self) -> None:
        unknown_resource = self.api_get("/api/data/not-a-module")
        self.assertEqual(unknown_resource.status_code, 404)
        order = self.new_order()
        self.advance_to_packed(order["id"])
        self.dispatch_order(order["id"])
        bad_event = self.api_post(
            f"/api/orders/{order['id']}/tracking",
            {
                "event_code": "teleport",
                "location": "Nowhere",
            },
            "carrier",
        )
        self.assertEqual(bad_event.status_code, 422)
        unchanged = self.api_get(f"/api/orders/{order['id']}").json()
        self.assertEqual(unchanged["status"], "dispatched")

    def test_notifications_and_activity_audit_are_role_specific(self) -> None:
        order = self.new_order(role="customer", key="notice-order", reference="NOTICE-ORDER")
        customer_notices = self.api_get("/api/notifications", "customer").json()
        self.assertTrue(any(row["entity_id"] == order["id"] for row in customer_notices))
        admin_notices = self.api_get("/api/notifications", "admin").json()
        self.assertFalse(any(row["recipient_id"] == "customer-demo" for row in admin_notices))
        admin_audit = self.api_get("/api/audit", "admin").json()
        self.assertTrue(any(row["entity_id"] == order["id"] for row in admin_audit))

    def test_request_correlation_id_is_returned_and_invalid_values_are_replaced(self) -> None:
        valid = self.client.get("/api/health", headers={"X-Request-ID": "local-check:004"})
        self.assertEqual(valid.headers["X-Request-ID"], "local-check:004")
        invalid = self.client.get("/api/health", headers={"X-Request-ID": "bad value"})
        self.assertNotIn("\n", invalid.headers["X-Request-ID"])
        self.assertEqual(len(invalid.headers["X-Request-ID"]), 32)
