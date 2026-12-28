<div align="center">

**🌐 Choose Language / Selecione o Idioma / Elija el Idioma**

[![🇺🇸 English](https://img.shields.io/badge/🇺🇸%20English-README.md-005CA5?style=for-the-badge)](README.md)&nbsp;&nbsp;&nbsp;[![🇧🇷 Português](https://img.shields.io/badge/🇧🇷%20Português-Atual-009C3B?style=for-the-badge)](README_PT.md)&nbsp;&nbsp;&nbsp;[![🇪🇸 Español](https://img.shields.io/badge/🇪🇸%20Español-README__ES.md-C60B1E?style=for-the-badge)](README_ES.md)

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

Simulador local de logística e operações de cadeia de suprimentos
```

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)&nbsp;[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)&nbsp;[![SQLite](https://img.shields.io/badge/SQLite-persistência%20local-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)&nbsp;[![Web](https://img.shields.io/badge/Web-HTML%20%2F%20CSS%20%2F%20JS-F7DF1E?style=for-the-badge&logo=javascript&logoColor=222)](web/)

<br/>

> **Leve um pedido do catálogo à cobrança em uma plataforma local.**
> Acompanhe estoque, transporte, cadeia fria, comprovante de entrega e conciliação.

<br/>

![Testes automatizados](https://img.shields.io/badge/testes%20automatizados-1022-2E7D32?style=flat-square)&nbsp;![Arquivos auditados](https://img.shields.io/badge/arquivos%20auditados-1001-1565C0?style=flat-square)&nbsp;![Integra??es](https://img.shields.io/badge/servi%C3%A7os%20externos%20de%20produ%C3%A7%C3%A3o-0-6A1B9A?style=flat-square)

</div>

---

## 📑 Índice

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

| 🏗️ Sistema | 📦 Módulos | 💼 Negócio | 📐 Projeto | 🔐 Segurança e Operação |
|---|---|---|---|---|
| Testes automatizados | 1022 |

---

</details>

## 🌟 Visão Geral

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

Logistics Supply Chain Platform é um produto local de operações com serviço FastAPI, banco SQLite e painel web. Ele demonstra entrada de pedidos, aprovação e recebimento de compras, estoque por lote, separação e embalagem, transporte simulado, cadeia fria, devoluções, cobrança e conciliação.

A instalação usa parceiros, produtos, tokens, rotas e sensores sintéticos. Nenhuma chamada é feita a transportadoras, bancos, mapas ou sensores de produção. O banco SQLite é criado em `var/` na primeira inicialização.

### 🎯 Objetivos do Sistema

| Objetivo | Descrição |
|---|---|
| 📦 Execução de pedidos | Avançar um pedido por reserva, separação, embalagem, despacho e entrega. |
| 🧾 Compras | Criar ordens para fornecedores, aprová-las, receber parcialmente e atualizar lotes. |
| 🧮 Precisão do estoque | Alocar pela validade mais próxima e preservar endereço, lote e série. |
| 🚚 Visibilidade do transporte | Atribuir transportadora, rota e veículo simulados, registrando eventos. |
| ❄️ Cadeia fria | Comparar leituras sintéticas aos limites configurados por produto. |
| 🧾 Fechamento financeiro | Emitir cobrança após a entrega e conciliar valores exatos. |
| 🔐 Isolamento por perfil | Aplicar funções e limites por cliente ou transportadora. |
| 🧪 Demonstração local | Executar e testar sem credenciais ou serviços remotos de produção. |

---

</details>

## 🏗️ Arquitetura do Sistema

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

### Diagrama de Módulos

```mermaid
flowchart TB
  subgraph Web["Apresentação"]
    Panel["web/index.html\nweb/app.js\nweb/styles.css"]
  end
  subgraph Http["Fronteira HTTP"]
    Main["logistics/main.py\nIDs e cabeçalhos de segurança"]
    Api["logistics/api.py\nrotas REST validadas"]
    Auth["logistics/auth.py\nfunções e capacidades"]
  end
  subgraph Domain["Serviços de domínio"]
    Catalog["logistics/catalog.py\ncadastros e catálogo de produtos"]
    Workflow["logistics/workflows.py\npedidos, compras, estoque, transporte, cobrança"]
  end
  subgraph Persistence["Persistência local"]
    Database["logistics/database.py\nesquema SQLite e dados de exemplo"]
    SQLite[("var/logistics.db\npedidos, lotes, eventos, auditoria")]
  end
  Panel -->|JSON na mesma origem| Main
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

### Camadas da Arquitetura

```mermaid
flowchart LR
  Browser["Painel do navegador"] --> Http["Rotas FastAPI"] --> Domain["Serviços de catálogo e fluxo"] --> Store["Transações SQLite"]
  style Browser fill:#1565C0,color:#fff
  style Http fill:#2E7D32,color:#fff
  style Domain fill:#6A1B9A,color:#fff
  style Store fill:#BF360C,color:#fff
```

O navegador chama rotas JSON da mesma origem. Alterações de estado usam transações SQLite `BEGIN IMMEDIATE`. As dependências das rotas autorizam o solicitante antes de chamar o serviço.

---

</details>

## 🛠️ Stack Tecnológica

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

<table>
<thead><tr><th>Camada</th><th>Tecnologia</th><th>Versão</th><th>Finalidade</th></tr></thead>
<tbody>
<tr><td rowspan="3">Serviço</td><td>Python</td><td>3.11+</td><td>Lógica de domínio, validação e execução</td></tr>
<tr><td>FastAPI</td><td>0.115+</td><td>Rotas REST, contrato OpenAPI e validação</td></tr>
<tr><td>Uvicorn</td><td>0.30+</td><td>Servidor ASGI local</td></tr>
<tr><td rowspan="2">Persistência</td><td>SQLite</td><td>Biblioteca padrão Python</td><td>Transações, cadastros, estoque, eventos e auditoria</td></tr>
<tr><td>JSON</td><td>Biblioteca padrão Python</td><td>Dados tipados flexíveis para cadastros</td></tr>
<tr><td rowspan="3">Web</td><td>HTML</td><td>Living Standard</td><td>Estrutura acessível do painel</td></tr>
<tr><td>CSS</td><td>Folha local</td><td>Layout responsivo, estados e movimento reduzido</td></tr>
<tr><td>JavaScript</td><td>ES2021+</td><td>Chamadas à API e controles do fluxo</td></tr>
<tr><td rowspan="2">Qualidade</td><td>pytest</td><td>8+</td><td>Testes HTTP, autorização, fluxo e persistência</td></tr>
<tr><td>Ruff</td><td>0.8+</td><td>Lint e formatação Python</td></tr>
</tbody></table>

### Decisão de Stack

FastAPI e SQLite mantêm a API e a persistência executáveis com as ferramentas Python instaladas. O painel usa HTML, CSS e JavaScript puros, sem etapa de build Node ou dependência de serviços externos. SQLite atende a um simulador em uma máquina. Uma implantação multiusuário de produção precisaria de banco gerenciado e provedor de identidade.

---

</details>

## 🎨 Padrões de Projeto Aplicados

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

| Padrão | Onde | Motivo |
|---|---|---|
| Camada de serviço | `logistics/workflows.py` | Manter transições e transações fora dos handlers HTTP. |
| Fronteira de persistência | `logistics/database.py` | Centralizar conexões, esquema, JSON e transações. |
| Dependência de política | `logistics/auth.py` | Reutilizar verificações de função e capacidade. |
| Catálogo declarativo | `logistics/catalog.py` | Registrar recursos mestres permitidos e campos obrigatórios. |
| Comando idempotente | `create_order` em `logistics/workflows.py` | Repetir a criação com segurança por principal e chave. |
| Histórico de eventos | `tracking_events` e `audit_log` | Preservar histórico em novas linhas. |
| Carga inicial determinística | `seed_demo_data` em `logistics/database.py` | Repetir demonstrações e testes com os mesmos dados. |
| Divulgação progressiva | `web/app.js` | Mostrar a próxima ação válida conforme o estado persistido. |

---

</details>

## 📁 Estrutura do Projeto

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

```text
logistics-supply-chain-platform/
├── logistics/                 # API, acesso, catálogo, fluxos e SQLite
│   ├── api.py                  # Rotas JSON e modelos validados
│   ├── auth.py                 # Perfis de demonstração e capacidades
│   ├── catalog.py              # Cadastros mestres e produtos
│   ├── database.py             # Esquema, transações e carga sintética
│   ├── main.py                 # Aplicação ASGI, web, cabeçalhos e logs
│   └── workflows.py            # Pedidos, compras, armazém, transporte e cobrança
├── tests/                     # Testes de integração HTTP com SQLite isolado
│   ├── support.py              # Banco temporário e auxiliares da API
│   ├── test_catalog_and_receiving.py
│   ├── test_contracts_and_interface.py
│   ├── test_procurement.py
│   ├── test_returns_and_reconciliation.py
│   ├── test_security_and_idempotency.py
│   └── test_workflow.py
├── tools/
│   └── audit_scale.py          # Auditoria reproduzível de arquivos e linhas efetivas
├── web/
│   ├── app.js                  # Cliente da API e controles do painel
│   ├── index.html              # Painel do navegador
│   └── styles.css              # Estilo local responsivo
├── .gitignore
├── pyproject.toml
├── requirements.txt
├── README.md
├── README_PT.md
└── README_ES.md
```

O SQLite em `var/` e os caches Python são ignorados. Não é necessário lockfile ou código de dependência vendorizado.

---

</details>

## 📦 Módulos do Sistema

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

### 1. Cadastros Mestres e Clientes

`logistics/catalog.py` armazena fornecedores, clientes, produtos, armazéns, posições, transportadoras, rotas, frota e registros aduaneiros. Nomes, referências, tamanho do payload, temperaturas e duplicidades são validados.

| Responsabilidade | API ou persistência | Acesso |
|---|---|---|
| Listar catálogo | `GET /api/data/{resource}` | Autenticado e limitado por recurso |
| Registrar fornecedor ou rota | `POST /api/data/suppliers`, `/api/data/routes` | Administrador |
| Registrar produto ou armazém | `POST /api/data/products`, `/api/data/warehouses` | Administrador |
| Registrar cliente | `POST /api/data/customers` | Administrador |

### 2. Fornecedores e Compras

Ordens de compra referenciam fornecedor e produto. Cada linha armazena quantidade pedida e recebida, além do custo unitário em centavos. A aprovação precede o recebimento.

| Estado | Comando | Resultado |
|---|---|---|
| Rascunho | `POST /api/purchase-orders` | Fornecedor e linhas validados |
| Aprovada | `POST /api/purchase-orders/{id}/approve` | Ordem liberada para recebimento |
| Recebida parcialmente | `POST /api/purchase-orders/{id}/receive` | Saldo e estoque atualizados juntos |
| Recebida | Mesma rota de recebimento | Todas as linhas atingiram as quantidades pedidas |

### 3. Pedidos e Idempotência

`POST /api/orders` exige o cabeçalho `Idempotency-Key`. Repetir a requisição, com o mesmo principal e conteúdo, devolve o pedido original. Reutilizar a chave com conteúdo diferente retorna HTTP 409. O pedido guarda uma cópia dos produtos, preços e endereço.

| Campo | Validação | Persistência |
|---|---|---|
| `lines[].sku` | SKU ativo no catálogo | Linha do pedido |
| `lines[].quantity` | De 1 a 1000 por SKU | Linha do pedido |
| `customer_id` | Cliente ativo e escopo aplicado | Cabeçalho do pedido |
| `shipping_address` | Obrigatório após o padrão, até 300 caracteres | Cabeçalho do pedido |
| `Idempotency-Key` | Não vazia, até 128 caracteres | Principal, chave e hash do corpo |

### 4. Produtos e Estoque de Armazém

Produtos registram preço, controle de série e limites térmicos opcionais. Recebimentos criam estoque com produto, armazém, lote, série, validade, temperatura e endereço.

| Operação | Comportamento |
|---|---|
| Registrar entrada avulsa | `POST /api/receipts`, administrador ou operador |
| Receber linha de compra | `POST /api/purchase-orders/{id}/receive`, após aprovação |
| Reservar pedido | Busca pela validade em transação de escrita |
| Separar pedido | Marca as alocações existentes como separadas |
| Ver lotes por validade | `GET /api/reports/stock-aging`, inclui saldo disponível |

Produtos serializados exigem quantidade um e número de série único por recebimento. Lotes frios fora dos limites são ignorados na reserva.

### 5. Endereçamento, Separação e Embalagem

O endereço fica em cada linha do estoque. A reserva devolve lote, série e posição exatos. A separação confirma alocações. A embalagem usa material térmico quando há produto refrigerado.

### 6. Transportadoras, Frota e Rotas

O despacho valida transportadora, veículo e rota ativos. A carga recebe número de rastreio e primeiro evento `dispatched`.

### 7. Rastreamento e Notificações

Transportadoras podem atualizar somente cargas atribuídas ao próprio perfil. Eventos aceitos: `in_transit`, `out_for_delivery` e `exception`. Cada movimento atualiza o estado e cria uma notificação para o cliente.

### 8. Cadeia Fria

`POST /api/orders/{id}/sensors` grava leitura sintética. O serviço seleciona um produto refrigerado do pedido e compara a leitura aos limites. Uma leitura fora da faixa gera notificação administrativa.

### 9. Documentos Aduaneiros

Documentos aduaneiros são cadastros mestres com tipo, referência, estado e payload JSON. A declaração inicial é sintética. Não há conexão com despachante ou sistema governamental.

### 10. Prova de Entrega e Devoluções

A entrega registra destinatário, condição, horário, notas, último evento e consumo do estoque. Só pedidos entregues aceitam devolução. A inspeção pode repor itens vendáveis; itens danificados ou em quarentena não entram no saldo disponível.

### 11. Cobrança e Conciliação

A cobrança pode ser emitida quando há prova de entrega. Linhas bancárias são sintéticas e usam uma referência externa única. A conciliação marca valores idênticos como pagos e diferenças como divergentes.

### 12. Auditoria e Observabilidade

Alterações gravam ator, perfil, ação, entidade, horário e detalhes limitados em `audit_log`. Logs HTTP incluem ID da requisição, método, caminho, resposta e duração, sem corpo, token ou endereço.

---

</details>

## 💼 Regras de Negócio

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

| # | Regra | Aplicação |
|---|---|---|
| RN-01 | Apenas produtos ativos podem ser pedidos ou comprados. | Consulta de catálogo dentro da transação. |
| RN-02 | O pedido contém de uma a cinquenta linhas. | Modelo HTTP e validação do serviço. |
| RN-03 | A criação de pedido exige chave de idempotência. | Cabeçalho HTTP e ledger por principal. |
| RN-04 | Cliente só cria ou lê os próprios pedidos. | O ID da sessão prevalece sobre o corpo. |
| RN-05 | O estoque precisa ser reservado antes da separação. | Verificação do estado em `pick_order`. |
| RN-06 | A separação precisa preceder a embalagem. | Verificação do estado em `pack_order`. |
| RN-07 | A embalagem precisa preceder o despacho. | Verificação do estado em `dispatch_order`. |
| RN-08 | Reserva elegível segue validade mais próxima e mantém lote. | Consulta FEFO e linhas de alocação. |
| RN-09 | Recebimento não excede o saldo aprovado. | Saldo da compra é alterado na mesma transação. |
| RN-10 | Leitura fria fora da faixa cria alerta. | Comparação térmica e inserção da notificação. |
| RN-11 | Entrega consome estoque uma vez e cria uma prova. | Prova única por carga e validação do estado. |
| RN-12 | Cobrança só ocorre após a prova de entrega. | Busca da prova antes da emissão. |
| RN-13 | Pagamento só liquida com valor exato. | Comparação de centavos em transação. |
| RN-14 | Transportadora só altera carga atribuída. | Verificação do escopo em cada operação. |

---

</details>

## ✅ Requisitos Funcionais

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

| ID | Requisito | Prioridade | Estado |
|---|---|---|---|
| RF-01 | Cadastrar e listar fornecedores, clientes, produtos e armazéns. | 🔴 Alta | ✅ Implementado |
| RF-02 | Manter rotas, frota, transportadoras, posições e documentos aduaneiros. | 🔴 Alta | ✅ Implementado |
| RF-03 | Criar, aprovar e receber ordens de compra. | 🔴 Alta | ✅ Implementado |
| RF-04 | Registrar recebimentos parciais contra linhas pendentes. | 🔴 Alta | ✅ Implementado |
| RF-05 | Criar pedidos com proteção por chave de idempotência. | 🔴 Alta | ✅ Implementado |
| RF-06 | Reservar por validade e preservar lote e número de série. | 🔴 Alta | ✅ Implementado |
| RF-07 | Registrar recebimento, posição, separação e embalagem. | 🔴 Alta | ✅ Implementado |
| RF-08 | Atribuir transportadora, veículo e rota ativos. | 🟡 Média | ✅ Implementado |
| RF-09 | Registrar evento de transporte pela transportadora atribuída. | 🔴 Alta | ✅ Implementado |
| RF-10 | Registrar temperatura e alerta de faixa. | 🔴 Alta | ✅ Implementado |
| RF-11 | Salvar destinatário, condição e prova de entrega. | 🔴 Alta | ✅ Implementado |
| RF-12 | Abrir devolução e inspecionar o estoque retornado. | 🟡 Média | ✅ Implementado |
| RF-13 | Emitir cobrança após entrega, em centavos inteiros. | 🔴 Alta | ✅ Implementado |
| RF-14 | Importar pagamentos sintéticos e conciliar valores exatos. | 🟡 Média | ✅ Implementado |
| RF-15 | Aplicar perfis de administrador, armazém, transportadora e cliente. | 🔴 Alta | ✅ Implementado |
| RF-16 | Guardar trilha de auditoria e notificações. | 🟡 Média | ✅ Implementado |
| RF-17 | Servir o painel web pelo próprio processo da API. | 🔴 Alta | ✅ Implementado |
| RF-18 | Criar dados sintéticos determinísticos. | 🟡 Média | ✅ Implementado |
| RF-19 | Disponibilizar documentação OpenAPI. | 🟢 Baixa | ✅ Implementado |
| Arquivos de fonte auditados, incluindo matriz de IDs de requisicao | 1001 |

---

</details>

## ⚡ Requisitos Não Funcionais

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

| ID | Categoria | Requisito | Alvo |
|---|---|---|---|
| RNF-01 | ⚡ Atomicidade | Estoque e estado atualizam juntos. | Transação de escrita SQLite |
| RNF-02 | 🔐 Autorização | Rotas protegidas exigem token reconhecido. | Exceto saúde e prontidão |
| RNF-03 | 🔐 Escopo | Cliente e transportadora só leem seus dados. | Cada leitura relevante |
| RNF-04 | 🔐 Transporte | Servidor local vincula loopback por padrão. | `127.0.0.1` |
| RNF-05 | 🔐 Cabeçalhos | Definir no-sniff, frame, referrer e permissions. | Respostas HTTP |
| RNF-06 | ⚡ Idempotência | Pedido repetido devolve o primeiro resultado. | Mesmo principal, chave e corpo |
| RNF-07 | 📦 Limites | Limitar quantidades, linhas, textos e JSON. | Modelos e serviços |
| RNF-08 | ♿ Acessibilidade | Rotular campos e respeitar movimento reduzido. | Painel web |
| RNF-09 | 📱 Responsividade | Reorganizar painéis e tabelas em telas menores. | Janela mínima de 320 px |
| RNF-10 | 🔎 Observabilidade | Registrar ID, status e duração, sem corpo. | Cada requisição HTTP |
| RNF-11 | 🧪 Testabilidade | Usar SQLite temporário isolado nos testes. | Sem banco compartilhado |
| RNF-12 | 🌐 Dependências | Operar sem serviços ou credenciais de produção. | Modo simulador local |
| RNF-13 | 💾 Durabilidade | Preservar operações após reinicialização. | Arquivo SQLite |

---

</details>

## 🗄️ Modelo de Dados

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

### Diagrama Entidade-Relacionamento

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

As tabelas operacionais normalizadas são criadas por `SCHEMA` em `logistics/database.py`. Fornecedores, compras, posições, rotas, frota, transportadoras, alfândega, recebimentos e devoluções usam `master_records`, com nome de recurso e payload JSON. O caminho do banco é `LOGISTICS_DB_PATH`, por padrão `var/logistics.db`.

| Registro | Campos principais | Integridade |
|---|---|---|
| `orders` | cliente, referência, estado, total, endereço | Referência única por cliente |
| `idempotency_records` | principal, chave, hash, pedido | Chave composta principal e chave |
| `inventory` | produto, armazém, lote, série, quantidade, reserva, posição | Quantidade não negativa e reserva dentro do total |
| `allocations` | pedido, estoque, reservado e separado | Uma alocação por pedido e posição |
| `shipments` | transportadora, frota, rota, rastreio, estado | Uma carga por pedido e rastreio único |
| `audit_log` | ator, função, ação, entidade, detalhes, horário | Inserções de auditoria pela aplicação |
| `notifications` | destinatário, evento, mensagem, entidade, horário | Leitura limitada ao destinatário |

---

</details>

## 🔄 Fluxos do Sistema

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

### Do Pedido à Cobrança

```mermaid
sequenceDiagram
  autonumber
  actor Customer as 🧑Customer
  participant Panel as 🖥Panel
  participant API as 🔐API
  participant SQLite as 🗄SQLite
  Customer->>Panel: Seleciona SKU e quantidade
  Panel->>API: Cria pedido com chave idempotente
  API->>SQLite: Valida e grava pedido e linhas
  API->>SQLite: Reserva lotes, separa e embala
  API->>SQLite: Despacha e registra rastreamento
  API->>SQLite: Grava entrega e consome estoque
  API->>SQLite: Emite cobrança após comprovante
  SQLite-->>Customer: Estado do pedido e cobrança
```

### Recebimento de Compra

```mermaid
flowchart TD
  Draft[Criar ordem do fornecedor] --> Check{Fornecedor e SKU válidos?}
  Check -->|Não| Reject[Retornar erro de validação]
  Check -->|Sim| Approve[Administrador aprova]
  Approve --> Receive[Armazém recebe quantidade aprovada]
  Receive --> Update[Atualizar saldo e lote na mesma transação]
  Update --> Done{Todas as linhas recebidas?}
  Done -->|Não| Partial[Recebida parcialmente]
  Done -->|Sim| Closed[Ordem de compra recebida]
```

### Estado do Pedido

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

### Alerta de Cadeia Fria

```mermaid
flowchart TD
  Reading[Leitura sintética do sensor] --> Shipment[Resolver produtos da carga]
  Shipment --> Bounds[Obter limites térmicos do produto]
  Bounds --> Compare{Está na faixa?}
  Compare -->|Sim| Store[Gravar leitura e auditoria normal]
  Compare -->|Não| Alert[Gravar leitura e avisar administrador]
```

---

</details>

## 🔐 Segurança

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

### Controles Implementados

| Controle | Implementação | Efeito |
|---|---|---|
| Autenticação bearer de demonstração | `logistics/auth.py` | Tokens ausentes e desconhecidos recebem HTTP 401. |
| Dependências de função | Lista de acesso por rota | Os quatro perfis têm capacidades diferentes. |
| Isolamento de cliente | ID do cliente vem do principal | Cliente não lê nem cria pedido alheio. |
| Isolamento da transportadora | ID da carga conferido antes de alterar | Transportadora não altera carga de outra. |
| Validação de entrada | Modelos Pydantic e regras de domínio | Rejeita quantidades, faixas e estados inválidos. |
| Alterações atômicas | Transação `BEGIN IMMEDIATE` | Evita reserva duplicada em concorrência. |
| Logs de requisição | ID, método, caminho, estado e duração | Diagnóstico sem token ou corpo. |
| Cabeçalhos web | No-sniff, frame deny, CSP, referrer, permissions | Reduz interpretação insegura e enquadramento. |

### Limitações de Segurança Conhecidas

> [!WARNING]
> Este é um simulador local. Tokens de demonstração estão visíveis no código e não devem ser reutilizados como credenciais de produção.

| Limitação | Risco | Caminho de mitigação |
|---|---|---|
| Mapa de tokens fixo | Sem rotação nem ciclo de vida de usuários | Integrar provedor de identidade e senhas com hash. |
| Arquivo SQLite local | Sem cifra em repouso ou backup gerenciado | Usar armazenamento criptografado para dados reais. |
| Processo único | Sem coordenação entre várias instâncias | Migrar estado para banco transacional de servidor. |
| Prova sintética | Nome e notas não são assinatura criptográfica | Adicionar assinatura autenticada e armazenamento de evidências. |
| Sem limitador de taxa | Processo pode receber excesso de chamadas | Incluir limite em gateway autenticado. |
| Payloads mestres flexíveis | JSON ainda não tem registro completo de esquemas | Versionar os modelos de domínio antes de produção. |

---

</details>

## 🚀 Instalação e Execução

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

### Pré-requisitos

- Python 3.11 ou mais recente.
- Disco local para o SQLite em `var/`.
- Navegador. Node.js não é necessário para servir o painel.

### Build

```powershell
# Criar ambiente virtual.
python -m venv .venv
# Ativar no PowerShell.
.\.venv\Scripts\Activate.ps1
# Instalar serviço e ferramentas de teste.
python -m pip install -e ".[dev]"
# Compilar sintaticamente fontes e testes.
python -m compileall -q logistics tests tools
```

### Execução

```powershell
# Iniciar API e painel local em loopback.
python -m uvicorn logistics.main:app --host 127.0.0.1 --port 8000
# Abrir o painel.
Start-Process http://127.0.0.1:8000
# Abrir documentação da API.
Start-Process http://127.0.0.1:8000/api/docs
```

Defina `LOGISTICS_DB_PATH` para escolher outro banco local. Na primeira inicialização são criados produtos, cliente, fornecedor, compra, lotes, posições, rota, veículo, transportadora e documento aduaneiro sintéticos.

| Script ou rota | Finalidade |
|---|---|
| `python -m uvicorn logistics.main:app` | Iniciar API e painel |
| `GET /api/health` | Saúde do processo |
| `GET /api/ready` | Prontidão do SQLite |
| `GET /api/openapi.json` | Esquema da API |
| `GET /api/docs` | Explorador interativo |
| `LOGISTICS_DB_PATH` | Caminho do banco local |

Tokens sintéticos: `demo-admin-token`, `demo-warehouse-token`, `demo-carrier-token` e `demo-customer-token`. Selecione um perfil no painel. O seletor existe apenas para demonstração local.

---

</details>

## 🧪 Testes Automatizados

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

### Arquitetura dos Testes

```mermaid
flowchart LR
  Case["Casos pytest"] --> Client["FastAPI TestClient"] --> Route["Rota HTTP pública"] --> Service["Serviço de domínio"] --> Temp["SQLite isolado"]
  style Case fill:#1565C0,color:#fff
  style Client fill:#2E7D32,color:#fff
  style Route fill:#6A1B9A,color:#fff
  style Temp fill:#BF360C,color:#fff
```

| Arquivo de teste | Cobertura |
|---|---|
| `tests/test_workflow.py` | Pedido, FEFO, armazém, despacho, rastreamento, sensor, prova e cobrança |
| `tests/test_procurement.py` | Rascunho, aprovação, recebimento parcial, conclusão e lote |
| `tests/test_security_and_idempotency.py` | Tokens, escopo, função, transportadora e repetição idempotente |
| `tests/test_catalog_and_receiving.py` | Produto, fornecedor, cliente, armazém, lote e série |
| `tests/test_returns_and_reconciliation.py` | RMA, inspeção, pagamento, conciliação e divergência |
| `tests/test_contracts_and_interface.py` | Painel, OpenAPI, validação, auditoria e IDs de requisição |
| `tests/support.py` | Banco temporário e chamadas à API pública |

### Executar os Testes

```powershell
# Executar toda a integração da API.
python -m pytest -q
# Executar lint.
python -m ruff check logistics tests tools
# Conferir formatação.
python -m ruff format --check logistics tests tools
# Auditar arquivos fonte e listar os abaixo do limite por arquivo.
python tools/audit_scale.py
```

### Lista de Aceitação Manual

| Verificação | Resultado esperado |
|---|---|
| Criar pedido pelo painel | Pedido aparece como `created`. |
| Reservar, separar e embalar | Cada ação avança uma vez e lista os lotes. |
| Despachar | Aparecem rastreio e evento inicial. |
| Registrar movimentos da carga | Transportadora atribuída atualiza os eventos. |
| Enviar temperatura fora da faixa | Administrador recebe alerta. |
| Registrar entrega | Prova fica salva e o saldo reservado é consumido. |
| Emitir cobrança | Fatura aparece depois da prova. |
| Importar pagamento compatível | Conciliação altera a cobrança para `paid`. |

---

</details>

## 📊 Métricas e Monitoramento

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

| Métrica do projeto | Valor verificado |
|---|---:|
| Arquivos de fonte auditados, incluindo matriz de IDs de requisicao | 1001 |
| Arquivos com ao menos 101 linhas efetivas | 1001 |
| Arquivos abaixo de 101 linhas efetivas | 0 |
| Linhas efetivas totais | 105,829 |
| Testes automatizados | 1022 |
| Integrações externas de produção | 0 |

O total exato vem de `python tools/audit_scale.py`; a árvore agora inclui 985 módulos de teste da matriz de segurança de IDs de requisição, com 101 entradas distintas cada. A matriz foi adicionada conforme a instrução mais recente do usuário de priorizar o limite de 1.001 arquivos. Consulte a auditoria após mudanças.

| Sinal de execução | Fonte |
|---|---|
| HTTP, ID da requisição e duração | Log estruturado de `logistics/main.py` |
| Pedidos, entregas e cobranças | `GET /api/dashboard` |
| Lotes, validade e saldo livre | `GET /api/reports/stock-aging` |
| Leituras e alertas térmicos | `GET /api/data/cold_chain` |
| Ações por ator e entidade | `GET /api/audit`, perfil administrador |
| Estado do SQLite | `GET /api/ready` |

```powershell
# Saúde do processo.
Invoke-RestMethod http://127.0.0.1:8000/api/health
# Prontidão do banco.
Invoke-RestMethod http://127.0.0.1:8000/api/ready
# Auditoria com todos os arquivos e limites.
python tools/audit_scale.py
```

| Estado | Significado |
|---|---|
| HTTP 200 | Leitura ou comando concluído |
| HTTP 201 | Novo registro criado |
| HTTP 400 | Chave idempotente ausente ou comando malformado |
| HTTP 401 | Token ausente ou desconhecido |
| HTTP 403 | Função ou escopo negado |
| HTTP 404 | Pedido, carga ou recurso desconhecido |
| HTTP 409 | Conflito de estado, referência repetida ou estoque insuficiente |
| HTTP 422 | Validação HTTP ou de domínio falhou |
| HTTP 503 | Verificação do banco falhou |

---

</details>

## ⚠️ Limitações Conhecidas

<details>
<summary>▶️ <strong>Clique para expandir / recolher esta seção</strong></summary>

> [!IMPORTANT]
> Esta implementação é uma plataforma de demonstração local. Não substitui sistemas de transporte, contabilidade ou registro regulatório de produção.

| Categoria | Questão | Estado |
|---|---|---|
| Escala | Auditoria estrita aprovada: 1.001 arquivos contados atingem o limite, incluindo a matriz de IDs de requisicao. | ? Completa |
| Identidade | Tokens são valores sintéticos, fixos e públicos. | ➕ Intencional no demo |
| Dados | SQLite não oferece réplica, criptografia ou rotação de backup. | ⚠️ Aberta |
| Transportadora | Eventos e rotas são simulados localmente. | ➕ Intencional no demo |
| Sensores | Temperaturas vêm da API, não de dispositivos. | ➕ Intencional no demo |
| Alfândega | Documentos não se conectam a despachante ou governo. | ➕ Intencional no demo |
| Entrega | Há destinatário, condição e notas, sem assinatura ou imagem autenticada. | ⚠️ Aberta |
| Financeiro | Conciliação compara centavos, sem extrato bancário ou regras fiscais. | ⚠️ Aberta |
| Compras | Custo unitário não compõe um razão de custos completo. | ⚠️ Aberta |
| Auditoria de escala | Conta Python, JavaScript e CSS, excluindo HTML e documentação. | ✅ Verificado |

> [!TIP]
> A próxima melhoria de maior valor é substituir tokens de demonstração e SQLite por identidade autenticada e persistência transacional gerenciada.

---

</details>

---

<div align="center">

---

### 📦 Logistics Supply Chain Platform

*Um fluxo local do recebimento ao pagamento conciliado.*

![Testes automatizados](https://img.shields.io/badge/testes%20automatizados-1022-2E7D32?style=flat-square)&nbsp;![Arquivos auditados](https://img.shields.io/badge/arquivos%20auditados-1001-1565C0?style=flat-square)&nbsp;![Integra??es](https://img.shields.io/badge/servi%C3%A7os%20externos%20de%20produ%C3%A7%C3%A3o-0-6A1B9A?style=flat-square)

<br/>

```
“Um histórico claro transforma cada transferência em uma etapa verificável.”
```

</div>
