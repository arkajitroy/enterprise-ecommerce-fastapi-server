# Phase 17 — Extraction Readiness (optional)

> **Release:** 2 · **Depends on:** 16 · **Do this only when the business needs independent scaling/ownership.**

## 1. Goal
Prove modules can be extracted without rewriting, and extract at most one candidate (typically `payments`, `notifications` or `search`).

## 2. Work packages
- [ ] **P17-WP1 Boundary audit:** generate module dependency graph from import-linter; verify it matches `05-domain-map.md`; list synchronous contracts crossing the candidate boundary
- [ ] **P17-WP2 Data ownership audit:** confirm candidate's tables have no foreign keys into other modules (replace with soft references + validation via contract); schema-per-module migration (separate Alembic branch/schema)
- [ ] **P17-WP3 Contract → API:** expose candidate's `contracts.py` as an internal HTTP/gRPC API with the same Protocol (client adapter implements the Protocol); versioned, authenticated service-to-service (mTLS or signed tokens), timeouts/retries/circuit breaker
- [ ] **P17-WP4 Events → broker:** replace in-DB outbox relay for this boundary with a real broker (RabbitMQ/Kafka — ADR with justification); preserve idempotency and ordering guarantees per aggregate
- [ ] **P17-WP5 Extract & deploy:** separate repo/package or folder + Dockerfile; dual-run period with shadow traffic; rollback plan
- [ ] **P17-WP6 Decide:** keep as service or fold back; record in ADR with measured benefits

## 3. Definition of Done
Candidate runs as an independent deployable with unchanged public API; e2e suite green against the split topology; operational runbook added.

## 4. Open questions
_(agent appends here)_
