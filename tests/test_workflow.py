from __future__ import annotations

from support import ScopedApiTestCase


class CompleteOrderWorkflowTests(ScopedApiTestCase):
    """Verify the main commercial, warehouse, transport, and billing journey."""

    def test_order_is_reserved_picked_packed_shipped_delivered_and_billed(self) -> None:
        order = self.new_order(
            lines=[{"sku": "VAC-001", "quantity": 2}, {"sku": "SENSOR-009", "quantity": 1}],
        )
        order_id = order["id"]
        self.assertEqual(order["status"], "created")
        self.assertEqual(order["total_cents"], 71880)
        self.assertEqual(len(order["lines"]), 2)

        reserved = self.api_post(f"/api/orders/{order_id}/reserve", {}, "warehouse")
        self.assertEqual(reserved.status_code, 200, reserved.text)
        allocations = reserved.json()["allocations"]
        self.assertEqual(reserved.json()["status"], "reserved")
        self.assertEqual(sum(item["quantity"] for item in allocations), 3)
        cold_lots = [item["lot_number"] for item in allocations if item["lot_number"].startswith("LOT-VAC")]
        self.assertEqual(cold_lots, ["LOT-VAC-2027-01"])
        serials = [item["serial_number"] for item in allocations if item["serial_number"]]
        self.assertEqual(serials, ["SN-SENSOR-1001"])

        picked = self.api_post(f"/api/orders/{order_id}/pick", {}, "warehouse")
        self.assertEqual(picked.status_code, 200, picked.text)
        self.assertEqual(picked.json()["status"], "picked")
        self.assertTrue(all(item["picked_quantity"] == item["quantity"] for item in picked.json()["allocations"]))

        packed = self.api_post(f"/api/orders/{order_id}/pack", {}, "warehouse")
        self.assertEqual(packed.status_code, 200, packed.text)
        self.assertEqual(packed.json()["status"], "packed")

        dispatched = self.dispatch_order(order_id)
        self.assertEqual(dispatched["status"], "dispatched")
        self.assertTrue(dispatched["shipment"]["tracking_number"].startswith("TRK-"))
        self.assertEqual(dispatched["tracking_events"][0]["event_code"], "dispatched")

        movement = self.api_post(
            f"/api/orders/{order_id}/tracking",
            {
                "event_code": "in_transit",
                "location": "Campinas, SP",
            },
            "carrier",
        )
        self.assertEqual(movement.status_code, 200, movement.text)
        self.assertEqual(movement.json()["status"], "in_transit")
        self.assertEqual(movement.json()["tracking_events"][-1]["location"], "Campinas, SP")

        sensor = self.api_post(
            f"/api/orders/{order_id}/sensors",
            {
                "temperature_c": 14.0,
                "device_id": "LOGGER-COLD-99",
            },
            "carrier",
        )
        self.assertEqual(sensor.status_code, 200, sensor.text)
        self.assertFalse(sensor.json()["within_range"])
        self.assertEqual(sensor.json()["minimum_c"], 2.0)
        self.assertEqual(sensor.json()["maximum_c"], 8.0)

        arrival = self.api_post(
            f"/api/orders/{order_id}/tracking",
            {
                "event_code": "out_for_delivery",
                "location": "São Paulo, SP",
            },
            "carrier",
        )
        self.assertEqual(arrival.status_code, 200, arrival.text)
        self.assertEqual(arrival.json()["status"], "out_for_delivery")
        proof = self.deliver_order(order_id)
        self.assertEqual(proof["recipient_name"], "Pessoa de Teste")
        self.assertEqual(proof["condition"], "good")

        final_order = self.api_get(f"/api/orders/{order_id}").json()
        self.assertEqual(final_order["status"], "delivered")
        self.assertEqual(final_order["tracking_events"][-1]["event_code"], "delivered")
        cold_allocation = next(item for item in final_order["allocations"] if item["lot_number"].startswith("LOT-VAC"))
        self.assertEqual(cold_allocation["quantity"], 2)

        invoice = self.issue_invoice(order_id)
        self.assertEqual(invoice["amount_cents"], order["total_cents"])
        self.assertEqual(invoice["status"], "issued")
        billed = self.api_post(f"/api/orders/{order_id}/invoice", {}, "admin")
        self.assertEqual(billed.status_code, 201)
        self.assertEqual(billed.json()["id"], invoice["id"])

        payment = self.api_post(
            f"/api/invoices/{invoice['id']}/payments",
            {
                "amount_cents": invoice["amount_cents"],
                "external_reference": f"BANK-{invoice['invoice_number']}",
            },
            "admin",
        )
        self.assertEqual(payment.status_code, 201, payment.text)
        self.assertEqual(payment.json()["status"], "unreconciled")
        run = self.api_post("/api/reconciliation/run", {}, "admin")
        self.assertEqual(run.status_code, 200, run.text)
        self.assertEqual(run.json()["matched_count"], 1)
        self.assertEqual(run.json()["unmatched_count"], 0)

        payment_row = self.api_get("/api/data/payments").json()[0]
        invoice_row = self.api_get("/api/data/invoices").json()[0]
        self.assertEqual(payment_row["status"], "matched")
        self.assertEqual(invoice_row["status"], "paid")
        self.assertEqual(self.api_get("/api/orders").json()[0]["status"], "invoiced")

    def test_actions_are_idempotent_after_the_transition_completes(self) -> None:
        order = self.new_order()
        order_id = order["id"]
        first = self.api_post(f"/api/orders/{order_id}/reserve", {}, "warehouse")
        second = self.api_post(f"/api/orders/{order_id}/reserve", {}, "warehouse")
        self.assertEqual(second.status_code, 200)
        self.assertEqual(first.json()["allocations"], second.json()["allocations"])
        reserved_cold_lot = next(
            row for row in self.api_get("/api/data/inventory").json() if row["lot_number"] == "LOT-VAC-2027-01"
        )
        self.assertEqual(reserved_cold_lot["reserved_quantity"], 2)

        self.api_post(f"/api/orders/{order_id}/pick", {}, "warehouse")
        self.api_post(f"/api/orders/{order_id}/pack", {}, "warehouse")
        first_dispatch = self.dispatch_order(order_id)
        second_dispatch = self.api_post(f"/api/orders/{order_id}/dispatch", {}, "warehouse")
        self.assertEqual(second_dispatch.status_code, 200)
        self.assertEqual(first_dispatch["shipment"]["id"], second_dispatch.json()["shipment"]["id"])

    def test_dashboard_and_fefo_inventory_are_consistent(self) -> None:
        before = self.api_get("/api/dashboard").json()
        self.assertEqual(before["inventory_units"], 202)
        self.assertEqual(before["reserved_units"], 0)
        order = self.new_order(lines=[{"sku": "VAC-001", "quantity": 3}])
        self.api_post(f"/api/orders/{order['id']}/reserve", {}, "warehouse")
        after = self.api_get("/api/dashboard").json()
        self.assertEqual(after["reserved_units"], 3)
        self.assertEqual(after["orders_by_status"]["reserved"], 1)
        stock = self.api_get("/api/reports/stock-aging", "warehouse").json()
        first_lot = next(item for item in stock if item["lot_number"] == "LOT-VAC-2027-01")
        self.assertEqual(first_lot["available_quantity"], 57)
