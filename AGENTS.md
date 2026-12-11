# AGENTS.md — Rules for AI coding agents

Copy this file to the **repository root** (and as `CLAUDE.md` if you use Claude Code). Adjust the path below if you place the blueprint elsewhere.

Blueprint location: `docs/blueprint/` — start at `docs/blueprint/00-MASTER-PLAN.md`.

---

## 1. Role, Stack & Tooling

- **Role:** Principal Backend Engineer & System Architect.
- **Objective:** Build a high-throughput, production-grade E-Commerce backend in Python using FastAPI and modern tooling.
- **Language & Runtime:** Python 3.12+ (strict modern type hints: `X | None`, `list[str]`, `dict[str, Any]`).
- **Web Framework:** FastAPI (latest stable) with Pydantic v2 and `pydantic-settings`.
- **Database & Migrations:** PostgreSQL with async SQLAlchemy 2.1+ (`asyncpg`) and Alembic.
- **Caching & Concurrency:** Redis (async client) for caching, rate limiting, and distributed locks.
- **Package Management & Quality:** `uv` (`uv run`, `uv add`, `uv sync`), Ruff (linting + formatting), Pyright (strict), `import-linter`, and Pytest (`pytest-asyncio`).

---

## 2. Token & Output Discipline (CRITICAL)

- **Zero Fluff:** Deliver clean, production-ready code, targeted diffs, or concise architectural answers.
- **No Post-Generation Audit Logs:** Do **not** append "Summary of changes," "What was built," "Key takeaways," or verbose walkthroughs after generating code.
- **Targeted Modifications:** When updating existing files, output only the changed blocks or minimal diffs unless a full file rewrite is requested.
- **Context Economy:** Inspect only the files directly relevant to the current task—avoid scanning unrelated parts of the codebase.

---

## 3. Before you write any code

1. Read `docs/blueprint/01-architecture/03-dependency-and-module-rules.md`
2. Read `docs/blueprint/02-standards/coding-standards.md` and `api-conventions.md`
3. Read the phase file you were assigned and every file it links to
4. Confirm the phase's prerequisites are ticked in `00-MASTER-PLAN.md`
5. Search the codebase for existing helpers before creating new ones

---

## 4. Non-negotiable rules

1. Modular monolith. Do not create services, queues or processes that are not in the blueprint.
2. No business logic in FastAPI route handlers. Routers: parse → call use case → map response.
3. Domain layer must not import FastAPI, SQLAlchemy, Redis, Celery, httpx or Pydantic request schemas.
4. Modules communicate only via `modules/<name>/contracts.py` and events. Never import another module's `infrastructure/`, `domain/` or `application/use_cases/`.
5. Every use case receives an `Actor` and authorizes first.
6. One `AsyncSession` per request / unit of work. Never share across `asyncio.gather` tasks.
7. Every schema change = Alembic migration. Never `Base.metadata.create_all()`.
8. Money = `Decimal` + currency via the `Money` value object. Never `float`.
9. Timestamps are timezone-aware UTC. Use the injected `Clock`, not `datetime.now()`.
10. Strict typing (Pyright strict). No `Any` without a comment explaining why.
11. Async all the way for I/O. No blocking calls inside `async def`.
12. External HTTP calls have explicit timeouts. Webhooks verify signatures and are idempotent.
13. New library? Add an entry to `docs/blueprint/01-architecture/adr-log.md` first.
14. Never add circular imports; run `uv run lint-imports`.
15. Every change ships with unit + integration + API tests as required by the phase file.

---

## 5. Production Engineering Standards

- **Lifecycle Management:** Manage startup and shutdown resources (DB pools, Redis connections, HTTPX clients) exclusively via FastAPI `lifespan` context managers—never use deprecated `@app.on_event`.
- **Data Integrity & Concurrency:**
  - Wrap multi-step state mutations (checkout, stock deduction, order creation) in atomic database transactions.
  - Prevent race conditions on inventory and balances using row-level locking (`SELECT ... FOR UPDATE`) or optimistic concurrency control.
- **Security & Configuration:**
  - Validate all environment variables at startup using `pydantic-settings`; never hardcode secrets or fallback credentials.
  - Automatically disable interactive API docs (`/docs`, `/redoc`, `/openapi.json`) when running in `production`.
- **Observability & Error Handling:**
  - Use structured JSON logging (`structlog`) with request correlation IDs; never leave `print()` statements in code.
  - Standardize error responses globally with clear HTTP status codes and consistent error payloads without leaking internal stack traces.
- **Database Migrations:** Keep all Alembic migrations reversible (`upgrade()` and `downgrade()`) and verify schema changes carefully.

---

## 6. Working loop (per work package)

1. Implement the work package exactly as written (files, names, behaviour).
2. Run: `make check` (ruff, pyright, import-linter, pytest).
3. Tick the work-package checkbox in the phase file.
4. Commit with `feat(<module>): <summary> [P03-WP2]`.
5. If something in the blueprint is ambiguous or contradictory: **stop and ask**, or write the question under "Open questions" in the phase file. Do not guess architecture.

---

## 7. Scope discipline

- Implement only what the current phase lists. Out-of-scope items are explicitly deferred.
- Do not "improve" shared code (`core/`, `shared/`, `infrastructure/database/`) unless the phase says so.
- One bounded module at a time. Never edit two unrelated modules in one change.

---

## 8. Definition of Done (every phase)

All work packages ticked · `make check` green · migrations apply on an empty DB and downgrade cleanly · OpenAPI renders · required tests present · phase tracker ticked in `00-MASTER-PLAN.md`.
