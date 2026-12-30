from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


@dataclass(frozen=True)
class Principal:
    """Identity and tenant scope attached to a synthetic local demo token."""

    id: str
    role: str
    customer_id: str | None = None
    carrier_id: str | None = None


# These are public demonstration tokens, not production credentials or secrets.
DEMO_PRINCIPALS = {
    "demo-admin-token": Principal("user-admin", "admin"),
    "demo-warehouse-token": Principal("user-warehouse", "warehouse_operator"),
    "demo-carrier-token": Principal("user-carrier", "carrier", carrier_id="carrier-demo"),
    "demo-customer-token": Principal("customer-demo", "customer", customer_id="customer-demo"),
}

bearer_scheme = HTTPBearer(auto_error=False)

ROLE_PERMISSIONS: Final[dict[str, frozenset[str]]] = {
    "admin": frozenset(
        {
            "catalog.read",
            "catalog.manage",
            "customers.manage",
            "orders.create",
            "orders.read_all",
            "orders.fulfill",
            "inventory.read",
            "inventory.receive",
            "purchases.manage",
            "shipments.read_all",
            "tracking.update_all",
            "delivery.record_all",
            "cold_chain.record_all",
            "returns.manage",
            "billing.manage",
            "audit.read",
            "notifications.read",
        }
    ),
    "warehouse_operator": frozenset(
        {
            "catalog.read",
            "orders.read_all",
            "orders.fulfill",
            "inventory.read",
            "inventory.receive",
            "purchases.manage",
            "shipments.read_all",
            "returns.manage",
            "notifications.read",
        }
    ),
    "carrier": frozenset(
        {
            "catalog.read",
            "shipments.read_assigned",
            "tracking.update_assigned",
            "delivery.record_assigned",
            "cold_chain.record_assigned",
            "notifications.read",
        }
    ),
    "customer": frozenset(
        {
            "catalog.read",
            "orders.create",
            "orders.read_own",
            "returns.request_own",
            "billing.read_own",
            "notifications.read",
        }
    ),
}

ROLE_DESCRIPTIONS: Final[dict[str, str]] = {
    "admin": "Full control over local demonstration operations and audit data.",
    "warehouse_operator": "Inbound, storage, picking, packing, dispatch, and return inspection.",
    "carrier": "Assigned shipment movement, delivery, and temperature telemetry.",
    "customer": "Own order creation, tracking visibility, and return requests.",
}


def permissions_for(principal: Principal) -> list[str]:
    """Expose the explicit capability list associated with the caller's role."""
    return sorted(ROLE_PERMISSIONS.get(principal.role, frozenset()))


def role_description(principal: Principal) -> str:
    """Return a human-readable explanation of the current demonstration profile."""
    return ROLE_DESCRIPTIONS.get(principal.role, "No permissions assigned.")


def has_permission(principal: Principal, permission: str) -> bool:
    """Check a named capability without depending on UI or caller-supplied claims."""
    return permission in ROLE_PERMISSIONS.get(principal.role, frozenset())


def require_permissions(*required_permissions: str):
    """Build a route dependency that checks capabilities rather than role labels."""
    required = frozenset(required_permissions)

    async def permission_dependency(principal: Principal = Depends(current_principal)) -> Principal:
        allowed = ROLE_PERMISSIONS.get(principal.role, frozenset())
        missing = sorted(required - allowed)
        if missing:
            raise HTTPException(
                status_code=403,
                detail=f"Missing permission: {', '.join(missing)}",
            )
        return principal

    return permission_dependency


async def current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> Principal:
    """Resolve local demo bearer tokens and reject absent or unknown identities."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer token required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    principal = DEMO_PRINCIPALS.get(credentials.credentials)
    if principal is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unknown demo token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return principal


def require_roles(*allowed_roles: str):
    """Build a dependency that enforces an explicit role allow-list per route."""
    allowed = frozenset(allowed_roles)

    async def role_dependency(principal: Principal = Depends(current_principal)) -> Principal:
        if principal.role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role {principal.role} cannot perform this operation",
            )
        return principal

    return role_dependency


def ensure_customer_scope(principal: Principal, customer_id: str) -> None:
    """Prevent customer identities from reading or creating another tenant's data."""
    if principal.role == "customer" and principal.customer_id != customer_id:
        raise HTTPException(status_code=403, detail="Customer access is limited to its own account")


def ensure_carrier_scope(principal: Principal, carrier_id: str) -> None:
    """Limit carrier operators to shipments assigned to their simulated carrier."""
    if principal.role == "carrier" and principal.carrier_id != carrier_id:
        raise HTTPException(status_code=403, detail="Carrier access is limited to assigned shipments")
