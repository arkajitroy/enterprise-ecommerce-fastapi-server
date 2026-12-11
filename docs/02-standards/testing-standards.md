# Testing Standards

## 1. Pyramid & layout

| Type | Location | Marker | Uses | Speed |
|---|---|---|---|---|
| Unit | `tests/unit/<module>/` | `unit` | fakes/in-memory repos; no DB, no network | ms |
| Integration | `tests/integration/` | `integration` | real PostgreSQL (testcontainers or compose), real repositories, Alembic-migrated schema | s |
| API | `tests/api/` | `api` | `httpx.AsyncClient` against the app, real DB, fake gateways/email | s |
| Contract | `tests/contract/` | `contract` | provider adapters vs recorded/mocked HTTP (RESPX) | s |
| E2E | `tests/e2e/` | `e2e` | complete purchase journeys | s–min |

## 2. Rules
- Every use case: ≥ 1 happy-path and ≥ 1 failure-path **unit** test.
- Every repository with non-trivial SQL: integration test (including constraints and concurrency).
- Every route: API test for success, validation error, 401, 403, and ownership (404) where applicable.
- Domain entities with state machines: parametrized test for every legal and illegal transition.
- No `sleep`; use injected `Clock` (FakeClock) and deterministic IDs where helpful.
- Tests are independent: per-test transaction rollback or truncate; no ordering dependence.
- Factories via `factory-boy` in `tests/factories/`; shared fixtures in `tests/fixtures/` and `conftest.py`.

## 3. Test infrastructure (Phase 01)
- `pytest-asyncio` in auto mode; session-scoped DB container; function-scoped transactional session fixture.
- `app` fixture with dependency overrides for: Clock, EmailSender (in-memory), PaymentGateway (FakeGateway), Storage (in-memory).
- `authenticated_client(role=...)` helper fixtures: `customer_client`, `admin_client`, etc.

## 4. Coverage gates
Start at 70% overall in Phase 01; raise by 5 each phase to 85%. Domain packages target ≥ 95%. CI fails below the current gate.

## 5. Critical scenarios (must exist before MVP exit)

| Scenario | Phase |
|---|---|
| Refresh-token reuse revokes the family | 02 |
| Customer cannot read another customer's address/order | 02, 06 |
| Concurrent reserve of last item → exactly one wins | 04 |
| Reservation expiry releases stock | 04, 08 |
| Coupon usage limit under concurrency | 05 |
| Product archived while in cart | 05 |
| Duplicate confirm with same Idempotency-Key | 06 |
| Price changed between quote and confirm | 06 |
| Duplicate / out-of-order webhook | 07 |
| Payment success but client timeout | 07 |
| Payment fails after reservation → retry / expiry | 07 |
| Worker retries completed task → no duplicate side effects | 08 |
| Return against ineligible order | 09 |
| Refund exceeds paid amount rejected | 09 |
| Full purchase journey incl. return and refund | 11 |

## 6. Commands
`uv run pytest -m unit` · `-m integration` · `-m "api or e2e"` · `uv run pytest --cov=ecommerce --cov-fail-under=<gate>`
`make check` = ruff check + ruff format --check + pyright + lint-imports + pytest.
