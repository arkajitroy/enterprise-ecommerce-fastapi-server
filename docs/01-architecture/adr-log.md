# Architecture Decision Log

Format: **Status · Context · Decision · Consequences**. Agents append new ADRs here (never silently deviate). Next number: ADR-012.

## ADR-001 — Modular monolith first
**Accepted.** Context: 20 domains, small team, AI-agent implementation. Decision: one API deployable + one worker deployable, one PostgreSQL DB, strict module boundaries. Consequences: no network hops/distributed transactions; boundaries enforced by import-linter so extraction is possible later (Phase 17).

## ADR-002 — Pragmatic Clean Architecture (Full vs Lite tiers)
**Accepted.** Context: full domain/ORM/mapper split on every module triples code for CRUD-like modules. Decision: Full tier for rule-heavy modules, Lite tier for the rest (see 01-system-overview §4). Consequences: less boilerplate; promotion path Lite→Full recorded via ADR. Routers/use-cases/authorization identical in both tiers.

## ADR-003 — Async SQLAlchemy 2.x with asyncpg
**Accepted.** Decision: async engine/session, `expire_on_commit=False`, one session per request/UoW, never shared across tasks. Consequences: all repositories are `async`; blocking libraries must run in a thread (`anyio.to_thread`).

## ADR-004 — Authentication: short-lived JWT + rotating opaque refresh token
**Accepted.** Decision: access JWT (15 min, claims: `sub`, `sid`, `jti`, `roles`, `iat`, `exp`, `iss`); refresh token = 256-bit random, stored as SHA-256 hash with `family_id`; rotation on every refresh; reuse of a rotated token revokes the whole family. Passwords: Argon2id. Permissions resolved server-side from roles (cached in Redis ≤ 60 s, Phase 12; DB in MVP). Consequences: logout = revoke session; access tokens are not individually revocable except via `sid` denylist check (Redis) — acceptable 15-min window.

## ADR-005 — Events via transactional outbox; in-process first
**Accepted.** Decision: aggregates collect events; UoW writes `outbox_events` in the same transaction; Phase 01 dispatches inline after commit, Phase 08 switches to a Celery-driven relay (`SKIP LOCKED`). At-least-once delivery; idempotent handlers. No Kafka/RabbitMQ. Consequences: no lost events; consumers must tolerate duplicates.

## ADR-006 — Celery with async use cases via `run_async`
**Accepted.** Context: Celery tasks are sync; use cases are async. Decision: `workers/async_bridge.py` exposes `run_async(coro)` that runs on a persistent per-process event loop; each worker process creates its **own** async engine on `worker_process_init`; task bodies stay thin (load IDs → call use case). Prefork pool, `acks_late=True`, `task_reject_on_worker_lost=True`. Consequences: one known bridge; agents must not call `asyncio.run` per task or share sessions. Alternative (Taskiq/ARQ) is rejected for now to match the draft; revisit if the bridge causes issues.

## ADR-007 — Money
**Accepted.** `Money(amount: Decimal, currency: str)` in `shared/domain/money.py`; DB `NUMERIC(14,2)` + `CHAR(3)`; `ROUND_HALF_UP`; arithmetic only between same currency; API serialises amounts as **strings** (`"1499.00"`).

## ADR-008 — Identifiers
**Accepted.** UUID PKs via `new_id()`; public human-readable numbers for orders (`ORD-YYYYMMDD-XXXXXX`) and invoices; slugs for products/categories/brands.

## ADR-009 — Admin API ownership
**Accepted.** Each module owns its `/admin/...` router (`presentation/admin_router.py`). `admin/` module owns only dashboard, reports and audit-log reads. Catalog-style resources (products, categories, brands, promotions, warehouses, media) keep permission-guarded writes on their own prefix.

## ADR-010 — Search progression
**Accepted.** MVP: PostgreSQL FTS (`tsvector` generated column + GIN, `pg_trgm` for fuzzy) inside catalog listing. Phase 12: `search/` module with an index table + `SearchIndex` port. OpenSearch only if measured need.

## ADR-011 — Payments: adapter-first, webhook is truth
**Accepted.** `PaymentGateway` Protocol with `RazorpayGateway` and `FakeGateway`. Order/payment success only via verified webhook or server-side gateway status fetch. No card data stored. Provider payloads stored in `payment_transactions.raw` (JSONB, PII-scrubbed).

<!-- Append new ADRs below. -->
