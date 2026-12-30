from __future__ import annotations

from support import ScopedApiTestCase


class ReturnsAndFinancialReconciliationTests(ScopedApiTestCase):
    """Test post-delivery RMAs, inventory inspection, and payment matching."""

    def test_customer_reads_only_its_invoices_proofs_and_returns(self) -> None:
        """Expose useful customer records while keeping every list tenant-scoped."""
        own_order = self.new_order(role="customer", key="customer-owned-records", reference="OWN-RECORDS")
        self.advance_to_packed(own_order["id"])
        self.dispatch_order(own_order["id"])
        self.transit_to_delivery(own_order["id"])
        self.deliver_order(own_order["id"])
        own_invoice = self.issue_invoice(own_order["id"])
        own_return = self.api_post(
            "/api/returns",
            {
                "order_id": own_order["id"],
                "reason": "Customer requested a quantity correction",
                "lines": [{"sku": "VAC-001", "quantity": 1}],
            },
            "customer",
        )
        self.assertEqual(own_return.status_code, 201, own_return.text)

        foreign_customer = self.api_post(
            "/api/data/customers",
            {"name": "Another account", "email": "another@example.test", "address": "Test Street 2"},
        ).json()
        foreign_response = self.api_post(
            "/api/orders",
            {
                "customer_id": foreign_customer["id"],
                "external_reference": "FOREIGN-RECORDS",
                "lines": [{"sku": "VAC-001", "quantity": 1}],
            },
            "admin",
            {"Idempotency-Key": "foreign-owned-records"},
        )
        self.assertEqual(foreign_response.status_code, 201, foreign_response.text)
        foreign_order = foreign_response.json()
        self.advance_to_packed(foreign_order["id"])
        self.dispatch_order(foreign_order["id"])
        self.transit_to_delivery(foreign_order["id"])
        self.deliver_order(foreign_order["id"])
        foreign_invoice = self.issue_invoice(foreign_order["id"])
        foreign_return = self.api_post(
            "/api/returns",
            {
                "order_id": foreign_order["id"],
                "reason": "Another customer's return",
                "lines": [{"sku": "VAC-001", "quantity": 1}],
            },
            "admin",
        )
        self.assertEqual(foreign_return.status_code, 201, foreign_return.text)

        invoices = self.api_get("/api/data/invoices", "customer").json()
        proofs = self.api_get("/api/data/proofs_of_delivery", "customer").json()
        returns = self.api_get("/api/data/returns", "customer").json()
        own_detail = self.api_get(f"/api/orders/{own_order['id']}", "customer").json()
        self.assertEqual([row["id"] for row in invoices], [own_invoice["id"]])
        self.assertEqual([row["order_id"] for row in proofs], [own_order["id"]])
        self.assertEqual([row["id"] for row in returns], [own_return.json()["id"]])
        self.assertEqual(own_detail["proof_of_delivery"]["recipient_name"], "Pessoa de Teste")
        self.assertNotIn(foreign_invoice["id"], {row["id"] for row in invoices})
        self.assertNotIn(foreign_order["id"], {row["order_id"] for row in proofs})

    def deliver_and_invoice(self, quantity: int = 2) -> tuple[dict, dict]:
        """Complete the order lifecycle and return the persisted invoice data."""
        order = self.new_order(
            lines=[{"sku": "VAC-001", "quantity": quantity}],
            key=f"return-order-{quantity}",
            reference=f"RETURN-ORDER-{quantity}",
        )
        self.advance_to_packed(order["id"])
        self.dispatch_order(order["id"])
        self.transit_to_delivery(order["id"])
        self.deliver_order(order["id"])
        invoice = self.issue_invoice(order["id"])
        return order, invoice

    def test_customer_can_request_rma_and_warehouse_can_restock_after_inspection(self) -> None:
        order, _ = self.deliver_and_invoice()
        requested = self.api_post(
            "/api/returns",
            {
                "order_id": order["id"],
                "reason": "Produto entregue em embalagem excedente",
                "lines": [{"sku": "VAC-001", "quantity": 1}],
            },
            "customer",
        )
        self.assertEqual(requested.status_code, 201, requested.text)
        self.assertEqual(requested.json()["status"], "requested")
        self.assertEqual(requested.json()["lines"][0]["quantity"], 1)
        before = self.api_get("/api/dashboard").json()["inventory_units"]
        inspection = self.api_post(
            f"/api/returns/{requested.json()['id']}/receive",
            {
                "condition": "sellable",
            },
            "warehouse",
        )
        self.assertEqual(inspection.status_code, 200, inspection.text)
        self.assertEqual(inspection.json()["status"], "received")
        after = self.api_get("/api/dashboard").json()["inventory_units"]
        self.assertEqual(after, before + 1)
        returned = self.api_get("/api/data/returns", "warehouse").json()
        self.assertTrue(any(row["id"] == requested.json()["id"] for row in returned))

    def test_return_cannot_exceed_delivered_quantity(self) -> None:
        order, _ = self.deliver_and_invoice(quantity=1)
        response = self.api_post(
            "/api/returns",
            {
                "order_id": order["id"],
                "reason": "Excede o enviado",
                "lines": [{"sku": "VAC-001", "quantity": 2}],
            },
            "customer",
        )
        self.assertEqual(response.status_code, 422)
        self.assertIn("quantity is invalid", response.json()["detail"])

    def test_return_restock_is_idempotent_and_rejects_invalid_quality(self) -> None:
        order, _ = self.deliver_and_invoice(quantity=1)
        request = self.api_post(
            "/api/returns",
            {
                "order_id": order["id"],
                "reason": "Inspeção repetível",
                "lines": [{"sku": "VAC-001", "quantity": 1}],
            },
            "customer",
        ).json()
        invalid = self.api_post(f"/api/returns/{request['id']}/receive", {"condition": "unknown"}, "warehouse")
        self.assertEqual(invalid.status_code, 422)
        baseline = self.api_get("/api/dashboard").json()["inventory_units"]
        first = self.api_post(f"/api/returns/{request['id']}/receive", {"condition": "sellable"}, "warehouse")
        second = self.api_post(f"/api/returns/{request['id']}/receive", {"condition": "sellable"}, "warehouse")
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(second.json()["status"], "received")
        self.assertEqual(self.api_get("/api/dashboard").json()["inventory_units"], baseline + 1)

    def test_payment_mismatch_is_reported_without_marking_invoice_paid(self) -> None:
        _, invoice = self.deliver_and_invoice(quantity=1)
        imported = self.api_post(
            f"/api/invoices/{invoice['id']}/payments",
            {
                "amount_cents": invoice["amount_cents"] - 1,
                "external_reference": "BANK-MISMATCH-001",
            },
        )
        self.assertEqual(imported.status_code, 201, imported.text)
        result = self.api_post("/api/reconciliation/run", {}, "admin")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["matched_count"], 0)
        self.assertEqual(result.json()["unmatched_count"], 1)
        updated_payment = self.api_get("/api/data/payments").json()[0]
        updated_invoice = self.api_get("/api/data/invoices").json()[0]
        self.assertEqual(updated_payment["status"], "amount_mismatch")
        self.assertEqual(updated_invoice["status"], "issued")

    def test_reused_bank_statement_reference_is_rejected(self) -> None:
        _, invoice = self.deliver_and_invoice(quantity=1)
        payload = {"amount_cents": invoice["amount_cents"], "external_reference": "BANK-DUPLICATE-01"}
        first = self.api_post(f"/api/invoices/{invoice['id']}/payments", payload)
        repeated = self.api_post(f"/api/invoices/{invoice['id']}/payments", payload)
        self.assertEqual(first.status_code, 201)
        self.assertEqual(repeated.status_code, 409)

    def test_customer_cannot_file_return_for_another_tenant(self) -> None:
        _, invoice = self.deliver_and_invoice(quantity=1)
        other = self.api_post(
            "/api/data/customers",
            {
                "name": "Outro cliente",
                "email": "returns@example.test",
                "address": "Rua 8",
            },
        ).json()
        foreign = self.api_post(
            "/api/orders",
            {
                "customer_id": other["id"],
                "external_reference": "OTHER-DELIVERED",
                "lines": [{"sku": "VAC-001", "quantity": 1}],
            },
            "admin",
            {"Idempotency-Key": "other-delivered-order"},
        ).json()
        self.assertNotEqual(foreign["id"], invoice["order_id"])
        denied = self.api_post(
            "/api/returns",
            {
                "order_id": foreign["id"],
                "reason": "Tentativa cross-tenant",
                "lines": [{"sku": "VAC-001", "quantity": 1}],
            },
            "customer",
        )
        self.assertEqual(denied.status_code, 403)
