"use strict";

const API = "/api";
const ROLE_LABELS = {
  admin: "Administrador",
  warehouse_operator: "Operador de armazém",
  carrier: "Transportadora",
  customer: "Cliente"
};
const TOKEN_USERS = {
  "demo-admin-token": { name: "Demo admin", initials: "AD" },
  "demo-warehouse-token": { name: "Operação CD", initials: "OP" },
  "demo-carrier-token": { name: "Rota simulada", initials: "RT" },
  "demo-customer-token": { name: "Cliente demo", initials: "CL" }
};
const VIEW_LABELS = {
  overview: "Visão geral", orders: "Pedidos", inventory: "Estoque",
  shipments: "Transporte", products: "Produtos", customers: "Clientes",
  suppliers: "Fornecedores", purchase_orders: "Compras", routes: "Rotas & frota",
  warehouses: "Armazéns", cold_chain: "Cadeia fria", customs_documents: "Aduaneiro",
  returns: "Devoluções", invoices: "Cobrança", audit: "Auditoria"
};
const RESOURCE_BY_VIEW = {
  shipments: "shipments", products: "products", customers: "customers",
  suppliers: "suppliers", purchase_orders: "purchase_orders", routes: "routes",
  warehouses: "warehouses", cold_chain: "cold_chain", customs_documents: "customs_documents",
  returns: "returns", invoices: "invoices"
};
const state = { token: "demo-admin-token", role: null, session: null, orders: [], products: [], purchaseOrders: [], currentView: "overview" };
const byId = (id) => document.getElementById(id);

function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[character]);
}

function money(cents) {
  return new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" }).format((cents || 0) / 100);
}

function formatDate(value) {
  if (!value) return "—";
  const parsed = new Date(value);
  return Number.isNaN(parsed.valueOf()) ? String(value) : parsed.toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
}

function notify(message, isError = false) {
  const toast = document.createElement("div");
  toast.className = `toast${isError ? " error" : ""}`;
  toast.textContent = message;
  byId("toast-region").append(toast);
  window.setTimeout(() => toast.remove(), 4300);
}

async function request(path, options = {}) {
  const headers = { "Authorization": `Bearer ${state.token}`, ...(options.headers || {}) };
  if (options.body && !headers["Content-Type"]) headers["Content-Type"] = "application/json";
  const response = await fetch(`${API}${path}`, { ...options, headers });
  const raw = await response.text();
  let payload = {};
  try { payload = raw ? JSON.parse(raw) : {}; } catch { payload = { detail: raw || "Resposta inválida do servidor" }; }
  if (!response.ok) {
    const message = typeof payload.detail === "string" ? payload.detail : `Falha HTTP ${response.status}`;
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }
  return payload;
}

async function withNotice(operation, successMessage) {
  try {
    const result = await operation();
    if (successMessage) notify(successMessage);
    return result;
  } catch (error) {
    notify(error.message || "Não foi possível concluir a operação", true);
    return null;
  }
}

function activeOrderCount(orders = state.orders) {
  return orders.filter((order) => !["delivered", "invoiced", "returned"].includes(order.status)).length;
}

function setView(view) {
  const normalized = view === "audit" ? "activity" : view === "inventory" ? "inventory" :
    ["overview", "orders"].includes(view) ? view : "data";
  document.querySelectorAll(".view").forEach((element) => element.classList.remove("active-view"));
  const section = byId(`view-${normalized}`);
  if (section) section.classList.add("active-view");
  document.querySelectorAll(".nav-item").forEach((button) => button.classList.toggle("active", button.dataset.view === view));
  state.currentView = view;
  const heading = VIEW_LABELS[view] || "Operação";
  byId("page-name").textContent = heading;
  if (view === "overview") refreshOverview();
  if (view === "orders") refreshOrders();
  if (view === "inventory") refreshInventory();
  if (view === "audit") refreshActivity("audit");
  if (RESOURCE_BY_VIEW[view]) refreshResource(view);
}

function applyRole(token) {
  state.token = token;
  const identity = TOKEN_USERS[token] || TOKEN_USERS["demo-admin-token"];
  byId("profile-name").textContent = identity.name;
  byId("profile-avatar").textContent = identity.initials;
  byId("top-avatar").textContent = identity.initials;
  request("/session").then((session) => {
    state.session = session;
    state.role = session.role;
    byId("profile-role").textContent = ROLE_LABELS[session.role] || session.role;
    setView(state.currentView);
  }).catch((error) => notify(error.message, true));
}

async function loadProducts() {
  const products = await request("/data/products");
  state.products = products;
  byId("product-choices").innerHTML = products.map((product) => `
    <label class="product-choice">
      <input type="checkbox" name="sku" value="${escapeHTML(product.sku)}">
      <strong>${escapeHTML(product.name)}</strong>
      <span class="sku">${escapeHTML(product.sku)}</span>
      <span>${product.cold_min === null ? "Armazenamento ambiente" : `${product.cold_min}–${product.cold_max} °C`}</span>
      <input type="number" name="quantity" min="1" max="1000" value="1" aria-label="Quantidade de ${escapeHTML(product.sku)}">
    </label>`).join("");
  byId("receipt-product").innerHTML = products.map((product) =>
    `<option value="${escapeHTML(product.id)}">${escapeHTML(product.sku)} · ${escapeHTML(product.name)}</option>`
  ).join("");
}

async function refreshOverview() {
  const results = await Promise.allSettled([request("/dashboard"), request("/orders"), request("/audit")]);
  const dashboard = results[0].status === "fulfilled" ? results[0].value : null;
  const orders = results[1].status === "fulfilled" ? results[1].value : [];
  const audit = results[2].status === "fulfilled" ? results[2].value : [];
  state.orders = orders;
  if (dashboard) {
    const statuses = dashboard.orders_by_status || {};
    byId("metric-orders").textContent = activeOrderCount(orders).toLocaleString("pt-BR");
    byId("metric-stock").textContent = dashboard.inventory_units.toLocaleString("pt-BR");
    byId("metric-shipments").textContent = dashboard.shipments.toLocaleString("pt-BR");
    byId("metric-alerts").textContent = dashboard.cold_chain_alerts.toLocaleString("pt-BR");
    byId("stage-created").textContent = statuses.created || 0;
    byId("stage-warehouse").textContent = ["reserved", "picked", "packed"].reduce((total, key) => total + (statuses[key] || 0), 0);
    byId("stage-transit").textContent = ["dispatched", "in_transit", "out_for_delivery"].reduce((total, key) => total + (statuses[key] || 0), 0);
    byId("stage-delivered").textContent = (statuses.delivered || 0) + (statuses.invoiced || 0);
  } else {
    ["metric-orders", "metric-stock", "metric-shipments", "metric-alerts"].forEach((id) => { byId(id).textContent = "—"; });
  }
  byId("order-count").textContent = String(activeOrderCount(orders));
  byId("recent-orders").innerHTML = orders.length ? orders.slice(0, 5).map((order) => `
    <div class="recent-row"><span class="recent-ref">${escapeHTML(order.external_reference)}</span>
    <span class="recent-customer">${escapeHTML(order.customer_name)}</span>
    <span class="recent-total">${money(order.total_cents)}</span></div>`).join("") :
    `<div class="empty-state">Nenhum pedido ainda. Crie um para iniciar a operação.</div>`;
  byId("recent-events").innerHTML = audit.length ? audit.slice(0, 5).map((event, index) => `
    <div class="activity-row"><i class="activity-dot ${index % 3 === 0 ? "green" : index % 3 === 1 ? "violet" : "amber"}"></i>
    <span class="activity-text"><strong>${escapeHTML(event.action)}</strong> · ${escapeHTML(event.entity_type)}</span>
    <span class="activity-time">${formatDate(event.occurred_at)}</span></div>`).join("") :
    `<div class="empty-state">${results[2].status === "rejected" ? "Atividade restrita ao administrador." : "Aguardando eventos da operação."}</div>`;
}

function workflowActions(order) {
  const role = state.role;
  const adminOrWarehouse = ["admin", "warehouse_operator"].includes(role);
  const adminOrCarrier = ["admin", "carrier"].includes(role);
  const actions = [];
  if (adminOrWarehouse && order.status === "created") actions.push(["reserve", "Reservar estoque"]);
  if (adminOrWarehouse && order.status === "reserved") actions.push(["pick", "Separar itens"]);
  if (adminOrWarehouse && order.status === "picked") actions.push(["pack", "Embalar carga"]);
  if (adminOrWarehouse && order.status === "packed") actions.push(["dispatch", "Despachar"]);
  if (adminOrCarrier && order.status === "dispatched") actions.push(["in_transit", "Saiu para transporte"]);
  if (adminOrCarrier && order.status === "in_transit") actions.push(["sensor", "Ler sensor · 5 °C"], ["out_for_delivery", "Saiu para entrega"]);
  if (adminOrCarrier && order.status === "out_for_delivery") actions.push(["sensor", "Ler sensor · 5 °C"], ["delivery", "Registrar entrega"]);
  if (adminOrCarrier && order.status === "dispatched") actions.push(["sensor", "Ler sensor · 5 °C"]);
  if (role === "admin" && order.status === "delivered" && !order.invoice) actions.push(["invoice", "Emitir cobrança"]);
  if (role === "admin" && order.invoice && order.invoice.status !== "paid") actions.push(["payment", "Importar pagamento"], ["reconcile", "Conciliar pagamentos"]);
  if (["admin", "customer"].includes(role) && ["delivered", "invoiced"].includes(order.status)) actions.push(["return", "Solicitar devolução"]);
  return actions.map(([key, label]) => `<button class="button button-outline button-small" data-order-action="${key}" data-order-id="${escapeHTML(order.id)}">${label}</button>`).join("");
}

function orderCard(order) {
  const lines = order.lines.map((line) => `<div class="order-line"><strong>${line.quantity}× ${escapeHTML(line.sku)}</strong><span>${escapeHTML(line.product_name)}</span></div>`).join("");
  const allocations = order.allocations.length ? `<div class="allocation-list">${order.allocations.map((item) =>
    `<span class="allocation-chip">${escapeHTML(item.lot_number)} · ${escapeHTML(item.location)} · ${item.quantity} un.${item.serial_number ? ` · ${escapeHTML(item.serial_number)}` : ""}</span>`).join("")}</div>` : "";
  const tracking = order.tracking_events.length ? `<div class="tracking-list">${order.tracking_events.slice(-3).map((event) =>
    `<span class="tracking-event"><strong>${escapeHTML(event.event_code)}</strong>${escapeHTML(event.location)} · ${formatDate(event.occurred_at)}</span>`).join("")}</div>` : "";
  const invoice = order.invoice ? `<div class="allocation-chip">Cobrança ${escapeHTML(order.invoice.invoice_number)} · ${escapeHTML(order.invoice.status)} · ${money(order.invoice.amount_cents)}</div>` : "";
  const proof = order.proof_of_delivery ? `<div class="allocation-chip">Comprovante · ${escapeHTML(order.proof_of_delivery.recipient_name)} · ${escapeHTML(order.proof_of_delivery.condition)} · ${formatDate(order.proof_of_delivery.delivered_at)}</div>` : "";
  const shipment = order.shipment ? `<span class="order-meta">Rastreamento ${escapeHTML(order.shipment.tracking_number)}</span>` : "";
  return `<article class="order-card"><div class="order-card-head"><div><div class="order-ref">${escapeHTML(order.external_reference)}</div><div class="order-meta">${escapeHTML(order.customer_name)} · ${formatDate(order.created_at)} ${shipment}</div></div><span class="status-pill status-${escapeHTML(order.status)}">${escapeHTML(order.status.replaceAll("_", " "))}</span></div>
    <div class="order-card-body"><div class="order-line-list">${lines}${allocations}${tracking}${proof}${invoice}</div><div class="order-total">Total do pedido<strong>${money(order.total_cents)}</strong></div></div>
    <div class="order-actions">${workflowActions(order) || `<span class="order-meta">Aguardando ação da próxima etapa.</span>`}</div></article>`;
}

async function refreshOrders() {
  const list = byId("orders-list");
  list.innerHTML = `<div class="empty-state">Atualizando quadro…</div>`;
  try {
    const orders = await request("/orders");
    state.orders = orders;
    byId("orders-badge").textContent = `${orders.length} registros`;
    byId("order-count").textContent = String(activeOrderCount(orders));
    list.innerHTML = orders.length ? orders.map(orderCard).join("") : `<div class="panel empty-state">Nenhum pedido. Use o formulário acima para criar o primeiro.</div>`;
    refreshOverviewIfVisible();
  } catch (error) {
    list.innerHTML = `<div class="panel empty-state">${escapeHTML(error.message)}</div>`;
  }
}

function refreshOverviewIfVisible() {
  if (state.currentView === "overview") refreshOverview();
}

async function runOrderAction(button) {
  const orderId = button.dataset.orderId;
  const action = button.dataset.orderAction;
  button.disabled = true;
  const body = (method, payload) => ({ method, body: JSON.stringify(payload) });
  const paths = {
    reserve: [`/orders/${orderId}/reserve`, body("POST", {})],
    pick: [`/orders/${orderId}/pick`, body("POST", {})],
    pack: [`/orders/${orderId}/pack`, body("POST", {})],
    dispatch: [`/orders/${orderId}/dispatch`, body("POST", {})],
    in_transit: [`/orders/${orderId}/tracking`, body("POST", { event_code: "in_transit", location: "Rodovia dos Bandeirantes, SP" })],
    out_for_delivery: [`/orders/${orderId}/tracking`, body("POST", { event_code: "out_for_delivery", location: "São Paulo, SP" })],
    sensor: [`/orders/${orderId}/sensors`, body("POST", { temperature_c: 5.0, device_id: "LOGGER-DEMO-01" })],
    delivery: [`/orders/${orderId}/delivery`, body("POST", { recipient_name: "Mariana Santos", condition: "good", notes: "Recebido em embalagem íntegra." })],
    invoice: [`/orders/${orderId}/invoice`, body("POST", {})]
  };
  if (action === "payment" || action === "reconcile" || action === "return") {
    const order = state.orders.find((item) => item.id === orderId);
    if (!order) return;
    if (action === "payment") {
      await withNotice(() => request(`/invoices/${order.invoice.id}/payments`, body("POST", {
        amount_cents: order.invoice.amount_cents, external_reference: `BANK-${order.invoice.invoice_number}`
      })), "Pagamento sintético importado.");
    }
    if (action === "reconcile") await withNotice(() => request("/reconciliation/run", body("POST", {})), "Conciliação concluída.");
    if (action === "return") await withNotice(() => request("/returns", body("POST", {
      order_id: order.id, reason: "Solicitação de devolução de demonstração",
      lines: order.lines.map((line) => ({ sku: line.sku, quantity: 1 }))
    })), "Devolução aberta para inspeção.");
    await refreshOrders();
    refreshOverviewIfVisible();
    return;
  }
  if (!paths[action]) return;
  await withNotice(() => request(paths[action][0], paths[action][1]), {
    reserve: "Estoque reservado por lote.", pick: "Separação confirmada.", pack: "Carga embalada.",
    dispatch: "Carga despachada e rastreamento iniciado.", in_transit: "Evento de rastreamento registrado.",
    out_for_delivery: "Saiu para entrega.", sensor: "Leitura de sensor registrada.",
    delivery: "Comprovante de entrega salvo.", invoice: "Cobrança emitida."
  }[action]);
  await refreshOrders();
}

async function refreshInventory() {
  try {
    const stock = await request("/data/inventory");
    renderTable("inventory-head", "inventory-body", stock,
      ["sku", "product_name", "lot_number", "serial_number", "warehouse_code", "location", "quantity", "reserved_quantity", "available_quantity", "expires_on", "temperature_c"]);
  } catch (error) {
    byId("inventory-body").innerHTML = `<tr><td>${escapeHTML(error.message)}</td></tr>`;
  }
}

function renderTable(headId, bodyId, records, preferredColumns = [], actionResource = null) {
  const head = byId(headId);
  const body = byId(bodyId);
  if (!Array.isArray(records) || !records.length) {
    head.innerHTML = "";
    body.innerHTML = "";
    const empty = byId("data-empty");
    if (empty) empty.classList.remove("hidden");
    return;
  }
  const available = [...new Set(records.flatMap((record) => Object.keys(record)))];
  const columns = preferredColumns.length ? preferredColumns.filter((column) => available.includes(column)) : available.slice(0, 8);
  const finalColumns = columns.length ? columns : available.slice(0, 8);
  head.innerHTML = `<tr>${finalColumns.map((column) => `<th>${escapeHTML(column.replaceAll("_", " "))}</th>`).join("")}${actionResource ? "<th>Ações</th>" : ""}</tr>`;
  body.innerHTML = records.map((record) => `<tr>${finalColumns.map((column) => {
    const value = record[column];
    const text = value && typeof value === "object" ? JSON.stringify(value) : String(value ?? "—");
    return `<td>${escapeHTML(text)}</td>`;
  }).join("")}${actionResource === "purchase_orders" ? `<td>${purchaseActions(record)}</td>` : ""}</tr>`).join("");
  const empty = byId("data-empty");
  if (empty) empty.classList.add("hidden");
}

function purchaseActions(purchase) {
  if (purchase.status === "draft" && state.role === "admin") {
    return `<button class="button button-outline button-small" data-purchase-action="approve" data-purchase-id="${escapeHTML(purchase.id)}">Aprovar</button>`;
  }
  if (["approved", "partially_received"].includes(purchase.status) && ["admin", "warehouse_operator"].includes(state.role)) {
    return `<button class="button button-outline button-small" data-purchase-action="receive" data-purchase-id="${escapeHTML(purchase.id)}">Receber saldo</button>`;
  }
  return `<span class="order-meta">Sem ação pendente</span>`;
}

async function loadPurchaseReferences() {
  const [suppliers, products] = await Promise.all([request("/data/suppliers"), request("/data/products")]);
  byId("purchase-supplier").innerHTML = suppliers.map((supplier) =>
    `<option value="${escapeHTML(supplier.id)}">${escapeHTML(supplier.name)}</option>`).join("");
  byId("purchase-sku").innerHTML = products.map((product) =>
    `<option value="${escapeHTML(product.sku)}">${escapeHTML(product.sku)} · ${escapeHTML(product.name)}</option>`).join("");
}

async function runPurchaseAction(button) {
  const purchase = state.purchaseOrders.find((item) => item.id === button.dataset.purchaseId);
  if (!purchase) return;
  button.disabled = true;
  if (button.dataset.purchaseAction === "approve") {
    const approved = await withNotice(() => request(`/purchase-orders/${purchase.id}/approve`, { method: "POST", body: "{}" }), "Ordem de compra aprovada.");
    if (approved) await refreshResource("purchase_orders");
    return;
  }
  const productsBySku = new Map(state.products.map((product) => [product.sku, product]));
  let receivedCount = 0;
  for (const line of purchase.payload.lines) {
    const outstanding = line.ordered_quantity - line.received_quantity;
    if (!outstanding) continue;
    const product = productsBySku.get(line.sku);
    if (!product) { notify(`Produto ${line.sku} não está no catálogo.`, true); continue; }
    const quantities = product.serialized ? Array.from({ length: outstanding }, () => 1) : [outstanding];
    for (let index = 0; index < quantities.length; index += 1) {
      const result = await withNotice(() => request(`/purchase-orders/${purchase.id}/receive`, {
        method: "POST",
        body: JSON.stringify({
          sku: line.sku,
          quantity: quantities[index],
          lot_number: `LOT-${purchase.reference}-${line.sku}`,
          serial_number: product.serialized ? `SN-${purchase.reference}-${line.sku}-${line.received_quantity + index + 1}` : undefined,
          location: product.cold_min === null ? "C-09-01" : "A-09-01"
        })
      }));
      if (!result) break;
      receivedCount += 1;
    }
  }
  if (receivedCount) notify(`${receivedCount} recebimento(s) lançado(s).`);
  await refreshResource("purchase_orders");
  await refreshInventory();
}

async function refreshResource(view) {
  const resource = RESOURCE_BY_VIEW[view];
  const section = byId("view-data");
  if (!resource || !section) return;
  byId("data-title").textContent = VIEW_LABELS[view];
  byId("data-description").textContent = `Registros de ${VIEW_LABELS[view].toLowerCase()} usados pelo simulador operacional.`;
  const genericWritable = ["suppliers", "routes", "customs_documents"].includes(view);
  byId("data-create-panel").classList.toggle("hidden", !genericWritable || state.role === "carrier" || state.role === "customer");
  byId("purchase-create-panel").classList.toggle("hidden", view !== "purchase_orders" || state.role !== "admin");
  const head = byId("table-head");
  const body = byId("table-body");
  head.innerHTML = "";
  body.innerHTML = `<tr><td>Carregando registros…</td></tr>`;
  try {
    let records;
    if (view === "routes") {
      const [routes, fleet] = await Promise.all([request("/data/routes"), request("/data/fleet")]);
      records = [...routes, ...fleet.map((vehicle) => ({ ...vehicle, resource: "fleet" }))];
    } else if (view === "customers") {
      const connection = await request("/data/customers");
      records = connection;
    } else records = await request(`/data/${resource}`);
    if (view === "purchase_orders") state.purchaseOrders = records;
    byId("data-summary").innerHTML = `<span class="page-badge">${records.length} registros</span><span class="page-badge">Atualizado ${new Date().toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}</span>`;
    renderTable("table-head", "table-body", records, [], view === "purchase_orders" ? "purchase_orders" : null);
    if (!records.length) byId("data-empty").classList.remove("hidden");
  } catch (error) {
    byId("table-head").innerHTML = "";
    byId("table-body").innerHTML = "";
    byId("data-empty").textContent = error.message;
    byId("data-empty").classList.remove("hidden");
  }
}

async function refreshActivity(resource) {
  const names = { audit: ["Auditoria", "Trilha de ações registrada na base local."], tracking: ["Rastreamento", "Eventos de movimentação emitidos pela transportadora."],
    cold_chain: ["Cadeia fria", "Leituras sintéticas e alertas fora da faixa do produto."], returns: ["Devoluções", "Solicitações RMA e resultado da inspeção."],
    invoices: ["Cobrança & conciliação", "Faturas, pagamentos e liquidações simuladas."], customs_documents: ["Documentação aduaneira", "Documentos sintéticos vinculados ao fluxo comercial."] };
  const [title, description] = names[resource] || ["Atividade", "Eventos operacionais."];
  byId("activity-title").textContent = title;
  byId("activity-description").textContent = description;
  const list = byId("activity-list");
  list.innerHTML = `<div class="empty-state">Carregando eventos…</div>`;
  try {
    const events = resource === "audit" ? await request("/audit") : await request(`/data/${resource}`);
    if (!events.length) {
      list.innerHTML = `<div class="empty-state">Nenhum registro disponível.</div>`;
      return;
    }
    list.innerHTML = events.map((event) => `<div class="full-activity-row">
      <span class="activity-time">${formatDate(event.occurred_at || event.created_at || event.issued_at)}</span>
      <span class="activity-action">${escapeHTML(event.action || event.event_code || event.invoice_number || event.name || event.event_type || "Registro")}</span>
      <span class="activity-entity">${escapeHTML(event.entity_type || event.tracking_number || event.reference || event.status || "")}</span>
      <span class="activity-details">${escapeHTML(event.entity_id || event.location || event.temperature_c || JSON.stringify(event.details || event.payload || ""))}</span>
      </div>`).join("");
  } catch (error) {
    list.innerHTML = `<div class="empty-state">${escapeHTML(error.message)}</div>`;
  }
}

async function createOrder(event) {
  event.preventDefault();
  const selected = [...document.querySelectorAll(".product-choice")].flatMap((row) => {
    const checkbox = row.querySelector("input[type=checkbox]");
    if (!checkbox.checked) return [];
    const quantity = Number(row.querySelector("input[type=number]").value);
    return [{ sku: checkbox.value, quantity }];
  });
  if (!selected.length) return notify("Selecione ao menos um produto.", true);
  const form = new FormData(event.currentTarget);
  const body = { lines: selected };
  const reference = String(form.get("external_reference") || "").trim();
  const address = String(form.get("shipping_address") || "").trim();
  if (reference) body.external_reference = reference;
  if (address) body.shipping_address = address;
  const key = `web-${crypto.randomUUID()}`;
  const created = await withNotice(() => request("/orders", {
    method: "POST", headers: { "Content-Type": "application/json", "Idempotency-Key": key }, body: JSON.stringify(body)
  }), "Pedido criado. Estoque ainda precisa ser reservado.");
  if (created) {
    event.currentTarget.reset();
    event.currentTarget.querySelectorAll("input[type=number]").forEach((input) => { input.value = "1"; });
    await refreshOrders();
  }
}

async function createMaster(event) {
  event.preventDefault();
  const form = new FormData(event.currentTarget);
  let payload;
  try { payload = JSON.parse(String(form.get("payload") || "{}")); }
  catch { return notify("Detalhes precisam conter JSON válido.", true); }
  const body = { name: String(form.get("name")).trim(), reference: String(form.get("reference")).trim(), payload };
  const resource = RESOURCE_BY_VIEW[state.currentView];
  const saved = await withNotice(() => request(`/data/${resource}`, { method: "POST", body: JSON.stringify(body) }), "Cadastro salvo.");
  if (saved) { event.currentTarget.reset(); await refreshResource(state.currentView); }
}

async function createPurchase(event) {
  event.preventDefault();
  const values = Object.fromEntries(new FormData(event.currentTarget).entries());
  const body = {
    supplier_id: values.supplier_id,
    reference: values.reference.trim(),
    lines: [{ sku: values.sku, quantity: Number(values.quantity), unit_cost_cents: Number(values.unit_cost_cents) }]
  };
  const created = await withNotice(() => request("/purchase-orders", {
    method: "POST", body: JSON.stringify(body)
  }), "Ordem de compra criada como rascunho.");
  if (created) { event.currentTarget.reset(); await refreshResource("purchase_orders"); }
}

async function receiveStock(event) {
  event.preventDefault();
  const values = Object.fromEntries(new FormData(event.currentTarget).entries());
  values.quantity = Number(values.quantity);
  if (!values.serial_number) delete values.serial_number;
  const saved = await withNotice(() => request("/receipts", { method: "POST", body: JSON.stringify(values) }), "Recebimento lançado no estoque.");
  if (saved) { event.currentTarget.reset(); await loadProducts(); await refreshInventory(); }
}

function wireEvents() {
  document.querySelectorAll("[data-open]").forEach((button) => button.addEventListener("click", () => setView(button.dataset.open)));
  byId("navigation").addEventListener("click", (event) => {
    const button = event.target.closest("[data-view]");
    if (button) setView(button.dataset.view);
  });
  byId("role-select").addEventListener("change", (event) => applyRole(event.target.value));
  byId("refresh-button").addEventListener("click", () => setView(state.currentView));
  byId("orders-refresh").addEventListener("click", refreshOrders);
  byId("inventory-refresh").addEventListener("click", refreshInventory);
  byId("data-refresh").addEventListener("click", () => refreshResource(state.currentView));
  byId("activity-refresh").addEventListener("click", () => refreshActivity(state.currentView === "audit" ? "audit" : state.currentView));
  byId("order-form").addEventListener("submit", createOrder);
  byId("master-form").addEventListener("submit", createMaster);
  byId("purchase-form").addEventListener("submit", createPurchase);
  byId("receipt-form").addEventListener("submit", receiveStock);
  byId("view-data").addEventListener("click", (event) => {
    const button = event.target.closest("[data-purchase-action]");
    if (button) runPurchaseAction(button);
  });
  byId("orders-list").addEventListener("click", (event) => {
    const button = event.target.closest("[data-order-action]");
    if (button) runOrderAction(button);
  });
}

async function start() {
  wireEvents();
  byId("top-avatar").textContent = "AD";
  byId("today-label").textContent = new Date().toLocaleDateString("pt-BR", { day: "2-digit", month: "short", year: "numeric" });
  await withNotice(() => loadProducts());
  await withNotice(() => loadPurchaseReferences());
  applyRole(state.token);
}

document.addEventListener("DOMContentLoaded", start);
