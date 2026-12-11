# Phase 16 — Analytics, Observability & Scale

> **Release:** 2 · **Depends on:** 12 · **Size:** L

## 1. Work packages
- [ ] **P16-WP1 Analytics read models:** `analytics` module consumes events into denormalized tables (`daily_sales`, `product_performance`, `customer_cohorts`, `funnel_events`, `cart_abandonment`), idempotent projections + `scripts/rebuild_analytics.py` (replay from outbox archive / source tables); reports in `/admin/reports/*` switch to read models where faster; new reports: conversion funnel, abandoned cart rate, cohort retention, acquisition by source (UTM captured at registration/cart)
- [ ] **P16-WP2 Read replica support:** `READ_REPLICA_URL`, read-only session factory used by reports/analytics/search; replica-lag awareness (no read-after-write on replica)
- [ ] **P16-WP3 OpenTelemetry:** traces across API → DB → Redis → HTTP clients → Celery (context propagation through outbox/task headers); OTLP exporter via `OTEL_EXPORTER_OTLP_ENDPOINT`; sampling policy; exemplar linking from metrics
- [ ] **P16-WP4 Dashboards & alerts:** Grafana dashboards (RED metrics per route, DB, queue depth, outbox lag, payment success rate), alert rules (error rate, p95, outbox backlog age, webhook failures, reservation expiry spikes); SLOs documented (`docs/deployment/slo.md`)
- [ ] **P16-WP5 Scale work (only if measured):** pgbouncer, partitioning for `stock_movements`/`audit_logs`/`outbox_events` (time-based), archival job, table bloat/vacuum tuning, queue separation & autoscaling workers, multiple API replicas behind LB, rate limits per tenant/API key
- [ ] **P16-WP6 Resilience:** circuit breakers/bulkheads on gateway & courier clients, retry budgets, load shedding, chaos experiments in staging (DB failover, Redis loss, worker kill) with documented outcomes

## 2. Definition of Done
Dashboards live in staging · trace of a full purchase visible end-to-end · analytics rebuild reproduces identical numbers · load test shows target headroom (documented 2× expected peak).

## 3. Open questions
_(agent appends here)_
