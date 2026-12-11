# E-commerce Backend — Master Plan

> **This is the single entry point.** Humans and AI agents start here. Every other document in this blueprint is linked from this file.

- **Product:** Production-grade e-commerce backend (API-first)
- **Style:** Modular monolith · Clean Architecture (pragmatically tiered) · Event-aware (transactional outbox)
- **Stack:** Python 3.13 · FastAPI · SQLAlchemy 2 (async) · PostgreSQL · Alembic · Redis · Celery · Pydantic v2 · UV · Pytest · Ruff · Pyright
- **Delivery rule:** Finish **Release 1 (MVP, Phases 01–11)** completely and verify it end-to-end. Only then start **Release 2 (Enhancements, Phases 12–17)**. Never optimize before the basic flow works.

---

## 1. How to use this blueprint

### For you (human)
1. Read `01-architecture/` once so you know the shape of the system.
2. Give your agent one phase at a time (see `02-standards/agent-workflow.md` for the exact kickoff prompt).
3. After each phase passes its **Definition of Done**, tick it in the tracker below and commit.

### For an AI agent
Read in this order **before writing any code**:

1. `AGENTS.md` (repo root copy of `./AGENTS.md`)
2. `01-architecture/03-dependency-and-module-rules.md`
3. `02-standards/coding-standards.md`
4. `02-standards/api-conventions.md`
5. The **phase file** you were assigned
6. Any architecture/standards file the phase file links to

Then work **work-package by work-package** (`P03-WP2`, `P03-WP3`, …). Do not start a phase whose prerequisites are unchecked.

---

## 2. Folder map

```
docs/blueprint/                      <- put this folder in your repo (AGENTS.md goes to repo root)
├── 00-MASTER-PLAN.md                <- YOU ARE HERE
├── AGENTS.md                        <- copy to repo root (also as CLAUDE.md if you use Claude Code)
│
├── 01-architecture/
│   ├── 01-system-overview.md        style, layers, stack, module tiers
│   ├── 02-repository-structure.md   full folder tree + module templates (Full vs Lite)
│   ├── 03-dependency-and-module-rules.md   import rules, module communication, import-linter
│   ├── 04-database-conventions.md   ids, money, time, constraints, UoW, outbox, concurrency recipes
│   ├── 05-domain-map.md             every module: owns / exposes / consumes / emits
│   ├── 06-core-flows.md             state machines + checkout/payment/inventory sequences
│   └── adr-log.md                   architecture decisions (ADR-001 …)
│
├── 02-standards/
│   ├── coding-standards.md          naming, typing, async, errors, reference code slice
│   ├── api-conventions.md           envelope, errors, pagination, idempotency, versioning
│   ├── security-standards.md        authn/z, secrets, uploads, webhooks
│   ├── testing-standards.md         pyramid, fixtures, coverage gates, critical scenarios
│   └── agent-workflow.md            how an agent executes a phase; prompts; guardrails
│
├── 03-release-1-mvp/                 BASIC IMPLEMENTATION (complete first)
│   ├── phase-01-foundation.md
│   ├── phase-02-identity-customers.md
│   ├── phase-03-catalog-pricing-media.md
│   ├── phase-04-inventory.md
│   ├── phase-05-cart-promotions.md
│   ├── phase-06-checkout-orders.md
│   ├── phase-07-payments-shipping.md
│   ├── phase-08-async-notifications-invoices.md
│   ├── phase-09-returns-refunds-reviews-wishlist.md
│   ├── phase-10-admin-reporting.md
│   └── phase-11-mvp-hardening-deployment.md
│
├── 04-release-2-enhancements/        OPTIMIZATION + ENHANCED VERSION (only after MVP)
│   ├── phase-12-performance-caching-search.md
│   ├── phase-13-advanced-commerce.md
│   ├── phase-14-advanced-identity-security.md
│   ├── phase-15-integrations-expansion.md
│   ├── phase-16-analytics-observability-scale.md
│   └── phase-17-extraction-readiness.md
│
└── 05-appendices/
    ├── route-inventory.md           EVERY endpoint → phase, permission, owner module
    ├── feature-coverage-matrix.md   EVERY feature from your draft → phase (nothing missed)
    ├── permissions-catalog.md       roles × permission codes
    ├── env-variables.md             config keys by phase
    └── glossary-and-open-questions.md
```

---

## 3. Phase map and dependency order

| # | Phase | Release | Depends on | Main outcome |
|---|---|---|---|---|
| 01 | Foundation | MVP | — | Running app skeleton, DB, migrations, tests, CI, Docker |
| 02 | Identity & Customers | MVP | 01 | Register/login/RBAC, profiles, addresses |
| 03 | Catalog, Pricing, Media | MVP | 02 | Products, variants, categories, brands, prices, images |
| 04 | Inventory | MVP | 03 | Stock, warehouses, reservations, movements |
| 05 | Cart & Promotions | MVP | 03, 04 | Guest/auth cart, coupons |
| 06 | Checkout & Orders | MVP | 04, 05 | Checkout session → order (PENDING_PAYMENT), order lifecycle |
| 07 | Payments & Shipping | MVP | 06 | One real gateway + fake, webhooks, shipments |
| 08 | Async backbone | MVP | 07 | Celery, outbox relay, email, invoices, scheduled jobs |
| 09 | Returns, Refunds, Reviews, Wishlist | MVP | 07, 08 | Post-purchase flows + social features |
| 10 | Admin & Reporting | MVP | 09 | Dashboard, audit logs, core reports |
| 11 | MVP hardening & deployment | MVP | 10 | Security/load/e2e checks, prod Docker, CI/CD, runbooks |
| 12 | Performance, caching, search | R2 | 11 | Redis caching, search module, related items |
| 13 | Advanced commerce | R2 | 11 | Price lists, BOGO, backorders, transfers, exchanges |
| 14 | Advanced identity & security | R2 | 11 | MFA, social login, suspicious-login detection |
| 15 | Integrations expansion | R2 | 11 | More gateways/couriers, SMS/push, image pipeline, CDN |
| 16 | Analytics, observability, scale | R2 | 12 | Read models, OpenTelemetry, load/capacity work |
| 17 | Extraction readiness | R2 (optional) | 16 | Prove module boundaries; extract a service if needed |

Phases 12–15 are independent of each other and may be done in any order once Phase 11 is green.

---

## 4. Progress tracker

Update this after every phase. A phase is done **only** when its Definition of Done is fully satisfied.

### Release 1 — MVP
- [ ] Phase 01 — Foundation
- [ ] Phase 02 — Identity & Customers
- [ ] Phase 03 — Catalog, Pricing, Media
- [ ] Phase 04 — Inventory
- [ ] Phase 05 — Cart & Promotions
- [ ] Phase 06 — Checkout & Orders
- [ ] Phase 07 — Payments & Shipping
- [ ] Phase 08 — Async backbone
- [ ] Phase 09 — Returns, Refunds, Reviews, Wishlist
- [ ] Phase 10 — Admin & Reporting
- [ ] Phase 11 — MVP hardening & deployment

**MVP exit gate:** a customer can register → browse → add to cart → apply coupon → check out → pay → receive email + invoice → see shipment → request a return → get a refund, and an admin can operate every step. The `tests/e2e/test_purchase_flow.py` suite proves it.

### Release 2 — Enhancements
- [ ] Phase 12 — Performance, caching, search
- [ ] Phase 13 — Advanced commerce
- [ ] Phase 14 — Advanced identity & security
- [ ] Phase 15 — Integrations expansion
- [ ] Phase 16 — Analytics, observability, scale
- [ ] Phase 17 — Extraction readiness (optional)

---

## 5. What I changed from your draft (and why)

Your draft is strong. These are the places where, as architect, I tightened it so agents cannot drift or get stuck.

| # | Your draft | This blueprint | Why |
|---|---|---|---|
| 1 | `api/v1/endpoints/` **and** `modules/*/presentation/router.py` | Routers live **only** in modules; `api/v1/router.py` just aggregates | Two places for endpoints guarantees agents create both |
| 2 | Full Clean Architecture + mappers for every module | **Two tiers:** *Full* (orders, checkout, inventory, payments, promotions, cart, returns, identity) and *Lite* (catalog, customers, wishlist, reviews, media, …) | Mapping layers for CRUD modules triples code with no benefit. See ADR-002 |
| 3 | `categories/` separate from `catalog/` | Categories + brands live **inside** `catalog/` | Product↔category is a tight two-way relation; separate modules would create circular imports |
| 4 | `refunds/` separate module | Refund **execution** lives in `payments/`; `returns/` triggers it | A refund is a gateway operation on a payment; splitting causes cross-module payment writes |
| 5 | `POST /orders` public route | **Removed.** Orders are created only by `POST /checkout/sessions/{id}/confirm` | Two ways to create an order = duplicate-order bugs |
| 6 | Admin module owns admin endpoints | Each module owns its own admin router; `admin/` only owns dashboard, reports, audit-log reads | Prevents duplicated business logic in a god module |
| 7 | Outbox + Celery introduced late | Outbox **write side** and in-process dispatcher built in Phase 01; Celery relay in Phase 08 | Identity→Customers needs events from Phase 02 |
| 8 | Celery (sync) + async SQLAlchemy | Kept, with a defined bridge (`run_async`) and own engine per worker. See ADR-006 | Known friction point; agents must not improvise |
| 9 | Search as its own module early | MVP search = PostgreSQL full-text inside catalog; `search/` module in Phase 12 | Don't build an index pipeline before you have products |
| 10 | MFA, social login, SMS, multi-gateway in early phases | Moved to Release 2 | Not needed for a complete basic store |
| 11 | No import-boundary enforcement | **import-linter** contracts added in Phase 01 | Rules agents can't break silently |
| 12 | Money as `Decimal` in tables | Kept; plus a `Money` value object with currency and one rounding policy | Single place for money math |

---

## 6. Open decisions (defaults are pre-selected — override before Phase 01 if needed)

Full list in `05-appendices/glossary-and-open-questions.md`. The ones that change code:

| ID | Question | Default used by this blueprint |
|---|---|---|
| D-01 | Primary payment gateway for MVP | **Razorpay** behind a `PaymentGateway` port, plus a `FakeGateway` for dev/tests |
| D-02 | Currency model | Single store currency (`INR`) in MVP; schema carries a currency code everywhere |
| D-03 | Tax | Simple configurable rate table (GST-style); real tax engine deferred |
| D-04 | Token delivery | `Authorization: Bearer` access JWT + opaque rotating refresh token in body; cookie mode optional later |
| D-05 | Email provider | SMTP (Mailpit in dev) behind an `EmailSender` port |
| D-06 | Object storage | S3-compatible (MinIO in dev) |
| D-07 | Invoice PDFs | ReportLab (fewest system dependencies); agent must record choice in ADR log |
| D-08 | Single vs multi-tenant | **Single-tenant** store |

---

## 7. Golden rules (the 10 that matter most)

1. Business logic never lives in a route handler.
2. Domain code never imports FastAPI, SQLAlchemy, Redis or Celery.
3. Modules talk only through `contracts.py` and events — never through each other's tables or repositories.
4. One `AsyncSession` per request/unit of work; never shared across concurrent tasks.
5. Every schema change is an Alembic migration.
6. Money is `Decimal` + currency; never `float`.
7. Every external call has a timeout; every webhook is signature-verified and idempotent.
8. Every use case starts with an authorization check.
9. Every phase ships with unit + integration + API tests.
10. No new library without a recorded reason in `adr-log.md`.
