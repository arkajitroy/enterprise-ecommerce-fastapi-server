# 01 — System Overview

## 1. Goals
- Complete e-commerce backend, not CRUD demos.
- Strict separation of business logic, infrastructure and HTTP.
- Strongly typed, validated at the boundary, async end to end.
- Testable without real DB/network for business rules.
- Scalable to independently deployable services **if** the business needs it.
- Navigable by AI agents: predictable folders, predictable names, enforced boundaries.

## 2. Architecture style
**Modular monolith** (one deployable API + one worker deployable, one PostgreSQL database) with **Clean/Hexagonal layering inside each module**.

```
                ┌────────────────────────────── API process (FastAPI) ──────────────────────────────┐
HTTP client ──► │ middleware → router (thin) → use case → domain ◄── ports ◄── infrastructure adapters │
                └───────────────────────────────────────┬───────────────────────────────────────────┘
                                                        │ same DB transaction
                                              ┌─────────▼─────────┐
                                              │ PostgreSQL        │  business tables + outbox_events
                                              └─────────┬─────────┘
                                                        │ relay (Phase 08)
                ┌────────────── Worker process (Celery) ▼ ─────────────────────────┐
                │ outbox relay → event handlers → email / invoice / cleanup / jobs │
                └───────────────────────────────────────────────────────────────────┘
                Redis: cache, rate limits, Celery broker (never the source of truth)
```

## 3. Layers

| Layer | Contains | Must NOT contain |
|---|---|---|
| Presentation | Routers, request/response schemas, dependencies, middleware | Business rules, SQL |
| Application | Use cases, commands/queries, DTOs, ports (Protocols), transaction boundary | HTTP objects, ORM models |
| Domain | Entities, value objects, enums, domain events, domain exceptions, policies | FastAPI, SQLAlchemy, Redis, Celery |
| Infrastructure | SQLAlchemy models/repos, mappers, Redis, gateways, storage, email adapters | Business decisions |

Dependencies point **inward**: presentation → application → domain; infrastructure → application/domain (implements ports).

## 4. Module tiers (pragmatic Clean Architecture)

| Tier | Meaning | Modules |
|---|---|---|
| **Full** | Separate domain entities + ORM models + mappers; rich invariants and state machines live in domain | `identity`, `cart`, `checkout`, `orders`, `inventory`, `payments`, `promotions`, `returns` |
| **Lite** | No separate domain entity or mapper. Repository returns DTOs built from ORM rows. Rules live in use cases. Domain folder only holds enums, value objects, exceptions | `customers`, `catalog` (incl. categories, brands), `pricing`, `media`, `wishlist`, `reviews`, `shipping`, `notifications`, `search`, `analytics`, `admin` |

A Lite module may be promoted to Full when its rules grow (record an ADR). Routers, use cases, authorization, and boundaries are **identical** in both tiers — only the persistence mapping differs.

## 5. Technology stack

| Area | Technology | Phase introduced | Notes |
|---|---|---|---|
| Language | Python 3.13 | 01 | pinned via `uv python pin 3.13` |
| Packaging | UV | 01 | commit `uv.lock` |
| Web | FastAPI + Uvicorn | 01 | one Uvicorn process per container in prod |
| Validation/config | Pydantic v2, pydantic-settings | 01 | schemas only at boundaries |
| DB | PostgreSQL + SQLAlchemy 2 async + asyncpg | 01 | |
| Migrations | Alembic (async template) | 01 | |
| Cache / rate limit | Redis | 01 (client), 12 (caching) | |
| Background | Celery + Celery Beat (Redis broker) | 08 | RabbitMQ only if justified later |
| Auth | PyJWT, argon2-cffi | 02 | |
| Storage | S3-compatible (MinIO dev) | 03 | boto3/aioboto3 — record in ADR |
| Email | SMTP (Mailpit dev) | 08 | |
| Logging | structlog | 01 | JSON in prod |
| Metrics | prometheus-client | 11 | |
| Tracing | OpenTelemetry | 16 | |
| Testing | pytest, pytest-asyncio, pytest-cov, respx, factory-boy, testcontainers | 01 | |
| Quality | Ruff, Pyright (strict), import-linter, pre-commit | 01 | |
| Infra | Docker, Docker Compose, GitHub Actions | 01 / 11 | |

**Deliberately not in MVP:** Kafka, RabbitMQ, Elasticsearch/OpenSearch, Kubernetes, distributed tracing backend, GraphQL, microservices.

## 6. Request lifecycle

1. Middleware: request-id → structured logging → security headers → rate limit.
2. Router: validates input (Pydantic), resolves `Actor` from token, builds a command/query.
3. Use case: authorizes, opens Unit of Work, loads aggregates through repository ports, calls domain methods, saves, collects domain events → outbox rows, commits.
4. Router maps the DTO/result to a response schema and the standard envelope.
5. After commit (Phase 08+) the outbox relay delivers events to handlers/workers.

## 7. Cross-cutting concerns and where they live

| Concern | Location |
|---|---|
| Settings | `core/config.py` |
| Errors (base) | `core/exceptions.py`; module-specific errors in `modules/<m>/domain/exceptions.py` |
| Error → HTTP mapping | `api/errors/handlers.py` |
| Response envelope, pagination | `core/responses.py`, `core/pagination.py` |
| Auth dependency | `api/dependencies/authentication.py` |
| Permission catalog | `core/permissions.py` |
| Clock, IdGenerator, UnitOfWork, EventBus ports | `shared/application/` |
| Money, Entity, ValueObject, DomainEvent | `shared/domain/` |
| Audit logging port | `shared/application/audit.py` (impl in `infrastructure/audit/`) |
| Idempotency store | `infrastructure/idempotency/` |
