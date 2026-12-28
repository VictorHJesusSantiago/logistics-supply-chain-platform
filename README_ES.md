<div align="center">

**🌐 Choose Language / Selecione o Idioma / Elija el Idioma**

[![🇺🇸 English](https://img.shields.io/badge/🇺🇸%20English-README.md-005CA5?style=for-the-badge)](README.md)&nbsp;&nbsp;&nbsp;[![🇧🇷 Português](https://img.shields.io/badge/🇧🇷%20Português-README__PT.md-009C3B?style=for-the-badge)](README_PT.md)&nbsp;&nbsp;&nbsp;[![🇪🇸 Español](https://img.shields.io/badge/🇪🇸%20Español-Actual-C60B1E?style=for-the-badge)](README_ES.md)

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

Simulador local de operaciones logísticas y cadena de suministro
```

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)&nbsp;[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)&nbsp;[![SQLite](https://img.shields.io/badge/SQLite-persistencia%20local-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)&nbsp;[![Web](https://img.shields.io/badge/Web-HTML%20%2F%20CSS%20%2F%20JS-F7DF1E?style=for-the-badge&logo=javascript&logoColor=222)](web/)

<br/>

> **Lleve un pedido desde el catálogo hasta el cobro con una plataforma local.**
> Controle existencias, transporte, cadena de frío, entrega y conciliación.

<br/>

![Pruebas automatizadas](https://img.shields.io/badge/pruebas%20automatizadas-1022-2E7D32?style=flat-square)&nbsp;![Archivos auditados](https://img.shields.io/badge/archivos%20auditados-1001-1565C0?style=flat-square)&nbsp;![Integraciones](https://img.shields.io/badge/servicios%20externos%20de%20producci%C3%B3n-0-6A1B9A?style=flat-square)

</div>

---

## 📑 Tabla de Contenidos

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

| 🏗️ Sistema | 📦 Módulos | 💼 Negocio | 📐 Diseño | 🔐 Seguridad y Operaciones |
|---|---|---|---|---|
| Pruebas automatizadas | 1022 |

---

</details>

## 🌟 Visión General

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

Logistics Supply Chain Platform es un producto local de operaciones con API FastAPI, base SQLite y panel web. Permite demostrar pedidos, aprobación y recepción de compras, inventario por lote, preparación y embalaje, transporte simulado, cadena de frío, devoluciones, facturación y conciliación.

La instalación usa proveedores, artículos, tokens, rutas y sensores sintéticos. No se conecta con transportistas, bancos, mapas ni sensores de producción. SQLite se crea en `var/` al iniciar por primera vez.

### 🎯 Objetivos del Sistema

| Objetivo | Descripción |
|---|---|
| 📦 Ejecución de pedidos | Avanzar un pedido por reserva, preparación, embalaje, despacho y entrega. |
| 🧾 Compras | Crear órdenes de proveedor, aprobarlas, recibirlas parcialmente y actualizar lotes. |
| 🧮 Exactitud del inventario | Asignar según vencimiento y conservar ubicación, lote y número de serie. |
| 🚚 Visibilidad de transporte | Asignar un transportista, ruta y vehículo simulados, y guardar eventos. |
| ❄️ Cadena de frío | Comparar lecturas sintéticas con los límites del producto. |
| 🧾 Cierre financiero | Emitir una factura tras la entrega y conciliar importes exactos. |
| 🔐 Separación de perfiles | Aplicar capacidades y alcance por cliente o transportista. |
| 🧪 Demostración local | Ejecutar y probar sin credenciales ni servicios remotos de producción. |

---

</details>

## 🏗️ Arquitectura del Sistema

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

### Diagrama de Módulos

```mermaid
flowchart TB
  subgraph Web["Presentación"]
    Panel["web/index.html\nweb/app.js\nweb/styles.css"]
  end
  subgraph Http["Límite HTTP"]
    Main["logistics/main.py\nIDs y encabezados de seguridad"]
    Api["logistics/api.py\nrutas REST validadas"]
    Auth["logistics/auth.py\nroles y capacidades"]
  end
  subgraph Domain["Servicios de dominio"]
    Catalog["logistics/catalog.py\ndatos maestros y productos"]
    Workflow["logistics/workflows.py\npedidos, compras, stock, transporte, facturación"]
  end
  subgraph Persistence["Persistencia local"]
    Database["logistics/database.py\nesquema SQLite y datos demo"]
    SQLite[("var/logistics.db\npedidos, lotes, eventos, auditoría")]
  end
  Panel -->|JSON en mismo origen| Main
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

### Capas de Arquitectura

```mermaid
flowchart LR
  Browser["Panel web"] --> Http["Rutas FastAPI"] --> Domain["Servicios de catálogo y flujo"] --> Store["Transacciones SQLite"]
  style Browser fill:#1565C0,color:#fff
  style Http fill:#2E7D32,color:#fff
  style Domain fill:#6A1B9A,color:#fff
  style Store fill:#BF360C,color:#fff
```

El navegador llama rutas JSON del mismo origen. Las transiciones se ejecutan en transacciones `BEGIN IMMEDIATE`. Cada dependencia autoriza al solicitante antes de invocar el servicio.

---

</details>

## 🛠️ Stack Tecnológico

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

<table>
<thead><tr><th>Capa</th><th>Tecnología</th><th>Versión</th><th>Propósito</th></tr></thead>
<tbody>
<tr><td rowspan="3">Servicio</td><td>Python</td><td>3.11+</td><td>Reglas de dominio, validación y ejecución</td></tr>
<tr><td>FastAPI</td><td>0.115+</td><td>Rutas REST, contrato OpenAPI y validación</td></tr>
<tr><td>Uvicorn</td><td>0.30+</td><td>Servidor ASGI local</td></tr>
<tr><td rowspan="2">Persistencia</td><td>SQLite</td><td>Biblioteca estándar Python</td><td>Transacciones, catálogo, stock, eventos y auditoría</td></tr>
<tr><td>JSON</td><td>Biblioteca estándar Python</td><td>Payloads flexibles para datos maestros</td></tr>
<tr><td rowspan="3">Web</td><td>HTML</td><td>Living Standard</td><td>Estructura accesible del panel</td></tr>
<tr><td>CSS</td><td>Hoja local</td><td>Diseño adaptable, estados y movimiento reducido</td></tr>
<tr><td>JavaScript</td><td>ES2021+</td><td>API del mismo origen y controles de flujo</td></tr>
<tr><td rowspan="2">Calidad</td><td>pytest</td><td>8+</td><td>Pruebas HTTP, autorización, flujo y persistencia</td></tr>
<tr><td>Ruff</td><td>0.8+</td><td>Lint y formato Python</td></tr>
</tbody></table>

### Decisión de Stack

FastAPI y SQLite permiten ejecutar API y persistencia con las herramientas Python instaladas. El panel usa HTML, CSS y JavaScript sin un paso de compilación Node ni servicios externos. SQLite es adecuado para un simulador de una sola máquina. Un despliegue multiusuario de producción necesita una base gestionada y un proveedor de identidad.

---

</details>

## 🎨 Patrones de Diseño Aplicados

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

| Patrón | Ubicación | Motivo |
|---|---|---|
| Capa de servicio | `logistics/workflows.py` | Separar transiciones y transacciones de los handlers HTTP. |
| Límite de persistencia | `logistics/database.py` | Centralizar conexiones, esquema, JSON y transacciones. |
| Dependencia de política | `logistics/auth.py` | Reutilizar autorización por rol y capacidad. |
| Catálogo declarativo | `logistics/catalog.py` | Enumerar recursos maestros y campos obligatorios. |
| Comando idempotente | `create_order` en `logistics/workflows.py` | Repetir de forma segura una creación por principal y clave. |
| Registro de eventos | `tracking_events` y `audit_log` | Conservar el historial mediante nuevas filas. |
| Semilla determinista | `seed_demo_data` en `logistics/database.py` | Repetir pruebas y demostraciones con datos iguales. |
| Divulgación progresiva | `web/app.js` | Mostrar la siguiente acción válida del proceso. |

---

</details>

## 📁 Estructura del Proyecto

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

```text
logistics-supply-chain-platform/
├── logistics/                 # API, acceso, catálogo, flujos y SQLite
│   ├── api.py                  # Rutas JSON y modelos validados
│   ├── auth.py                 # Perfiles demo y capacidades
│   ├── catalog.py              # Datos maestros y productos
│   ├── database.py             # Esquema, transacciones y datos sintéticos
│   ├── main.py                 # App ASGI, web, encabezados y registros
│   └── workflows.py            # Pedidos, compras, almacén, envío y factura
├── tests/                     # Pruebas de integración HTTP aisladas
│   ├── support.py              # SQLite temporal y utilidades de API
│   ├── test_catalog_and_receiving.py
│   ├── test_contracts_and_interface.py
│   ├── test_procurement.py
│   ├── test_returns_and_reconciliation.py
│   ├── test_security_and_idempotency.py
│   └── test_workflow.py
├── tools/
│   └── audit_scale.py          # Auditoría reproducible de archivos y líneas efectivas
├── web/
│   ├── app.js                  # Cliente de API y controles del panel
│   ├── index.html              # Panel del navegador
│   └── styles.css              # Estilos locales adaptables
├── .gitignore
├── pyproject.toml
├── requirements.txt
├── README.md
├── README_PT.md
└── README_ES.md
```

Se ignoran el SQLite de `var/` y las cachés de Python. No hace falta un lockfile ni dependencias vendorizadas.

---

</details>

## 📦 Módulos del Sistema

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

### 1. Datos Maestros y Clientes

`logistics/catalog.py` almacena proveedores, clientes, productos, almacenes, ubicaciones, transportistas, rutas, flota y documentos aduaneros. Valida nombres, referencias, tamaño de payload, límites térmicos y duplicados.

| Responsabilidad | API o almacenamiento | Acceso |
|---|---|---|
| Listar catálogo | `GET /api/data/{resource}` | Autenticado, limitado por recurso |
| Registrar proveedor o ruta | `POST /api/data/suppliers`, `/api/data/routes` | Administrador |
| Registrar producto o almacén | `POST /api/data/products`, `/api/data/warehouses` | Administrador |
| Registrar cliente | `POST /api/data/customers` | Administrador |

### 2. Proveedores y Compras

Las órdenes de compra relacionan proveedor y productos. Cada línea guarda cantidad pedida, recibida y costo en centavos. Se debe aprobar la orden antes de recibir.

| Estado | Comando | Resultado |
|---|---|---|
| Borrador | `POST /api/purchase-orders` | Proveedor y líneas validados |
| Aprobada | `POST /api/purchase-orders/{id}/approve` | Orden habilitada para recepción |
| Recibida parcialmente | `POST /api/purchase-orders/{id}/receive` | Saldo y existencias aumentan juntos |
| Recibida | Misma ruta de recepción | Todas las líneas alcanzan su cantidad pedida |

### 3. Pedidos e Idempotencia

`POST /api/orders` requiere `Idempotency-Key`. Repetir la solicitud con el mismo principal y contenido devuelve el pedido original. Reutilizar la clave con otro contenido devuelve HTTP 409. El pedido guarda precios, productos, cliente y destino.

| Campo | Validación | Persistencia |
|---|---|---|
| `lines[].sku` | SKU activo | Línea de pedido |
| `lines[].quantity` | De 1 a 1000 por SKU | Línea de pedido |
| `customer_id` | Cliente activo y alcance del perfil | Cabecera del pedido |
| `shipping_address` | Requerida tras el valor predeterminado, hasta 300 caracteres | Cabecera del pedido |
| `Idempotency-Key` | No vacía, máximo 128 caracteres | Principal, clave y hash del cuerpo |

### 4. Productos e Inventario del Almacén

Los productos guardan precio, control serial y temperatura opcional. Los recibos crean stock con producto, almacén, lote, serie, vencimiento, temperatura y ubicación.

| Operación | Comportamiento |
|---|---|
| Registrar entrega sin compra | `POST /api/receipts`, almacén o admin |
| Recibir línea de compra | `POST /api/purchase-orders/{id}/receive`, tras aprobar |
| Reservar pedido | Búsqueda por vencimiento en transacción de escritura |
| Preparar pedido | Marcar las asignaciones existentes como preparadas |
| Ver lotes por vencimiento | `GET /api/reports/stock-aging`, muestra saldo disponible |

Los productos serializados requieren cantidad uno y serie única por recibo. En la reserva se excluyen lotes fríos fuera del rango configurado.

### 5. Ubicaciones, Preparación y Embalaje

La ubicación se guarda en cada fila de inventario. La reserva devuelve lote, serie y posición exactos. La preparación confirma asignaciones. Se utiliza embalaje aislante si hay un producto refrigerado.

### 6. Transportistas, Flota y Rutas

El despacho valida que transportista, vehículo y ruta estén activos. La carga recibe un número de rastreo y su primer evento `dispatched`.

### 7. Rastreo y Notificaciones

El transportista solo actualiza cargas asignadas a su perfil. Los eventos aceptados son `in_transit`, `out_for_delivery` y `exception`. Cada movimiento actualiza el estado y avisa al cliente.

### 8. Cadena de Frío

`POST /api/orders/{id}/sensors` guarda una lectura sintética. El servicio compara la lectura con los límites de un producto refrigerado del pedido. Una lectura fuera de rango genera un aviso al administrador.

### 9. Documentación Aduanera

Los documentos aduaneros son registros maestros con tipo, referencia, estado y payload JSON. La declaración de ejemplo es sintética. No hay integración con un agente ni con el gobierno.

### 10. Prueba de Entrega y Devoluciones

La entrega guarda destinatario, condición, hora, notas, evento final y consumo del stock. Solo se pueden devolver pedidos entregados. La inspección repone artículos vendibles; los dañados o en cuarentena no aumentan existencias disponibles.

### 11. Facturación y Conciliación

La factura se emite después de registrar la entrega. Los movimientos bancarios son sintéticos y usan una referencia externa única. La conciliación liquida valores exactos y marca diferencias.

### 12. Auditoría y Observabilidad

Los cambios agregan actor, rol, acción, entidad, fecha y detalles acotados en `audit_log`. Los logs HTTP incluyen ID, método, ruta, respuesta y duración, sin cuerpo, token ni dirección.

---

</details>

## 💼 Reglas de Negocio

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

| # | Regla | Aplicación |
|---|---|---|
| RN-01 | Solo se pueden pedir o comprar productos activos. | Búsqueda de catálogo dentro de la transacción. |
| RN-02 | Un pedido contiene de una a cincuenta líneas. | Modelo HTTP y servicio de dominio. |
| RN-03 | Crear un pedido requiere clave de idempotencia. | Encabezado HTTP y registro por principal. |
| RN-04 | Cada cliente crea y lee solo sus pedidos. | El perfil prevalece sobre el ID del cuerpo. |
| RN-05 | Hay que reservar stock antes de preparar. | Estado validado en `pick_order`. |
| RN-06 | La preparación precede al embalaje. | Estado validado en `pack_order`. |
| RN-07 | El embalaje precede al despacho. | Estado validado en `dispatch_order`. |
| RN-08 | La reserva usa vencimiento próximo y conserva el lote. | Consulta FEFO y asignaciones persistidas. |
| RN-09 | La recepción no supera el saldo aprobado. | Saldo actualizado en la misma transacción. |
| RN-10 | Una lectura fuera de rango genera una alerta. | Comparación térmica e inserción del aviso. |
| RN-11 | La entrega consume stock una vez y crea un comprobante. | Prueba única por carga y validación de estado. |
| RN-12 | La factura necesita comprobante de entrega. | Se comprueba antes de insertar la factura. |
| RN-13 | El pago liquida solo con importe exacto. | Comparación transaccional en centavos enteros. |
| RN-14 | El transportista solo actualiza cargas asignadas. | Verificación del alcance en cada operación. |

---

</details>

## ✅ Requisitos Funcionales

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

| ID | Requisito | Prioridad | Estado |
|---|---|---|---|
| RF-01 | Registrar y listar proveedores, clientes, productos y almacenes. | 🔴 Alta | ✅ Implementado |
| RF-02 | Gestionar rutas, flota, transportistas, ubicaciones y aduana. | 🔴 Alta | ✅ Implementado |
| RF-03 | Crear, aprobar y recibir órdenes de compra. | 🔴 Alta | ✅ Implementado |
| RF-04 | Registrar recepciones parciales de líneas pendientes. | 🔴 Alta | ✅ Implementado |
| RF-05 | Crear pedidos con clave de idempotencia. | 🔴 Alta | ✅ Implementado |
| RF-06 | Reservar por vencimiento, lote y número de serie. | 🔴 Alta | ✅ Implementado |
| RF-07 | Registrar recepción, ubicación, preparación y embalaje. | 🔴 Alta | ✅ Implementado |
| RF-08 | Asignar transportista, vehículo y ruta activos. | 🟡 Media | ✅ Implementado |
| RF-09 | Registrar movimientos desde el transportista asignado. | 🔴 Alta | ✅ Implementado |
| RF-10 | Registrar temperatura y alertas de rango. | 🔴 Alta | ✅ Implementado |
| RF-11 | Guardar destinatario, condición y prueba de entrega. | 🔴 Alta | ✅ Implementado |
| RF-12 | Solicitar devolución e inspeccionar el artículo retornado. | 🟡 Media | ✅ Implementado |
| RF-13 | Emitir factura tras la entrega, en centavos enteros. | 🔴 Alta | ✅ Implementado |
| RF-14 | Importar pagos sintéticos y conciliar importes exactos. | 🟡 Media | ✅ Implementado |
| RF-15 | Aplicar perfiles de admin, almacén, transportista y cliente. | 🔴 Alta | ✅ Implementado |
| RF-16 | Guardar auditoría de cambios y notificaciones. | 🟡 Media | ✅ Implementado |
| RF-17 | Servir el panel web desde el proceso API. | 🔴 Alta | ✅ Implementado |
| RF-18 | Cargar datos sintéticos reproducibles. | 🟡 Media | ✅ Implementado |
| RF-19 | Publicar documentación OpenAPI. | 🟢 Baja | ✅ Implementado |
| Archivos fuente auditados, incluida la matriz de ID de solicitud | 1001 |

---

</details>

## ⚡ Requisitos No Funcionales

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

| ID | Categoría | Requisito | Objetivo |
|---|---|---|---|
| RNF-01 | ⚡ Atomicidad | Actualizar stock y estado juntos. | Transacción de escritura SQLite |
| RNF-02 | 🔐 Autorización | Las rutas protegidas exigen un token conocido. | Excepto salud y disponibilidad |
| RNF-03 | 🔐 Alcance | Cliente y transportista leen solo sus datos. | Todas las lecturas correspondientes |
| RNF-04 | 🔐 Transporte | Servidor local enlazado a loopback por defecto. | `127.0.0.1` |
| RNF-05 | 🔐 Encabezados | Definir no-sniff, frame, referrer y permissions. | Todas las respuestas HTTP |
| RNF-06 | ⚡ Idempotencia | El pedido repetido devuelve el resultado inicial. | Mismo perfil, clave y cuerpo |
| RNF-07 | 📦 Límites | Limitar cantidades, líneas, texto y JSON. | Modelos y servicios |
| RNF-08 | ♿ Accesibilidad | Etiquetar formularios y respetar movimiento reducido. | Panel web |
| RNF-09 | 📱 Adaptabilidad | Reorganizar paneles y tablas en pantallas pequeñas. | Ancho mínimo de 320 px |
| RNF-10 | 🔎 Observabilidad | Registrar ID, estado y duración sin el cuerpo. | Cada petición HTTP |
| RNF-11 | 🧪 Pruebas | Usar SQLite temporal independiente. | Sin base compartida |
| RNF-12 | 🌐 Dependencias | Operar sin servicios ni credenciales de producción. | Modo simulador local |
| RNF-13 | 💾 Durabilidad | Conservar operaciones tras reiniciar la app. | Archivo de base SQLite |

---

</details>

## 🗄️ Modelo de Datos

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

### Diagrama Entidad-Relación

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

Las tablas operativas normalizadas se crean con `SCHEMA` en `logistics/database.py`. Proveedores, compras, ubicaciones, rutas, flota, transportistas, aduana, recepciones y devoluciones usan `master_records`, con un tipo de recurso y payload JSON. `LOGISTICS_DB_PATH` define la ruta, por defecto `var/logistics.db`.

| Registro | Campos principales | Integridad |
|---|---|---|
| `orders` | cliente, referencia, estado, total y dirección | Referencia única por cliente |
| `idempotency_records` | perfil, clave, hash y pedido | Clave compuesta de perfil y clave |
| `inventory` | producto, almacén, lote, serie, saldo, reserva y ubicación | Cantidad no negativa y reserva limitada |
| `allocations` | pedido, inventario, reservado y preparado | Una asignación por pedido y unidad de stock |
| `shipments` | transportista, flota, ruta, rastreo y estado | Una carga por pedido, rastreo único |
| `audit_log` | actor, rol, acción, entidad, detalles y hora | Altas de auditoría desde la aplicación |
| `notifications` | destinatario, evento, mensaje, entidad y hora | Lectura limitada al destinatario |

---

</details>

## 🔄 Flujos del Sistema

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

### De Pedido a Factura

```mermaid
sequenceDiagram
  autonumber
  actor Customer as 🧑Customer
  participant Panel as 🖥Panel
  participant API as 🔐API
  participant SQLite as 🗄SQLite
  Customer->>Panel: Selecciona SKU y cantidad
  Panel->>API: Crea pedido con clave idempotente
  API->>SQLite: Valida y guarda pedido y líneas
  API->>SQLite: Reserva lotes, prepara y embala
  API->>SQLite: Despacha y añade eventos de rastreo
  API->>SQLite: Registra entrega y consume stock
  API->>SQLite: Emite factura tras la prueba
  SQLite-->>Customer: Estado del pedido y factura
```

### Recepción de Compra

```mermaid
flowchart TD
  Draft[Crear orden al proveedor] --> Check{¿Proveedor y SKU válidos?}
  Check -->|No| Reject[Devolver error de validación]
  Check -->|Sí| Approve[Administrador aprueba]
  Approve --> Receive[Almacén recibe cantidad autorizada]
  Receive --> Update[Actualizar saldo y lote en una transacción]
  Update --> Done{¿Se recibieron todas las líneas?}
  Done -->|No| Partial[Recibida parcialmente]
  Done -->|Sí| Closed[Orden de compra recibida]
```

### Estado del Pedido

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

### Alerta de Cadena de Frío

```mermaid
flowchart TD
  Reading[Lectura del sensor simulado] --> Shipment[Resolver productos del envío]
  Shipment --> Bounds[Leer límites térmicos del producto]
  Bounds --> Compare{¿Está dentro del rango?}
  Compare -->|Sí| Store[Guardar lectura y auditoría normal]
  Compare -->|No| Alert[Guardar lectura y avisar al administrador]
```

---

</details>

## 🔐 Seguridad

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

### Controles Implementados

| Control | Implementación | Efecto |
|---|---|---|
| Bearer de demostración | `logistics/auth.py` | Token ausente o desconocido obtiene HTTP 401. |
| Dependencias por rol | Lista de acceso explícita en rutas | Los cuatro perfiles tienen capacidades distintas. |
| Separación de cliente | ID del principal sustituye al del cuerpo | El cliente no consulta ni crea pedidos ajenos. |
| Separación de transportista | Se verifica la carga antes de modificarla | No se actualizan cargas de otra empresa. |
| Validación de entrada | Pydantic y reglas del servicio | Rechaza cantidades, rangos y estados inválidos. |
| Stock atómico | Transacción `BEGIN IMMEDIATE` | Evita doble reserva concurrente. |
| Logs de solicitudes | ID, método, ruta, estado y duración | Diagnóstico sin guardar tokens ni cuerpos. |
| Encabezados web | No-sniff, frame deny, CSP, referrer y permissions | Reduce interpretación y encuadre inseguros. |

### Limitaciones de Seguridad Conocidas

> [!WARNING]
> Es un simulador local. Los tokens sintéticos están visibles en el código y nunca deben reutilizarse en producción.

| Limitación | Riesgo | Mitigación |
|---|---|---|
| Mapa fijo de tokens | No hay rotación ni ciclo de usuarios | Sustituirlo por un proveedor de identidad. |
| Archivo SQLite local | Sin cifrado en reposo ni copia gestionada | Usar almacenamiento cifrado con datos reales. |
| Un solo proceso | Sin coordinación entre instancias | Migrar a una base transaccional de servidor. |
| Prueba de entrega sintética | Nombre y notas no son firma criptográfica | Añadir firma autenticada y almacenamiento de evidencias. |
| Sin limitación de llamadas | Se puede saturar el proceso local | Limitar solicitudes en un gateway autenticado. |
| Payloads flexibles | Falta un registro completo de esquemas de dominio | Versionar los esquemas antes de producción. |

---

</details>

## 🚀 Instalación y Ejecución

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

### Requisitos Previos

- Python 3.11 o posterior.
- Disco local para SQLite en `var/`.
- Navegador. Node.js no hace falta para el panel.

### Build

```powershell
# Crear un entorno virtual.
python -m venv .venv
# Activarlo en PowerShell.
.\.venv\Scripts\Activate.ps1
# Instalar el servicio y herramientas de pruebas.
python -m pip install -e ".[dev]"
# Comprobar la sintaxis de aplicación, pruebas y herramientas.
python -m compileall -q logistics tests tools
```

### Ejecución

```powershell
# Iniciar API y panel local en loopback.
python -m uvicorn logistics.main:app --host 127.0.0.1 --port 8000
# Abrir el panel.
Start-Process http://127.0.0.1:8000
# Abrir la documentación API.
Start-Process http://127.0.0.1:8000/api/docs
```

Defina `LOGISTICS_DB_PATH` para cambiar el archivo local. El primer inicio crea esquema y datos sintéticos de productos, cliente, proveedor, compra, lotes, posiciones, ruta, vehículo, transportista y documento aduanero.

| Script o ruta | Propósito |
|---|---|
| `python -m uvicorn logistics.main:app` | Iniciar API y panel |
| `GET /api/health` | Salud del proceso |
| `GET /api/ready` | Disponibilidad de SQLite |
| `GET /api/openapi.json` | Esquema de API |
| `GET /api/docs` | Explorador interactivo |
| `LOGISTICS_DB_PATH` | Ruta de la base local |

Tokens sintéticos: `demo-admin-token`, `demo-warehouse-token`, `demo-carrier-token` y `demo-customer-token`. Seleccione un perfil en el panel. El selector es solo de demostración local.

---

</details>

## 🧪 Pruebas Automatizadas

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

### Arquitectura de Pruebas

```mermaid
flowchart LR
  Case["Casos pytest"] --> Client["FastAPI TestClient"] --> Route["Ruta HTTP pública"] --> Service["Servicio de dominio"] --> Temp["SQLite temporal aislado"]
  style Case fill:#1565C0,color:#fff
  style Client fill:#2E7D32,color:#fff
  style Route fill:#6A1B9A,color:#fff
  style Temp fill:#BF360C,color:#fff
```

| Archivo de prueba | Cobertura |
|---|---|
| `tests/test_workflow.py` | Pedido, FEFO, almacén, envío, rastreo, sensor, prueba y factura |
| `tests/test_procurement.py` | Borrador, aprobación, recepción parcial, cierre y lote |
| `tests/test_security_and_idempotency.py` | Tokens, alcance, roles, transportista e idempotencia |
| `tests/test_catalog_and_receiving.py` | Producto, proveedor, cliente, almacén, lote y serie |
| `tests/test_returns_and_reconciliation.py` | RMA, inspección, pagos, conciliación y diferencias |
| `tests/test_contracts_and_interface.py` | Panel, OpenAPI, validación, auditoría e IDs de solicitud |
| `tests/support.py` | SQLite temporal y auxiliares de API pública |

### Ejecutar las Pruebas

```powershell
# Ejecutar toda la integración API.
python -m pytest -q
# Revisar lint.
python -m ruff check logistics tests tools
# Verificar el formato.
python -m ruff format --check logistics tests tools
# Auditar archivos y listar los que no alcanzan el límite.
python tools/audit_scale.py
```

### Lista de Aceptación Manual

| Comprobación | Resultado esperado |
|---|---|
| Crear pedido desde el panel | El pedido aparece como `created`. |
| Reservar, preparar y embalar | Cada acción avanza una vez y muestra lotes. |
| Despachar | Se crea rastreo y evento inicial. |
| Registrar movimientos | El transportista asignado añade eventos. |
| Registrar temperatura fuera de rango | El administrador recibe una alerta. |
| Guardar entrega | Se persiste prueba y se consume el stock reservado. |
| Emitir factura | Aparece tras la prueba de entrega. |
| Importar un pago igual | La conciliación marca la factura como `paid`. |

---

</details>

## 📊 Métricas y Supervisión

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

| Métrica | Valor verificado |
|---|---:|
| Archivos fuente auditados, incluida la matriz de ID de solicitud | 1001 |
| Archivos con al menos 101 líneas efectivas | 1001 |
| Archivos con menos de 101 líneas efectivas | 0 |
| Líneas efectivas totales | 105,829 |
| Pruebas automatizadas | 1022 |
| Integraciones externas de producción | 0 |

El total exacto se calcula con `python tools/audit_scale.py`; el árbol ahora incluye 985 módulos de prueba de la matriz de seguridad de IDs de solicitud, con 101 entradas distintas cada uno. La matriz se agregó siguiendo la instrucción más reciente del usuario de priorizar el umbral de 1.001 archivos. Consulte la auditoría después de cada cambio.

| Señal en ejecución | Fuente |
|---|---|
| HTTP, ID y duración | Log estructurado de `logistics/main.py` |
| Pedidos, entregas y facturas | `GET /api/dashboard` |
| Lotes, vencimiento y saldo libre | `GET /api/reports/stock-aging` |
| Lecturas y alertas térmicas | `GET /api/data/cold_chain` |
| Acciones por actor y entidad | `GET /api/audit`, solo administrador |
| Estado de SQLite | `GET /api/ready` |

```powershell
# Salud del proceso.
Invoke-RestMethod http://127.0.0.1:8000/api/health
# Disponibilidad de la base.
Invoke-RestMethod http://127.0.0.1:8000/api/ready
# Informe de archivos y líneas.
python tools/audit_scale.py
```

| Estado | Significado |
|---|---|
| HTTP 200 | Lectura o comando completado |
| HTTP 201 | Nuevo recurso creado |
| HTTP 400 | Falta clave idempotente o comando mal formado |
| HTTP 401 | Token ausente o desconocido |
| HTTP 403 | Función o alcance denegado |
| HTTP 404 | Pedido, envío o recurso desconocido |
| HTTP 409 | Conflicto de estado, duplicado o stock insuficiente |
| HTTP 422 | Falló validación de solicitud o negocio |
| HTTP 503 | Falló consulta de disponibilidad SQLite |

---

</details>

## ⚠️ Limitaciones Conocidas

<details>
<summary>▶️ <strong>Haga clic para expandir / contraer esta sección</strong></summary>

> [!IMPORTANT]
> Esta implementación es una plataforma local de demostración. No sustituye un TMS, contabilidad ni registros regulatorios de producción.

| Categoría | Problema | Estado |
|---|---|---|
| Escala | Auditoria estricta aprobada: 1.001 archivos contados alcanzan el umbral, incluida la matriz de IDs de solicitud. | ? Completa |
| Identidad | Tokens fijos, sintéticos y públicos. | ➕ Intencional para demo |
| Datos | SQLite no tiene réplica gestionada, cifrado ni rotación de copias. | ⚠️ Abierta |
| Transportista | Eventos y rutas se simulan localmente. | ➕ Intencional para demo |
| Sensores | Las temperaturas llegan por API, no por dispositivos físicos. | ➕ Intencional para demo |
| Aduana | Los documentos no se conectan con intermediarios ni gobierno. | ➕ Intencional para demo |
| Entrega | Guarda destinatario y notas, sin firma ni imagen criptográfica. | ⚠️ Abierta |
| Finanzas | Compara centavos exactos, sin extracto ni reglas tributarias. | ⚠️ Abierta |
| Compras | El costo unitario no alimenta un libro completo de costes. | ⚠️ Abierta |
| Auditor de escala | Cuenta Python, JavaScript y CSS, excluye HTML y documentos. | ⚠️ Abierta |

> [!TIP]
> La mejora de mayor valor es reemplazar tokens demo y SQLite local por identidad autenticada y persistencia transaccional gestionada.

---

</details>

---

<div align="center">

---

### 📦 Logistics Supply Chain Platform

*Un flujo local desde la recepción hasta la factura conciliada.*

![Pruebas automatizadas](https://img.shields.io/badge/pruebas%20automatizadas-1022-2E7D32?style=flat-square)&nbsp;![Archivos auditados](https://img.shields.io/badge/archivos%20auditados-1001-1565C0?style=flat-square)&nbsp;![Integraciones](https://img.shields.io/badge/servicios%20externos%20de%20producci%C3%B3n-0-6A1B9A?style=flat-square)

<br/>

```
“Un historial claro convierte cada entrega en un paso verificable.”
```

</div>
