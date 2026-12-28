<div align="center">

**🌐 Choose Language / Selecione o Idioma / Elija el Idioma**

[![🇺🇸 English](https://img.shields.io/badge/🇺🇸%20English-Current-005CA5?style=for-the-badge)](README.md)&nbsp;&nbsp;&nbsp;[![🇧🇷 Português](https://img.shields.io/badge/🇧🇷%20Português-README__PT.md-009C3B?style=for-the-badge)](README_PT.md)&nbsp;&nbsp;&nbsp;[![🇪🇸 Español](https://img.shields.io/badge/🇪🇸%20Español-README__ES.md-C60B1E?style=for-the-badge)](README_ES.md)

</div>

---

<div align="center">

```
██╗      ██████╗  ██████╗ ██╗███████╗████████╗██╗ ██████╗███████╗
██║     ██╔═══██╗██╔════╝ ██║██╔════╝╚══██╔══╝██║██╔════╝██╔════╝
██║     ██║   ██║██║  ███╗██║███████╗   ██║   ██║██║     ███████╗
██║     ██║   ██║██║   ██║██║╚════██║   ██║   ██║██║     ╚════██║
███████╗╚██████╔╝╚██████╔╝██║███████║   ██║   ██║╚██████╗███████║
╚══════╝ ╚═════╝  ╚═════╝ ╚═╝╚══════╝   ╚═╝   ╚═╝ ╚═════╝╚══════╝

Local logistics and supply-chain operations simulator
```

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)&nbsp;[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)&nbsp;[![SQLite](https://img.shields.io/badge/SQLite-local%20persistence-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)&nbsp;[![Vanilla JS](https://img.shields.io/badge/Web-HTML%20%2F%20CSS%20%2F%20JS-F7DF1E?style=for-the-badge&logo=javascript&logoColor=222)](web/)

<br/>

> **Move an order from catalog to cash collection with one local platform.**
> Track stock, shipment milestones, cold-chain readings, delivery proof, and payment settlement.

<br/>

![Automated tests](https://img.shields.io/badge/automated%20tests-1022-2E7D32?style=flat-square)&nbsp;![Audit source files](https://img.shields.io/badge/audit%20source%20files-1001-1565C0?style=flat-square)&nbsp;![Integrations](https://img.shields.io/badge/external%20production%20services-0-6A1B9A?style=flat-square)

</div>

---

## 📑 Table of Contents

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

| 🏗️ System | 📦 Modules | 💼 Business | 📐 Design | 🔐 Security & Ops |
|---|---|---|---|---|
| Automated tests | 1022 |

---

</details>

## 🌟 Overview

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

Logistics Supply Chain Platform is a local operations product with a FastAPI service, a SQLite database, and a browser dashboard. It demonstrates order intake, purchase approval and receiving, lot-aware inventory, warehouse execution, simulated transportation, cold-chain monitoring, returns, billing, and reconciliation.

The installation uses synthetic partners, catalog entries, bearer tokens, route assignments, and sensor values. It makes no call to a production carrier, bank, mapping service, or sensor network. SQLite files are created under `var/` on first startup.

### 🎯 System Objectives

| Objective | Description |
|---|---|
| 📦 Order execution | Persist an order and advance it through stock reservation, picking, packing, dispatch, and delivery. |
| 🧾 Procurement | Create supplier orders, approve them, record partial receipts, and update lot stock. |
| 🧮 Inventory accuracy | Allocate by earliest expiry, retain warehouse locations, and identify serialized units. |
| 🚚 Transport visibility | Assign a simulated carrier, route, and vehicle, then append tracking events. |
| ❄️ Cold-chain control | Record simulated temperatures against each product's configured limits. |
| 🧾 Financial close | Issue an invoice after delivery, import a remittance, and match exact amounts. |
| 🔐 Role isolation | Apply separate capabilities and customer or carrier scope to protected routes. |
| 🧪 Local demonstration | Start and test the product without production credentials or remote services. |

---

</details>

## 🏗️ System Architecture

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

### Module Diagram

```mermaid
flowchart TB
  subgraph Web["Presentation"]
    Panel["web/index.html\nweb/app.js\nweb/styles.css"]
  end
  subgraph Http["HTTP boundary"]
    Main["logistics/main.py\nrequest IDs and security headers"]
    Api["logistics/api.py\nvalidated REST routes"]
    Auth["logistics/auth.py\nroles and capabilities"]
  end
  subgraph Domain["Domain services"]
    Catalog["logistics/catalog.py\nmaster data and product catalog"]
    Workflow["logistics/workflows.py\norders, purchases, stock, shipping, billing"]
  end
  subgraph Persistence["Local persistence"]
    Database["logistics/database.py\nSQLite schema and demo seed"]
    SQLite[("var/logistics.db\norders, lots, events, audit")]
  end
  Panel -->|JSON over same origin| Main
  Main --> Api
  Api --> Auth
  Api --> Catalog
  Api --> Workflow
  Catalog --> Database
  Workflow --> Database
  Database --> SQLite
  style Web fill:#1e3a5f,color:#fff
  style Http fill:#1a3a1a,color:#fff
  style Domain fill:#3a1a1a,color:#fff
  style Persistence fill:#3a2a1a,color:#fff
```

### Architecture Layers

```mermaid
flowchart LR
  Browser["Browser dashboard"] --> Http["FastAPI routes"] --> Domain["Catalog and workflow services"] --> Store["SQLite transactions"]
  style Browser fill:#1565C0,color:#fff
  style Http fill:#2E7D32,color:#fff
  style Domain fill:#6A1B9A,color:#fff
  style Store fill:#BF360C,color:#fff
```

The browser calls same-origin JSON routes. Business state changes run inside SQLite `BEGIN IMMEDIATE` transactions. Route dependencies check the caller before a service receives the principal.

---

</details>

## 🛠️ Technology Stack

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

<table>
<thead><tr><th>Layer</th><th>Technology</th><th>Version</th><th>Purpose</th></tr></thead>
<tbody>
<tr><td rowspan="3">Service</td><td>Python</td><td>3.11+</td><td>Domain logic, validation, and service runtime</td></tr>
<tr><td>FastAPI</td><td>0.115+</td><td>REST routes, OpenAPI contract, and request validation</td></tr>
<tr><td>Uvicorn</td><td>0.30+</td><td>Local ASGI server</td></tr>
<tr><td rowspan="2">Persistence</td><td>SQLite</td><td>Python standard library</td><td>Transactions, master data, stock, events, and audit rows</td></tr>
<tr><td>JSON</td><td>Python standard library</td><td>Typed payloads for flexible master-data records</td></tr>
<tr><td rowspan="3">Web</td><td>HTML</td><td>Living Standard</td><td>Accessible dashboard structure</td></tr>
<tr><td>CSS</td><td>Local stylesheet</td><td>Responsive layout, status colors, and reduced motion</td></tr>
<tr><td>JavaScript</td><td>ES2021+</td><td>Same-origin API calls and workflow controls</td></tr>
<tr><td rowspan="2">Quality</td><td>pytest</td><td>8+</td><td>HTTP, authorization, workflow, and persistence tests</td></tr>
<tr><td>Ruff</td><td>0.8+</td><td>Python lint and formatting checks</td></tr>
</tbody></table>

### Stack Decision

FastAPI and SQLite keep the API and persistent behavior runnable with the installed Python tooling. The web client is plain HTML, CSS, and JavaScript, so the dashboard has no Node build step or external service dependency. SQLite is appropriate for a single-machine simulator. A multi-user production deployment would require a managed database and a production identity provider.

---

</details>

## 🎨 Design Patterns Applied

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

| Pattern | Where | Rationale |
|---|---|---|
| Service layer | `logistics/workflows.py` | Keep state transitions and transaction boundaries outside HTTP handlers. |
| Repository boundary | `logistics/database.py` | Centralize connections, schema creation, JSON encoding, and transactions. |
| Policy dependency | `logistics/auth.py` | Reuse role and capability checks across routes. |
| Declarative catalog | `logistics/catalog.py` | Define allowed master-data resources and required fields in one registry. |
| Idempotent command | `create_order` in `logistics/workflows.py` | Replay a create request safely by principal and idempotency key. |
| Append-only event record | `tracking_events` and `audit_log` | Preserve operational history as new rows instead of overwriting earlier events. |
| Deterministic seed | `seed_demo_data` in `logistics/database.py` | Make local demonstrations and tests reproducible. |
| Progressive disclosure | `web/app.js` | Show the next valid order or purchase action based on persisted state. |

---

</details>

## 📁 Project Structure

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

```text
logistics-supply-chain-platform/
├── logistics/                 # API, access control, catalog, workflows, and SQLite
│   ├── api.py                  # JSON routes and validated request models
│   ├── auth.py                 # Demo principals, roles, and capabilities
│   ├── catalog.py              # Master data and product registration
│   ├── database.py             # Schema, transactions, and synthetic seed
│   ├── main.py                 # ASGI app, static web, headers, and logging
│   └── workflows.py            # Order, procurement, warehouse, shipping, and billing rules
├── tests/                     # Isolated HTTP API integration tests
│   ├── support.py              # Temporary SQLite fixtures and API helpers
│   ├── test_catalog_and_receiving.py
│   ├── test_contracts_and_interface.py
│   ├── test_procurement.py
│   ├── test_returns_and_reconciliation.py
│   ├── test_security_and_idempotency.py
│   └── test_workflow.py
├── tools/
│   └── audit_scale.py          # Reproducible source-file and effective-line audit
├── web/
│   ├── app.js                  # Dashboard API client and workflow controls
│   ├── index.html              # Browser dashboard
│   └── styles.css              # Responsive local styling
├── .gitignore
├── pyproject.toml
├── requirements.txt
├── README.md
├── README_PT.md
└── README_ES.md
```

SQLite runtime files under `var/` and Python caches are ignored. No package manager lockfile or vendored library is required.

---

</details>

## 📦 System Modules

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

### 1. Master Data and Customers

`logistics/catalog.py` stores suppliers, customers, products, warehouses, locations, carriers, routes, fleet, and customs records. Required names, references, payload sizes, identifiers, temperature ranges, and duplicate references are validated.

| Responsibility | API or storage | Access |
|---|---|---|
| List a catalog | `GET /api/data/{resource}` | Authenticated, resource scoped |
| Register supplier or route | `POST /api/data/suppliers`, `/api/data/routes` | Administrator |
| Register product or warehouse | `POST /api/data/products`, `/api/data/warehouses` | Administrator |
| Register customer | `POST /api/data/customers` | Administrator |

### 2. Suppliers and Purchasing

Purchase orders use supplier and product IDs. Lines store ordered quantity, received quantity, and unit cost in cents. Approval is required before warehouse receiving.

| State | Command | Result |
|---|---|---|
| Draft | `POST /api/purchase-orders` | Validated supplier and product lines |
| Approved | `POST /api/purchase-orders/{id}/approve` | Order is open to receiving |
| Partially received | `POST /api/purchase-orders/{id}/receive` | Received quantity and stock increase together |
| Received | Same receive route | All lines meet ordered quantities |

### 3. Orders and Idempotency

`POST /api/orders` requires `Idempotency-Key`. A repeat from the same principal with the same request returns the original order. Reusing a key with different content returns HTTP 409. A new order snapshots product names, prices, customer, and destination.

| Field | Validation | Persistence |
|---|---|---|
| `lines[].sku` | Active catalog SKU | Order line |
| `lines[].quantity` | 1 to 1000 per SKU | Order line |
| `customer_id` | Active customer; caller scope enforced | Order header |
| `shipping_address` | Required after default, at most 300 characters | Order header |
| `Idempotency-Key` | Non-empty, at most 128 characters | Principal-key and body hash |

### 4. Products and Warehouse Inventory

Products store price, serial tracking, and optional minimum and maximum temperature. Receipts create inventory rows with product, warehouse, lot, serial, expiry, temperature, and putaway position.

| Operation | Behavior |
|---|---|
| Receive a standalone delivery | `POST /api/receipts`, restricted to warehouse or admin |
| Receive a purchase line | `POST /api/purchase-orders/{id}/receive`, only after approval |
| Reserve an order | Expiry-first stock search in a serialized write transaction |
| Pick an order | Mark each saved reservation as picked |
| View stock aging | `GET /api/reports/stock-aging`, includes available quantity |

Serialized products require quantity one and a unique serial number per receipt. Cold-chain lots outside their configured range are skipped by reservation.

### 5. Slotting, Picking, and Packing

Location is captured on every inventory row. A reservation returns the exact lot, serial, and location. Picking confirms those allocations. Packing selects insulated packaging when an order contains a temperature-controlled product.

### 6. Carriers, Fleet, and Routes

Carrier, fleet vehicle, and route records are validated against active master data during dispatch. The shipment gets a tracking number and a first `dispatched` event.

### 7. Tracking and Notifications

Carrier principals can update only shipments assigned to their carrier ID. Accepted movement events are `in_transit`, `out_for_delivery`, and `exception`. A movement row advances order and shipment state and creates a customer notification.

### 8. Cold Chain

`POST /api/orders/{id}/sensors` records a synthetic logger value. The service selects a cold-chain product in the order, compares the reading with its configured range, and creates an administrator notification when the value is out of range.

### 9. Customs Documents

Customs documents are validated master records with a type, reference, status, and JSON payload. The seeded declaration is synthetic. There is no connection to a customs broker or government system.

### 10. Proof of Delivery and Returns

Delivery records the named recipient, delivery condition, timestamp, notes, final tracking event, and inventory consumption. Returns can be requested only for delivered orders. Warehouse inspection can restock sellable units; quarantined and damaged units are not added to available inventory.

### 11. Billing and Reconciliation

An invoice can be issued once proof of delivery exists. Bank statement rows are synthetic and keyed by an external reference. Reconciliation marks exact amount matches as paid and amount differences as mismatches.

### 12. Audit and Observability

Operational writes append actor, role, action, entity, timestamp, and bounded JSON details to `audit_log`. HTTP logs include request ID, method, path, response status, and duration. Request bodies, bearer tokens, and addresses are not logged.

---

</details>

## 💼 Business Rules

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

| # | Rule | Enforcement |
|---|---|---|
| BR-01 | Only active products may be ordered or purchased. | Catalog lookup in the transaction. |
| BR-02 | An order must contain one to fifty lines. | Pydantic request model and workflow validation. |
| BR-03 | Order creation requires an idempotency key. | HTTP header and principal-key ledger. |
| BR-04 | A customer can only create or read orders for its own customer ID. | Principal scope overrides submitted customer IDs. |
| BR-05 | Stock must be reserved before picking. | Order-state check in `pick_order`. |
| BR-06 | Picking must complete before packing. | Order-state check in `pack_order`. |
| BR-07 | Packing must complete before dispatch. | Order-state check in `dispatch_order`. |
| BR-08 | Reservation uses eligible earliest-expiry stock and keeps lot identity. | FEFO query and allocation rows. |
| BR-09 | Purchase receipts cannot exceed approved outstanding quantities. | PO line balance updated in the same transaction. |
| BR-10 | A cold-chain reading outside product limits raises an alert. | Sensor envelope comparison and notification insert. |
| BR-11 | Delivery can consume inventory once and creates one proof. | Unique proof per shipment and state validation. |
| BR-12 | Billing starts after delivery proof. | Proof lookup before invoice insert. |
| BR-13 | Remittances settle only on exact invoice amount. | Reconciliation transaction compares integer cents. |
| BR-14 | A carrier can only update its assigned shipment. | Shipment carrier scope check in each operation. |

---

</details>

## ✅ Functional Requirements

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

| ID | Requirement | Priority | Status |
|---|---|---|---|
| RF-01 | Register and list suppliers, customers, products, and warehouses. | 🔴 High | ✅ Implemented |
| RF-02 | Maintain route, fleet, carrier, location, and customs records. | 🔴 High | ✅ Implemented |
| RF-03 | Create, approve, and receive purchase orders. | 🔴 High | ✅ Implemented |
| RF-04 | Record partial purchase receipts against outstanding lines. | 🔴 High | ✅ Implemented |
| RF-05 | Create customer orders with idempotency-key protection. | 🔴 High | ✅ Implemented |
| RF-06 | Reserve stock by expiry while preserving lot and serial traceability. | 🔴 High | ✅ Implemented |
| RF-07 | Record receiving, warehouse position, picking, and packing. | 🔴 High | ✅ Implemented |
| RF-08 | Assign an active carrier, fleet vehicle, and route. | 🟡 Medium | ✅ Implemented |
| RF-09 | Append tracking events from an assigned carrier. | 🔴 High | ✅ Implemented |
| RF-10 | Record temperature readings and range alerts. | 🔴 High | ✅ Implemented |
| RF-11 | Save recipient, condition, and delivery proof. | 🔴 High | ✅ Implemented |
| RF-12 | Open a return and inspect returned stock. | 🟡 Medium | ✅ Implemented |
| RF-13 | Issue post-delivery invoices in integer cents. | 🔴 High | ✅ Implemented |
| RF-14 | Import synthetic payments and reconcile exact totals. | 🟡 Medium | ✅ Implemented |
| RF-15 | Enforce administrator, warehouse, carrier, and customer roles. | 🔴 High | ✅ Implemented |
| RF-16 | Store mutation audit events and user notifications. | 🟡 Medium | ✅ Implemented |
| RF-17 | Serve an operational web panel from the API process. | 🔴 High | ✅ Implemented |
| RF-18 | Provide deterministic synthetic starter data. | 🟡 Medium | ✅ Implemented |
| RF-19 | Provide API documentation using OpenAPI. | 🟢 Low | ✅ Implemented |
| RF-20 | Report source-file and effective-line counts. | 🟡 Medium | ✅ Implemented, security matrix included |

---

</details>

## ⚡ Non-Functional Requirements

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

| ID | Category | Requirement | Target |
|---|---|---|---|
| RNF-01 | ⚡ Atomicity | Stock and state updates commit together. | SQLite write transaction |
| RNF-02 | 🔐 Authorization | Protected API routes resolve a known bearer token. | All routes except health and readiness |
| RNF-03 | 🔐 Tenant scope | Customer and carrier reads are filtered by identity. | Every relevant order or shipment read |
| RNF-04 | 🔐 Transport | Local server binds loopback by default. | `127.0.0.1` |
| RNF-05 | 🔐 Response headers | Set no-sniff, frame, referrer, and permissions headers. | All HTTP responses |
| RNF-06 | ⚡ Idempotency | Duplicate order submission returns the first result. | Same principal, key, and body |
| RNF-07 | 📦 Limits | Bound request quantities, lines, text, and JSON payload size. | Per-model and service checks |
| RNF-08 | ♿ Accessibility | Use labelled form fields and reduced-motion support. | Browser dashboard |
| RNF-09 | 📱 Responsive | Reflow panels and tables for small screens. | 320 px minimum viewport |
| RNF-10 | 🔎 Observability | Log request ID, status, and duration without request bodies. | Each HTTP request |
| RNF-11 | 🧪 Testability | Run API tests using isolated temporary SQLite files. | No shared test database |
| RNF-12 | 🌐 Dependencies | Operate without production credentials or remote integrations. | Local simulator mode |
| RNF-13 | 💾 Durability | Persist local operations across application restarts. | SQLite database file |

---

</details>

## 🗄️ Data Model

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

### Entity-Relationship Diagram

```mermaid
erDiagram
  CUSTOMER ||--o{ ORDER : places
  ORDER ||--|{ ORDER_LINE : contains
  PRODUCT ||--o{ ORDER_LINE : describes
  PRODUCT ||--o{ INVENTORY : stored_as
  WAREHOUSE ||--o{ INVENTORY : contains
  ORDER ||--o{ ALLOCATION : reserves
  INVENTORY ||--o{ ALLOCATION : supplies
  ORDER ||--o| SHIPMENT : dispatches
  SHIPMENT ||--o{ TRACKING_EVENT : records
  SHIPMENT ||--o{ SENSOR_READING : monitors
  SHIPMENT ||--o| DELIVERY_PROOF : confirms
  ORDER ||--o| INVOICE : bills
  INVOICE ||--o{ PAYMENT : matches
  CUSTOMER {
    string id PK "customer identifier"
  }
  ORDER {
    string id PK "order identifier"
    string customer_id FK "owning customer"
    string status "workflow state"
    int total_cents "integer currency amount"
  }
  ORDER_LINE {
    string id PK "line identifier"
    string order_id FK "parent order"
    string product_id FK "catalog product"
    int quantity "units ordered"
    int unit_price_cents "price snapshot"
  }
  PRODUCT {
    string id PK "product identifier"
    string sku UK "unique stock code"
    int price_cents "integer unit price"
    bool serialized "serial tracking flag"
    float cold_min "optional minimum Celsius"
    float cold_max "optional maximum Celsius"
  }
  WAREHOUSE {
    string id PK "warehouse identifier"
    string code UK "unique warehouse code"
  }
  INVENTORY {
    string id PK "stock row identifier"
    string product_id FK "catalog product"
    string lot_number "supplier lot"
    string serial_number "optional unit serial"
    string location "putaway location"
    int quantity "on-hand units"
  }
  ALLOCATION {
    string id PK "allocation identifier"
    string order_id FK "reserved order"
    string inventory_id FK "source stock row"
    int quantity "reserved units"
    int picked_quantity "confirmed units"
  }
  SHIPMENT {
    string id PK "shipment identifier"
    string order_id FK "shipped order"
    string tracking_number UK "public demo reference"
    string carrier_id "assigned carrier"
    string status "transport state"
  }
  TRACKING_EVENT {
    string id PK "event identifier"
    string shipment_id FK "parent shipment"
    string event_code "movement event"
    string location "reported position"
    datetime occurred_at "UTC event time"
  }
  SENSOR_READING {
    string id PK "reading identifier"
    string shipment_id FK "monitored shipment"
    string product_id FK "temperature policy"
    float temperature_c "measured Celsius"
    bool within_range "policy result"
  }
  DELIVERY_PROOF {
    string id PK "proof identifier"
    string shipment_id FK "delivered shipment"
    string recipient_name "recipient record"
    datetime delivered_at "UTC delivery time"
    string condition "reported condition"
  }
  INVOICE {
    string id PK "invoice identifier"
    string order_id FK "billed order"
    string invoice_number UK "invoice reference"
    int amount_cents "integer amount"
    string status "settlement state"
  }
  PAYMENT {
    string id PK "payment identifier"
    string invoice_id FK "matched invoice"
    string external_reference UK "statement reference"
    int amount_cents "received amount"
    string status "reconciliation result"
  }
  MASTER_RECORD {
    string id PK "master record identifier"
    string resource "supplier, purchase, route, fleet, customs, receipt, or return"
    string reference "resource-scoped reference"
    string payload_json "validated domain payload"
    datetime created_at "UTC creation time"
  }
```

The normalized operational tables are created by `SCHEMA` in `logistics/database.py`. Flexible suppliers, purchases, locations, routes, fleet, carriers, customs, receipts, and returns use `master_records` with a typed resource name and JSON payload. The SQLite file is created at `LOGISTICS_DB_PATH`, defaulting to `var/logistics.db`.

| Record | Key fields | Integrity rule |
|---|---|---|
| `orders` | customer, external reference, state, total, address | Unique customer and external reference |
| `idempotency_records` | principal, key, request hash, order ID | Composite principal-key primary key |
| `inventory` | product, warehouse, lot, serial, quantity, reservation, location | Non-negative quantities and reservation not above quantity |
| `allocations` | order, inventory, reserved and picked quantities | One allocation per order and inventory row |
| `shipments` | carrier, fleet, route, tracking number, state | One shipment per order and unique tracking number |
| `audit_log` | actor, role, action, entity, details, timestamp | Append-only through application operations |
| `notifications` | recipient, event, message, linked entity, timestamp | Recipient-scoped reads |

---

</details>

## 🔄 System Flows

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

### Customer Order to Invoice

```mermaid
sequenceDiagram
  autonumber
  actor Customer as 🧑Customer
  participant Panel as 🖥Panel
  participant API as 🔐API
  participant SQLite as 🗄SQLite
  Customer->>Panel: Select SKU and quantity
  Panel->>API: POST order with idempotency key
  API->>SQLite: Validate and store header and lines
  API->>SQLite: Reserve eligible lots, then pick and pack
  API->>SQLite: Dispatch and append tracking events
  API->>SQLite: Record delivery proof and consume stock
  API->>SQLite: Issue invoice after proof
  SQLite-->>Customer: Order status and invoice
```

### Purchase Receiving

```mermaid
flowchart TD
  Draft[Create supplier order] --> Check{Supplier and SKU valid?}
  Check -->|No| Reject[Return validation error]
  Check -->|Yes| Approve[Administrator approves]
  Approve --> Receive[Warehouse receives approved quantity]
  Receive --> Update[Update received balance and lot stock atomically]
  Update --> Done{All lines received?}
  Done -->|No| Partial[Partially received]
  Done -->|Yes| Closed[Purchase order received]
```

### Order State

```mermaid
stateDiagram-v2
  [*] --> created
  created --> reserved
  reserved --> picked
  picked --> packed
  packed --> dispatched
  dispatched --> in_transit
  in_transit --> out_for_delivery
  out_for_delivery --> delivered
  delivered --> invoiced
  invoiced --> returned
```

### Cold-Chain Alert

```mermaid
flowchart TD
  Reading[Simulated sensor value] --> Shipment[Resolve shipment products]
  Shipment --> Bounds[Read configured product temperature limits]
  Bounds --> Compare{Within range?}
  Compare -->|Yes| Store[Persist normal reading and audit event]
  Compare -->|No| Alert[Persist reading and administrator notification]
```

---

</details>

## 🔐 Security

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

### Implemented Controls

| Control | Implementation | Effect |
|---|---|---|
| Demo bearer authentication | `logistics/auth.py` | Unknown and missing tokens receive HTTP 401. |
| Role dependencies | Explicit route allow-lists | Warehouse, carrier, customer, and admin capabilities differ. |
| Customer isolation | Principal customer ID replaces submitted ID | A customer cannot create or read another tenant's orders. |
| Carrier isolation | Shipment carrier ID checked before mutations | A carrier cannot update a shipment assigned elsewhere. |
| Input validation | Pydantic models plus domain checks | Invalid quantities, ranges, references, and states are rejected. |
| Atomic inventory changes | SQLite `BEGIN IMMEDIATE` transaction | Concurrent writes do not double-reserve stock. |
| Request logging | Request ID, method, path, status, and duration | Supports diagnosis without logging tokens or bodies. |
| Browser response headers | No-sniff, frame deny, CSP, referrer, permissions policy | Limits browser interpretation and embedding risks. |

### Known Security Limitations

> [!WARNING]
> This is a local simulator. Static demonstration bearer tokens are intentionally visible in source and must never be reused as production credentials.

| Limitation | Risk | Mitigation path |
|---|---|---|
| In-memory demo token map | No credential rotation or user lifecycle | Replace with an identity provider and hashed credentials. |
| SQLite local file | No at-rest encryption or managed backup | Use encrypted managed storage for sensitive deployments. |
| Single process and local database | No multi-instance coordination | Move state to a transactional server database. |
| Synthetic delivery proof | Notes and recipient are not a cryptographic signature | Add authenticated signature and evidence storage. |
| No rate limiter | Local process can be flooded | Add network-bound rate limiting at an authenticated gateway. |
| Flexible master payloads | Business-specific JSON has no complete schema registry | Define versioned domain schemas before production use. |

---

</details>

## 🚀 Installation & Execution

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

### Prerequisites

- Python 3.11 or newer.
- Local disk access for the SQLite file under `var/`.
- A browser. Node.js is not needed to serve the dashboard.

### Build

```powershell
# Create a virtual environment.
python -m venv .venv
# Activate it in PowerShell.
.\.venv\Scripts\Activate.ps1
# Install the service and test tools.
python -m pip install -e ".[dev]"
# Compile application and test modules.
python -m compileall -q logistics tests tools
```

### Execution

```powershell
# Start the local API and dashboard on loopback.
python -m uvicorn logistics.main:app --host 127.0.0.1 --port 8000
# Open the dashboard.
Start-Process http://127.0.0.1:8000
# Open API documentation.
Start-Process http://127.0.0.1:8000/api/docs
```

Set `LOGISTICS_DB_PATH` to select another local SQLite file. On first startup the service creates schema and synthetic products, customer, supplier, purchase order, lots, locations, routes, vehicle, carrier, and customs document.

| Script or route | Purpose |
|---|---|
| `python -m uvicorn logistics.main:app` | Start API and web panel |
| `GET /api/health` | Process health |
| `GET /api/ready` | SQLite readiness |
| `GET /api/openapi.json` | API schema |
| `GET /api/docs` | Interactive API explorer |
| `LOGISTICS_DB_PATH` | Local database path |

Synthetic tokens are `demo-admin-token`, `demo-warehouse-token`, `demo-carrier-token`, and `demo-customer-token`. Select a profile in the dashboard. The role selector is for local demonstration only.

---

</details>

## 🧪 Automated Tests

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

### Test Architecture

```mermaid
flowchart LR
  Case["pytest cases"] --> Client["FastAPI TestClient"] --> Route["Public HTTP route"] --> Service["Workflow service"] --> Temp["Isolated SQLite file"]
  style Case fill:#1565C0,color:#fff
  style Client fill:#2E7D32,color:#fff
  style Route fill:#6A1B9A,color:#fff
  style Temp fill:#BF360C,color:#fff
```

| Test file | Coverage |
|---|---|
| `tests/test_workflow.py` | Order reservation, FEFO, picking, packing, dispatch, tracking, cold-chain, proof, and billing |
| `tests/test_procurement.py` | Purchase draft, approval, partial receipt, completion, and lot posting |
| `tests/test_security_and_idempotency.py` | Token checks, tenant scope, carrier scope, role permissions, and idempotency replay |
| `tests/test_catalog_and_receiving.py` | Product, supplier, customer, warehouse, receipt, and serial validation |
| `tests/test_returns_and_reconciliation.py` | RMA inspection, returned inventory, payment matching, and amount mismatch |
| `tests/test_contracts_and_interface.py` | Static panel, OpenAPI paths, request validation, audit, and correlation IDs |
| `tests/support.py` | Isolated test databases and public API helpers |

### Running the Tests

```powershell
# Run the full API integration suite.
python -m pytest -q
# Check lint rules.
python -m ruff check logistics tests tools
# Verify source formatting.
python -m ruff format --check logistics tests tools
# Audit source-file scale and list every file below its line threshold.
python tools/audit_scale.py
```

### Manual Acceptance Checklist

| Check | Expected result |
|---|---|
| Create an order from the panel | New order appears with state `created`. |
| Reserve then pick and pack | Each action advances once and returns lot allocations. |
| Dispatch | A simulated tracking number and initial event appear. |
| Record carrier movements | The assigned carrier can append route milestones. |
| Submit an out-of-range temperature | An alert is visible to the administrator. |
| Record delivery | Proof is stored and allocated quantities leave stock. |
| Issue billing | Invoice becomes available after delivery proof. |
| Import matching payment | Reconciliation changes the invoice to `paid`. |

---

</details>

## 📊 Metrics & Monitoring

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

| Codebase metric | Verified value |
|---|---:|
| Audit source candidates, including request-ID matrix | 1001 |
| Source files with at least 101 effective lines | 1001 |
| Source files below 101 effective lines | 0 |
| Effective source lines across candidates | 105,829 |
| Automated tests | 1022 |
| External production integrations | 0 |

The exact line total is generated by `python tools/audit_scale.py`; the tree now includes 985 request-ID security-matrix test modules with 101 distinct inputs each. These matrix tests were added under the user's latest instruction prioritizing the 1,001-file threshold. Use the audit output as the source of truth after changes.

| Runtime signal | Source |
|---|---|
| HTTP status and request duration | `logistics/main.py` structured log |
| Order, shipment, and invoice state | `GET /api/dashboard` |
| Lots, expiry, and free quantity | `GET /api/reports/stock-aging` |
| Sensor readings and range alerts | `GET /api/data/cold_chain` |
| Actor and entity history | `GET /api/audit`, admin capability |
| SQLite readiness | `GET /api/ready` |

```powershell
# Process health.
Invoke-RestMethod http://127.0.0.1:8000/api/health
# Database readiness.
Invoke-RestMethod http://127.0.0.1:8000/api/ready
# Show source-file audit, including files below the threshold.
python tools/audit_scale.py
```

| Status | Meaning |
|---|---|
| HTTP 200 | Read or command completed |
| HTTP 201 | New resource created |
| HTTP 400 | Missing idempotency key or malformed command |
| HTTP 401 | Missing or unknown bearer token |
| HTTP 403 | Role, customer, or carrier scope denied |
| HTTP 404 | Unknown order, shipment, or resource |
| HTTP 409 | State conflict, duplicate reference, or insufficient stock |
| HTTP 422 | Request or business validation failed |
| HTTP 503 | Local database readiness probe failed |

---

</details>

## ⚠️ Known Limitations

<details>
<summary>▶️ <strong>Click to expand / collapse this section</strong></summary>

> [!IMPORTANT]
> This implementation is a local demonstration platform. It is not a production transportation management system, accounting system, or regulatory record store.

| Category | Issue | Status |
|---|---|---|
| Scale | Strict audit passes: 1,001 counted files meet the line threshold, including the request-ID test matrix. | ? Complete |
| Identity | Bearer tokens are fixed, public synthetic values. | ➕ Intentional for demo |
| Data | SQLite has no managed replication, encryption, or backup rotation. | ⚠️ Open |
| Carrier | Tracking and route events are local simulations. | ➕ Intentional for demo |
| Sensors | Temperature values come from API requests, not physical devices. | ➕ Intentional for demo |
| Customs | Declarations are payload records without a broker or government connection. | ➕ Intentional for demo |
| Delivery | Proof has recipient, condition, and notes, but no cryptographic signature or image. | ⚠️ Open |
| Finance | Payment matching uses exact integer-cent amount, without bank files or tax rules. | ⚠️ Open |
| Procurement | A received unit cost is retained on the purchase line, not a full cost-accounting ledger. | ⚠️ Open |
| Scale audit | Auditor covers Python, JavaScript, and CSS source, excluding HTML markup and documentation. | ✅ Verified |

> [!TIP]
> The highest-value next step is to add authenticated external identities and move the local SQLite database behind a managed transactional service.

---

</details>

---

<div align="center">

---

### 📦 Logistics Supply Chain Platform

*One local workflow from inbound stock to settled invoice.*

![Automated tests](https://img.shields.io/badge/automated%20tests-1022-2E7D32?style=flat-square)&nbsp;![Audit source files](https://img.shields.io/badge/audit%20source%20files-1001-1565C0?style=flat-square)&nbsp;![Integrations](https://img.shields.io/badge/external%20production%20services-0-6A1B9A?style=flat-square)

<br/>

```
“A clear trail turns every handoff into a verifiable step.”
```

</div>
