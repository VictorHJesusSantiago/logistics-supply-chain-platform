from __future__ import annotations

from support import ScopedApiTestCase


class CatalogAndReceivingTests(ScopedApiTestCase):
    """Exercise master-data controls, inbound receipt, lots, and serial numbers."""

    def test_seed_catalog_contains_products_customers_and_operational_partners(self) -> None:
        products = self.api_get("/api/data/products").json()
        self.assertGreaterEqual(len(products), 3)
        cold = next(product for product in products if product["sku"] == "VAC-001")
        self.assertEqual((cold["cold_min"], cold["cold_max"]), (2.0, 8.0))
        serial = next(product for product in products if product["sku"] == "SENSOR-009")
        self.assertTrue(serial["serialized"])
        customers = self.api_get("/api/data/customers").json()
        self.assertEqual(customers[0]["id"], "customer-demo")
        suppliers = self.api_get("/api/data/suppliers").json()
        self.assertTrue(any(item["reference"] == "SUP-BIO-01" for item in suppliers))

    def test_administrator_can_create_master_data_and_duplicate_reference_is_rejected(self) -> None:
        body = {
            "name": "Fornecedor de Embalagens",
            "reference": "SUP-PACK-02",
            "payload": {"lead_days": 8, "incoterm": "FCA"},
        }
        created = self.api_post("/api/data/suppliers", body)
        self.assertEqual(created.status_code, 201, created.text)
        self.assertEqual(created.json()["status"], "active")
        self.assertEqual(created.json()["payload"]["lead_days"], 8)
        duplicate = self.api_post("/api/data/suppliers", body)
        self.assertEqual(duplicate.status_code, 422)
        self.assertIn("already exists", duplicate.json()["detail"])
        listed = self.api_get("/api/data/suppliers").json()
        self.assertEqual(sum(row["reference"] == "SUP-PACK-02" for row in listed), 1)

    def test_product_validation_and_unique_sku_are_enforced(self) -> None:
        invalid = self.api_post(
            "/api/data/products",
            {
                "sku": "NEW-COLD",
                "name": "Faixa incompleta",
                "price_cents": 500,
                "cold_min": 2.0,
            },
        )
        self.assertEqual(invalid.status_code, 422)
        reversed_range = self.api_post(
            "/api/data/products",
            {
                "sku": "NEW-COLD",
                "name": "Faixa invertida",
                "price_cents": 500,
                "cold_min": 9.0,
                "cold_max": 2.0,
            },
        )
        self.assertEqual(reversed_range.status_code, 422)
        valid = self.api_post(
            "/api/data/products",
            {
                "sku": "NEW-COLD",
                "name": "Medicamento de teste",
                "price_cents": 5999,
                "cold_min": 2.0,
                "cold_max": 8.0,
            },
        )
        self.assertEqual(valid.status_code, 201, valid.text)
        repeated = self.api_post(
            "/api/data/products",
            {
                "sku": "NEW-COLD",
                "name": "SKU duplicado",
                "price_cents": 1,
            },
        )
        self.assertEqual(repeated.status_code, 422)
        self.assertIn("SKU already exists", repeated.json()["detail"])

    def test_warehouse_and_customer_registration_create_real_entities(self) -> None:
        warehouse = self.api_post(
            "/api/data/warehouses",
            {
                "code": "RJ-02",
                "name": "CD Rio de Janeiro",
                "address": "Av. Brasil 2000, Rio de Janeiro, RJ",
            },
        )
        self.assertEqual(warehouse.status_code, 201, warehouse.text)
        self.assertEqual(warehouse.json()["code"], "RJ-02")
        customer = self.api_post(
            "/api/data/customers",
            {
                "name": "Hospital de Teste",
                "email": "estoque@hospital.example.test",
                "address": "Rua Saúde 20, Rio de Janeiro, RJ",
            },
        )
        self.assertEqual(customer.status_code, 201, customer.text)
        self.assertEqual(customer.json()["email"], "estoque@hospital.example.test")
        duplicate_email = self.api_post(
            "/api/data/customers",
            {
                "name": "Email duplicado",
                "email": "estoque@hospital.example.test",
                "address": "Rua 1",
            },
        )
        self.assertEqual(duplicate_email.status_code, 422)

    def test_receipt_posts_lot_stock_and_serial_validation(self) -> None:
        serialized_product = next(
            item for item in self.api_get("/api/data/products").json() if item["sku"] == "SENSOR-009"
        )
        without_serial = self.api_post(
            "/api/receipts",
            {
                "product_id": serialized_product["id"],
                "lot_number": "LOT-NEW-SENSOR",
                "quantity": 1,
                "location": "B-09-01",
            },
            "warehouse",
        )
        self.assertEqual(without_serial.status_code, 422)
        correct = self.api_post(
            "/api/receipts",
            {
                "product_id": serialized_product["id"],
                "lot_number": "LOT-NEW-SENSOR",
                "serial_number": "SN-SENSOR-2001",
                "quantity": 1,
                "location": "B-09-01",
            },
            "warehouse",
        )
        self.assertEqual(correct.status_code, 201, correct.text)
        self.assertEqual(correct.json()["serial_number"], "SN-SENSOR-2001")
        stock = self.api_get("/api/data/inventory", "warehouse").json()
        added = next(row for row in stock if row["serial_number"] == "SN-SENSOR-2001")
        self.assertEqual(added["location"], "B-09-01")
        self.assertEqual(added["available_quantity"], 1)
        receipts = self.api_get("/api/data/receipts", "warehouse").json()
        self.assertTrue(any(row["id"] == correct.json()["id"] for row in receipts))

    def test_warehouse_operator_cannot_change_supplier_or_fleet_records(self) -> None:
        denied_supplier = self.api_post(
            "/api/data/suppliers",
            {
                "name": "Denied",
                "reference": "DENIED-01",
                "payload": {},
            },
            "warehouse",
        )
        denied_carrier = self.api_post(
            "/api/data/carriers",
            {
                "name": "Denied Carrier",
                "reference": "DENIED-CARRIER",
                "payload": {},
            },
            "warehouse",
        )
        self.assertEqual(denied_supplier.status_code, 403)
        self.assertEqual(denied_carrier.status_code, 403)
        purchase = self.api_post(
            "/api/purchase-orders",
            {
                "supplier_id": "supplier-demo",
                "reference": "PO-TEST-01",
                "lines": [{"sku": "BOX-010", "quantity": 1, "unit_cost_cents": 100}],
            },
            "admin",
        )
        self.assertEqual(purchase.status_code, 201, purchase.text)
        self.api_post(f"/api/purchase-orders/{purchase.json()['id']}/approve", {}, "admin")
        received = self.api_post(
            f"/api/purchase-orders/{purchase.json()['id']}/receive",
            {"sku": "BOX-010", "quantity": 1, "lot_number": "LOT-ROLE-01", "location": "C-08-01"},
            "warehouse",
        )
        self.assertEqual(received.status_code, 201, received.text)

    def test_supplier_and_customs_records_are_audited(self) -> None:
        supplier = self.api_post(
            "/api/data/suppliers",
            {
                "name": "Fornecedor Aduaneiro",
                "reference": "SUP-CUSTOMS-01",
                "payload": {"country": "BR", "documents": ["invoice", "packing-list"]},
            },
        )
        self.assertEqual(supplier.status_code, 201)
        customs = self.api_post(
            "/api/data/customs_documents",
            {
                "name": "Packing list sintética",
                "reference": "PACK-LIST-100",
                "payload": {"kind": "packing-list", "origin": "BR", "status": "validated"},
                "status": "validated",
            },
        )
        self.assertEqual(customs.status_code, 201, customs.text)
        audit = self.api_get("/api/audit").json()
        actions = {row["action"] for row in audit}
        self.assertIn("master_record.created", actions)
