from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from fastapi.testclient import TestClient

from logistics.database import initialize
from logistics.main import app

TOKENS = {
    "admin": "demo-admin-token",
    "warehouse": "demo-warehouse-token",
    "carrier": "demo-carrier-token",
    "customer": "demo-customer-token",
}


class ScopedApiTestCase(unittest.TestCase):
    """Give every API test an isolated persistent database and demo identities."""

    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory(prefix="logistics-tests-")
        self.database_file = Path(self.temp_directory.name) / "platform.db"
        self.database_patch = patch("logistics.database.DEFAULT_DATABASE", self.database_file)
        self.database_patch.start()
        initialize()
        self.client_context = TestClient(app)
        self.client = self.client_context.__enter__()

    def tearDown(self) -> None:
        self.client_context.__exit__(None, None, None)
        self.database_patch.stop()
        self.temp_directory.cleanup()

    def headers(self, role: str = "admin", **extra: str) -> dict[str, str]:
        """Return auth and caller headers, allowing tests to vary identity scope."""
        result = {"Authorization": f"Bearer {TOKENS[role]}"}
        result.update(extra)
        return result

    def api_get(self, path: str, role: str = "admin"):
        """Issue a JSON GET with the selected synthetic role token."""
        return self.client.get(path, headers=self.headers(role))

    def api_post(
        self, path: str, body: dict[str, Any], role: str = "admin", extra_headers: dict[str, str] | None = None
    ):
        """Issue a JSON POST with an isolated identity and custom headers."""
        headers = self.headers(role)
        if extra_headers:
            headers.update(extra_headers)
        return self.client.post(path, json=body, headers=headers)

    def new_order(
        self,
        key: str = "test-order-001",
        role: str = "admin",
        lines: list[dict[str, Any]] | None = None,
        reference: str = "TEST-ORDER-001",
    ) -> dict[str, Any]:
        """Create an order fixture through the public API, never bypassing services."""
        body = {
            "external_reference": reference,
            "shipping_address": "Rua Teste 100, São Paulo, SP",
            "lines": lines or [{"sku": "VAC-001", "quantity": 2}],
        }
        response = self.api_post("/api/orders", body, role, {"Idempotency-Key": key})
        self.assertIn(response.status_code, (201, 200), response.text)
        return response.json()

    def advance_to_packed(self, order_id: str, role: str = "warehouse") -> dict[str, Any]:
        """Run reservation, picking, and packing through their role-checked routes."""
        reserve = self.api_post(f"/api/orders/{order_id}/reserve", {}, role)
        self.assertEqual(reserve.status_code, 200, reserve.text)
        pick = self.api_post(f"/api/orders/{order_id}/pick", {}, role)
        self.assertEqual(pick.status_code, 200, pick.text)
        packed = self.api_post(f"/api/orders/{order_id}/pack", {}, role)
        self.assertEqual(packed.status_code, 200, packed.text)
        return packed.json()

    def dispatch_order(self, order_id: str, carrier_id: str = "carrier-demo") -> dict[str, Any]:
        """Assign the seeded route and vehicle, optionally choosing a carrier."""
        response = self.api_post(
            f"/api/orders/{order_id}/dispatch",
            {
                "carrier_id": carrier_id,
                "fleet_vehicle_id": "vehicle-demo",
                "route_id": "route-demo",
            },
            "warehouse",
        )
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def transit_to_delivery(self, order_id: str) -> dict[str, Any]:
        """Post both synthetic carrier movement updates in route order."""
        first = self.api_post(
            f"/api/orders/{order_id}/tracking",
            {
                "event_code": "in_transit",
                "location": "Rodovia dos Bandeirantes, SP",
            },
            "carrier",
        )
        self.assertEqual(first.status_code, 200, first.text)
        second = self.api_post(
            f"/api/orders/{order_id}/tracking",
            {
                "event_code": "out_for_delivery",
                "location": "São Paulo, SP",
            },
            "carrier",
        )
        self.assertEqual(second.status_code, 200, second.text)
        return second.json()

    def deliver_order(self, order_id: str, condition: str = "good") -> dict[str, Any]:
        """Record the simulated recipient receipt and return its proof document."""
        response = self.api_post(
            f"/api/orders/{order_id}/delivery",
            {
                "recipient_name": "Pessoa de Teste",
                "condition": condition,
                "notes": "Receipt recorded by an automated local test.",
            },
            "carrier",
        )
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def issue_invoice(self, order_id: str) -> dict[str, Any]:
        """Issue the synthetic invoice using the administrator billing route."""
        response = self.api_post(f"/api/orders/{order_id}/invoice", {}, "admin")
        self.assertEqual(response.status_code, 201, response.text)
        return response.json()

    def assert_json_error(self, response, status_code: int, detail_fragment: str) -> None:
        """Check a stable business error status and readable explanation."""
        self.assertEqual(response.status_code, status_code, response.text)
        body = response.json()
        self.assertIn(detail_fragment.lower(), json.dumps(body, ensure_ascii=False).lower())
