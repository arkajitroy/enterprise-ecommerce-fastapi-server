# Phase 11 — MVP Hardening & Deployment

> **Release:** MVP (exit gate) · **Depends on:** 10 · **Unlocks:** Release 2 · **Size:** L
> Read first: `security-standards.md` (all), `testing-standards.md` §4–5.

## 1. Goal
Prove the MVP is production-ready: secure, observable at a basic level, load-tested, deployable and recoverable. No new business features.

## 2. Scope
**In:** security review & fixes, dependency audit, rate-limit tuning, e2e journeys, baseline load tests, basic metrics endpoint, error monitoring hook, production Docker images & compose, CI/CD deploy workflow, backup/restore procedure, runbooks, release checklist, API documentation polish.
**Out (→16):** distributed tracing, SLO dashboards, autoscaling, chaos testing.

## 3. Prerequisites
Phases 01–10 DoD, MVP routes all implemented (check `route-inventory.md` has no MVP row unchecked).

## 4. Work packages

### P11-WP1 — Security pass
- [ ] Walk `security-standards.md`; produce `docs/development/security-review.md` with pass/fail per item
- [ ] Verify: secure headers, CORS allowlist, request body size limits, password/token handling, no secrets in logs (log-scan test), upload validations, webhook signature tests, OpenAPI disabled or protected in prod, `extra="forbid"` on request schemas
- [ ] Authorization sweep tests: for every route, unauthenticated → 401, wrong role → 403, other-user resource → 404 (parametrized from OpenAPI)
- [ ] Dependency audit in CI (`pip-audit` or equivalent) + Renovate/Dependabot config
- [ ] Fix all high findings; document accepted risks

### P11-WP2 — Reliability checks
- [ ] Graceful shutdown (lifespan drains; Uvicorn `--timeout-graceful-shutdown`), worker `SIGTERM` warm shutdown verified
- [ ] Timeouts verified on every outbound client; DB statement/idle-in-transaction timeouts configured
- [ ] Connection pool math documented (`docs/deployment/capacity.md`)
- [ ] Chaos-lite tests: DB down → `/health/ready` fails & API returns 503 envelope; Redis down → rate limiter degrades per policy (documented); gateway down → payment retryable

### P11-WP3 — E2E & load baseline
- [ ] `tests/e2e/test_purchase_flow.py` complete: happy path, payment failure + retry, cancel before payment, cancel after payment (refund), return + refund, coupon usage, guest cart merge
- [ ] Load test (Locust or k6; record choice) in `tests/load/`: browse, search, cart, checkout; document baseline (p50/p95/p99, RPS, error rate) in `docs/deployment/load-baseline.md`
- [ ] Fix top 3 bottlenecks only if they violate the targets: p95 < 300 ms for reads, < 800 ms for checkout confirm at 50 RPS on reference hardware (adjust targets in doc)

### P11-WP4 — Observability (basic)
- [ ] `GET /metrics` (prometheus-client; restricted by network/allowlist or token): request count/latency by route template, DB pool gauges, outbox backlog gauge, Celery queue length gauge, business counters (orders created/paid, payment failures)
- [ ] Error monitoring hook (Sentry SDK optional via `SENTRY_DSN`)
- [ ] Log fields verified: `request_id`, `user_id`, `order_id`; propagate request ID API → outbox → worker logs

### P11-WP5 — Production packaging & CI/CD
- [ ] Production `Dockerfile` (multi-stage, slim, non-root, healthcheck, no dev deps), separate commands for `api`, `worker`, `beat`, `migrate`
- [ ] `deploy/compose/docker-compose.prod.yml` (api, worker, beat, postgres/redis as external or services), nginx reverse proxy config (TLS termination, gzip, request limits, headers)
- [ ] `.github/workflows/deploy.yml`: build → test → push image → run migrations → deploy → smoke test (`/health/ready`) → rollback instruction
- [ ] Zero-downtime migration policy documented (expand → deploy → contract)
- [ ] `.env.production.example`, secrets checklist

### P11-WP6 — Backup, recovery, runbooks
- [ ] `docs/deployment/backup-restore.md`: PostgreSQL logical + WAL/PITR guidance, object storage versioning, **restore drill executed once and recorded**
- [ ] Runbooks (`docs/deployment/runbooks/`): payment webhook backlog, stuck orders, outbox dead events, inventory discrepancy, Redis outage, rollback, rotating secrets
- [ ] `docs/deployment/release-checklist.md`

### P11-WP7 — Docs polish
- [ ] README (quickstart, architecture, commands), OpenAPI tags/descriptions reviewed, Postman/Bruno/HTTPie collection generated from OpenAPI, ADR log reviewed, tracker updated

## 5. Definition of Done (MVP exit gate)
- [ ] Every row in `route-inventory.md` marked MVP is implemented and tested
- [ ] `tests/e2e/test_purchase_flow.py` green in CI
- [ ] Security review document complete; no open high findings
- [ ] Load baseline recorded
- [ ] Production image builds; deploy workflow dry-run succeeded; restore drill recorded
- [ ] Coverage gate ≥ 85% overall, domain ≥ 95%
- [ ] Tracker in `00-MASTER-PLAN.md` fully ticked for Release 1 → **tag `v1.0.0`**

## 6. Open questions
_(agent appends here)_
