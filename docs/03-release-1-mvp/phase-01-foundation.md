# Phase 01 — Foundation

> **Release:** MVP · **Depends on:** none · **Unlocks:** everything · **Size:** L
> Read first: `01-architecture/02-repository-structure.md`, `03-dependency-and-module-rules.md`, `04-database-conventions.md`, `02-standards/*`.

## 1. Goal
A running, tested, containerized skeleton with all cross-cutting plumbing (config, logging, errors, DB, UoW, outbox write-side, events, test harness, CI, import-boundary enforcement) so every later phase only adds business modules.

## 2. Scope
**In:** repo bootstrap, tooling, config, logging, middleware, error handling, response envelope, pagination primitives, DB/session/UoW, Alembic, shared kernel, outbox table + inline dispatcher, idempotency store, audit-log port, health endpoints, Docker Compose, test harness, CI, Makefile, AGENTS.md.
**Out (deferred):** any business module, Celery (P08), metrics endpoint (P11), tracing (P16), Redis caching (P12). Redis client + rate limiter middleware **are** in scope.

## 3. Prerequisites
macOS/Linux with Docker, `uv`, Git. Empty repository.

## 4. Work packages

### P01-WP1 — Repository bootstrap
- [x] `uv init --package --name ecommerce-backend`; rename package dir to `src/ecommerce`; `uv python pin 3.13`
- [x] Add runtime deps: `fastapi "uvicorn[standard]" pydantic pydantic-settings "sqlalchemy[asyncio]" asyncpg alembic redis "PyJWT[crypto]" argon2-cffi email-validator python-multipart structlog httpx` (Celery added in P08)
- [x] Add dev deps: `pytest pytest-asyncio pytest-cov respx ruff pyright factory-boy pre-commit import-linter testcontainers[postgres] anyio`
- [x] `pyproject.toml`: ruff (line 100), pyright strict, pytest (`asyncio_mode=auto`, markers `unit integration api contract e2e`), coverage (`fail_under=70`), import-linter config
- [x] `Makefile` targets: `install dev up down migrate revision test check lint fmt typecheck lint-imports`
- [x] `.gitignore`, `.dockerignore`, `.env.example`, `.pre-commit-config.yaml`, README quickstart
- [x] Copy blueprint to `docs/blueprint/`; `AGENTS.md` (+ `CLAUDE.md`) to root
- **Accept:** `make check` passes on the empty skeleton.

### P01-WP2 — Import boundary enforcement
- [x] `scripts/gen_import_contracts.py` generating per-module-pair forbidden contracts (see rules doc §6); contracts for layer rules and framework-free domain
- [x] `make lint-imports` wired into `make check` and CI
- **Accept:** a deliberately bad import in a scratch module fails the check (add as a test using a temp package or a documented manual check).

### P01-WP3 — Core: config, logging, constants
- [x] `core/config.py`: `Settings(BaseSettings)` grouped sub-models (app, api, security, database, redis, storage, email, payments, observability); `get_settings()` cached; env files `.env`, `.env.test`; production validator rejects default secrets
- [x] `core/logging.py`: structlog JSON/console renderer, stdlib bridge, redaction processor (passwords, tokens, authorization headers)
- [x] `core/constants.py`, `core/permissions.py` (empty enum scaffold `Permission(StrEnum)` — populated per phase)
- **Accept:** settings load from env; unit tests for validators and redaction.

### P01-WP4 — Errors, responses, pagination
- [x] `core/exceptions.py`: `AppError(code, message, status_hint, details)` + `NotFoundError`, `ConflictError`, `ForbiddenError`, `UnauthenticatedError`, `ValidationFailedError`, `InvalidStateTransitionError`, `UpstreamError`
- [x] `core/responses.py`: `Envelope[T]`, `ListEnvelope[T]`, `ok()`, `ok_list()`, `Meta`
- [x] `core/pagination.py`: `PageParams` (page, page_size ≤100), `CursorParams`, `Page[T]`, cursor encode/decode (opaque base64 of `(sort_key, id)`)
- [x] `api/errors/handlers.py` + `error_schemas.py`: map AppError/RequestValidationError/HTTPException/Exception → envelope with `request_id`
- **Accept:** API tests assert envelope for 404, 422, 409, 500; no stack trace leakage.

### P01-WP5 — Application factory & middleware
- [x] `application.py::create_app(settings)`; lifespan creates engine, session factory, Redis client → `app.state`; disposes on shutdown
- [x] `main.py`: `app = create_app()`
- [x] Middleware (`core/middleware/`): `request_id` (accept/generate, contextvar, response header), `logging` (access log with duration), `security_headers`, `rate_limit` (Redis fixed/sliding window; in-memory fallback in tests; config per route group)
- [x] CORS from settings allowlist
- [x] `api/v1/router.py` (empty aggregator); mount at `/api/v1`
- [x] Health: `/health/live`, `/health/ready` (DB `SELECT 1` + Redis ping), `/health/startup` — outside `/api/v1`
- **Accept:** `uv run uvicorn ecommerce.main:app` serves `/docs`; health endpoints tested.

### P01-WP6 — Database, session, Alembic
- [x] `infrastructure/database/base.py`: `Base` with naming convention; mixins `TimestampMixin`, `SoftDeleteMixin`, `VersionMixin`
- [x] `infrastructure/database/session.py`: async engine (pool settings), `async_sessionmaker(expire_on_commit=False)`
- [x] `infrastructure/database/types.py`: `MoneyType` helpers (`NUMERIC(14,2)`), `UTCDateTime`
- [x] `api/dependencies/database.py`: request-scoped session dependency
- [x] `alembic init --template async`; `env.py` imports `bootstrap/models_registry.py`; `compare_type=True`; naming convention applied
- [x] Initial migration `p01_wp6_baseline` (outbox, processed_events, idempotency_keys, audit_logs)
- **Accept:** `make migrate` on empty DB works; downgrade works.

### P01-WP7 — Shared kernel, UoW, events, outbox, idempotency, audit
- [x] `shared/domain`: `Entity` (id, `_events`, `record_event`, `pull_events`), `ValueObject`, `DomainEvent` base, `Money` (ADR-007), `InvalidStateTransition`
- [x] `shared/application`: `Clock` (+`SystemClock`, `FakeClock`), `new_id()`, `Actor` (user_id, roles, permissions, `anonymous()`, `require()`, `is_owner()`), `UnitOfWork` Protocol, `AuditLogger` Protocol, `EventBus` Protocol
- [x] `infrastructure/database/unit_of_work.py`: `SqlAlchemyUnitOfWork` — on commit writes collected events to `outbox_events`
- [x] `infrastructure/messaging/event_bus.py`: in-process dispatcher; `bootstrap/event_subscriptions.py` explicit registry; `OUTBOX_RELAY_MODE=inline|worker` (inline: after commit, dispatch handlers in same process with their own UoW, mark `published_at`; handlers wrapped with `processed_events` idempotency)
- [x] `infrastructure/idempotency/`: store + FastAPI dependency `idempotent(scope)` implementing the flow in DB conventions §7
- [x] `infrastructure/audit/sqlalchemy_audit_logger.py` (append-only `audit_logs`: actor, action, resource_type, resource_id, before/after JSONB, ip, request_id, at)
- [x] `bootstrap/container.py`: wires Clock, UoW factory, EventBus, AuditLogger, IdempotencyStore
- **Accept:** unit tests for Money rounding/arith, Entity events; integration tests for UoW→outbox, inline dispatch idempotency, idempotency replay/conflict.

### P01-WP8 — Docker & local infra
- [x] `deploy/docker/Dockerfile` (multi-stage, uv, non-root, one Uvicorn process) and `Dockerfile.dev`
- [x] `deploy/compose/docker-compose.yml`: postgres, redis, mailpit, minio (+ api service optional with profile)
- [x] Healthchecks, named volumes, `.env` wiring; `make up/down`
- **Accept:** `make up && make migrate && make dev` works from a clean clone.

### P01-WP9 — Test harness
- [x] `tests/conftest.py`: testcontainers Postgres (or compose DB via env), run Alembic once per session, per-test transactional session with rollback
- [x] Fixtures: `settings`, `app`, `client` (`httpx.AsyncClient`), `fake_clock`, `in_memory_email`, `fake_gateway` placeholder, `actor` factories
- [x] Sample tests: health, envelope, error handler, request-id propagation, rate limit
- **Accept:** `uv run pytest` green; coverage ≥ 70%.

### P01-WP10 — CI
- [x] `.github/workflows/ci.yml`: setup-uv → `uv sync --locked` → ruff → pyright → lint-imports → pytest (services: postgres, redis) → migration up/down check
- **Accept:** CI green on a PR.

## 5. Data model (baseline tables)
`outbox_events`, `processed_events`, `idempotency_keys`, `audit_logs` — see `04-database-conventions.md` §6–7.

## 6. API
`GET /health/live` · `GET /health/ready` · `GET /health/startup` · (OpenAPI at `/docs`, `/redoc`, `/openapi.json`; disabled/guarded in prod via setting)

## 7. Error codes introduced
Base codes from `api-conventions.md` §6.

## 8. Events
None (infrastructure only).

## 9. Definition of Done
- All WPs ticked; `make check` green locally and in CI
- Clean-clone quickstart works (README verified)
- Migration up/down verified
- Import-boundary check proven to fail on a violation
- Critical infra scenarios tested: UoW rollback writes no outbox rows; idempotency replay; duplicate inline event handling is a no-op

## 10. Open questions
_(agent appends here)_
