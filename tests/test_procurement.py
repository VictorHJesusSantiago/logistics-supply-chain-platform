from __future__ import annotations

from support import ScopedApiTestCase


class ProcurementLifecycleTests(ScopedApiTestCase):
    """Verify draft approval, partial receipts, catalog links, and stock posting."""

    def create_purchase(self, reference: str = "PO-RECEIVE-001", quantity: int = 5) -> dict:
        """Create a purchase request against the seeded synthetic supplier."""
        response = self.api_post(
            "/api/purchase-orders",
            {
                "supplier_id": "supplier-demo",
                "reference": reference,
                "lines": [{"sku": "BOX-010", "quantity": quantity, "unit_cost_cents": 1200}],
            },
            "admin",
        )
        self.assertEqual(response.status_code, 201, response.text)
        return response.json()

    def receive(self, purchase_id: str, quantity: int, lot: str = "LOT-PO-BOX"):
        """Receive one purchase-order line using the warehouse role."""
        return self.api_post(
            f"/api/purchase-orders/{purchase_id}/receive",
            {
                "sku": "BOX-010",
                "quantity": quantity,
                "lot_number": lot,
                "location": "C-09-01",
            },
            "warehouse",
        )

    def test_purchase_approval_partial_receipt_and_completion_are_persisted(self) -> None:
        before_units = self.api_get("/api/dashboard").json()["inventory_units"]
        purchase = self.create_purchase()
        self.assertEqual(purchase["status"], "draft")
        self.assertEqual(purchase["payload"]["lines"][0]["received_quantity"], 0)

        premature = self.receive(purchase["id"], 1)
        self.assertEqual(premature.status_code, 409)
        denied_approval = self.api_post(f"/api/purchase-orders/{purchase['id']}/approve", {}, "warehouse")
        self.assertEqual(denied_approval.status_code, 403)

        approved = self.api_post(f"/api/purchase-orders/{purchase['id']}/approve", {}, "admin")
        self.assertEqual(approved.status_code, 200, approved.text)
        self.assertEqual(approved.json()["status"], "approved")
        replayed_approval = self.api_post(f"/api/purchase-orders/{purchase['id']}/approve", {}, "admin")
        self.assertEqual(replayed_approval.status_code, 200)
        self.assertEqual(replayed_approval.json()["status"], "approved")

        partial = self.receive(purchase["id"], 2)
        self.assertEqual(partial.status_code, 201, partial.text)
        self.assertEqual(partial.json()["purchase_order_status"], "partially_received")
        self.assertEqual(partial.json()["quantity"], 2)
        listed = self.api_get("/api/data/purchase_orders").json()
        updated = next(row for row in listed if row["id"] == purchase["id"])
        self.assertEqual(updated["status"], "partially_received")
        self.assertEqual(updated["payload"]["lines"][0]["received_quantity"], 2)

        extra = self.receive(purchase["id"], 4)
        self.assertEqual(extra.status_code, 409)
        self.assertIn("outstanding quantity of 3", extra.json()["detail"])
        completed = self.receive(purchase["id"], 3, "LOT-PO-BOX-SECOND")
        self.assertEqual(completed.status_code, 201, completed.text)
        self.assertEqual(completed.json()["purchase_order_status"], "received")
        after_units = self.api_get("/api/dashboard").json()["inventory_units"]
        self.assertEqual(after_units, before_units + 5)

    def test_po_receipts_create_lots_locations_audit_and_receipt_records(self) -> None:
        purchase = self.create_purchase(reference="PO-TRACE-002", quantity=2)
        self.api_post(f"/api/purchase-orders/{purchase['id']}/approve", {}, "admin")
        received = self.receive(purchase["id"], 2, "LOT-TRACE-002")
        self.assertEqual(received.status_code, 201)
        stock = self.api_get("/api/data/inventory", "warehouse").json()
        item = next(row for row in stock if row["lot_number"] == "LOT-TRACE-002")
        self.assertEqual(item["location"], "C-09-01")
        self.assertEqual(item["warehouse_code"], "SP-01")
        self.assertEqual(item["available_quantity"], 2)
        receipts = self.api_get("/api/data/receipts", "warehouse").json()
        saved_receipt = next(row for row in receipts if row["id"] == received.json()["id"])
        self.assertEqual(saved_receipt["payload"]["purchase_order_id"], purchase["id"])
        actions = {row["action"] for row in self.api_get("/api/audit").json()}
        self.assertIn("purchasing.order_created", actions)
        self.assertIn("purchasing.order_approved", actions)
        self.assertIn("purchasing.receipt_posted", actions)

    def test_purchase_creation_checks_supplier_sku_role_and_unique_reference(self) -> None:
        unknown_supplier = self.api_post(
            "/api/purchase-orders",
            {
                "supplier_id": "supplier-unknown",
                "reference": "PO-BAD-SUPPLIER",
                "lines": [{"sku": "BOX-010", "quantity": 1, "unit_cost_cents": 100}],
            },
            "admin",
        )
        self.assertEqual(unknown_supplier.status_code, 422)
        unknown_sku = self.api_post(
            "/api/purchase-orders",
            {
                "supplier_id": "supplier-demo",
                "reference": "PO-BAD-SKU",
                "lines": [{"sku": "NOT-A-SKU", "quantity": 1, "unit_cost_cents": 100}],
            },
            "admin",
        )
        self.assertEqual(unknown_sku.status_code, 422)
        forbidden = self.api_post(
            "/api/purchase-orders",
            {
                "supplier_id": "supplier-demo",
                "reference": "PO-WAREHOUSE-FORBIDDEN",
                "lines": [{"sku": "BOX-010", "quantity": 1, "unit_cost_cents": 100}],
            },
            "warehouse",
        )
        self.assertEqual(forbidden.status_code, 403)

        duplicate_body = {
            "supplier_id": "supplier-demo",
            "reference": "PO-UNIQUE-003",
            "lines": [{"sku": "BOX-010", "quantity": 1, "unit_cost_cents": 100}],
        }
        first = self.api_post("/api/purchase-orders", duplicate_body, "admin")
        repeated = self.api_post("/api/purchase-orders", duplicate_body, "admin")
        self.assertEqual(first.status_code, 201)
        self.assertEqual(repeated.status_code, 409)

    def test_purchase_order_input_rejects_negative_cost_and_empty_lines(self) -> None:
        negative_cost = self.api_post(
            "/api/purchase-orders",
            {
                "supplier_id": "supplier-demo",
                "reference": "PO-NEGATIVE-COST",
                "lines": [{"sku": "BOX-010", "quantity": 1, "unit_cost_cents": -1}],
            },
            "admin",
        )
        empty_lines = self.api_post(
            "/api/purchase-orders",
            {
                "supplier_id": "supplier-demo",
                "reference": "PO-EMPTY-LINES",
                "lines": [],
            },
            "admin",
        )
        self.assertEqual(negative_cost.status_code, 422)
        self.assertEqual(empty_lines.status_code, 422)
