# Phase 08 — Async Backbone, Notifications & Invoices

> **Release:** MVP · **Depends on:** 07 · **Unlocks:** 09, 10 · **Size:** L
> Read first: ADR-005, ADR-006, `04-database-conventions.md` §6.

## 1. Goal
Move side effects off the request path: switch the outbox to a real worker-driven relay, run scheduled jobs, send transactional emails, and generate invoice PDFs.

## 2. Scope
**In:** Celery app + worker + beat, async bridge, outbox relay (SKIP LOCKED) with retries/dead-letter, task conventions (idempotent, retries with backoff+jitter), `notifications` module (email channel, templates, history, retry), SMTP adapter (Mailpit dev), invoice generation (PDF to object storage) + `GET /orders/{id}/invoice`, all scheduled jobs defined in earlier phases, request-ID propagation to tasks, Flower (optional, dev profile).
**Out (→15):** SMS and push providers, DB-managed templates, notification preference center beyond marketing opt-in, i18n of templates.

## 3. Prerequisites
Phase 07 DoD · Redis & Mailpit running.

## 4. Work packages

### P08-WP1 — Celery app & async bridge
- [ ] `uv add "celery[redis]"`; `workers/celery_app.py` (JSON serializer, `acks_late`, `task_reject_on_worker_lost`, time limits, queues: `default`, `outbox`, `email`, `documents`, `maintenance`)
- [ ] `workers/async_bridge.py`: `run_async(coro)` on a persistent per-process loop; per-process engine created in `worker_process_init`, disposed on shutdown (ADR-006)
- [ ] Base task class: binds `request_id`, structured logging, retry policy (`autoretry_for` retryable errors, exponential backoff + jitter, max retries), permanent errors don't retry
- [ ] `make worker`, `make beat`; compose services `worker`, `beat`
- **Accept:** sample task using a real use case with a DB session passes an integration test (eager mode + one real-broker smoke test).

### P08-WP2 — Outbox relay (worker mode)
- [ ] `outbox_tasks.relay_outbox`: batch `SELECT ... FOR UPDATE SKIP LOCKED` unpublished rows ready by `available_at`; dispatch each to subscribed handlers (each handler runs as its own UoW with `processed_events` idempotency); mark published; on failure increment attempts, set `available_at` with backoff; at `max_attempts` mark dead and emit alert log
- [ ] Beat schedule every 5 s (configurable); `OUTBOX_RELAY_MODE=worker` becomes default outside tests; admin endpoint for dead events lands in P10
- [ ] Cleanup of published rows older than retention (`cleanup_tasks`)
- **Accept:** killing a worker mid-batch loses nothing; two relays never double-process a row; duplicate delivery is harmless.

### P08-WP3 — Notifications module (Lite)
- [ ] Tables `notifications (id, channel, recipient, template, subject, payload JSONB, status QUEUED|SENT|FAILED|SKIPPED, attempts, last_error, sent_at, related_type/id)`, `notification_templates` (seed from files; DB editing in R2)
- [ ] `EmailSender` SMTP adapter (aiosmtplib or Celery-side smtplib — record choice), Jinja2 templates in `modules/notifications/templates/` (HTML + text) with base layout
- [ ] Handlers (idempotent by `(template, related_id)`): `UserRegistered`→verify-email, password-reset requested, `OrderCreated`→order received, `OrderPaid`→confirmation, `PaymentFailed`, `ShipmentShipped`, `ShipmentDelivered`, `OrderCancelled`, `RefundSucceeded` (P09), `ReturnApproved/Rejected` (P09), low-stock → admin email
- [ ] Respect `marketing_emails` for promotional templates only; transactional always sent
- [ ] `RetryFailedNotificationsUseCase` (scheduled), notification history query for admins (route in P10)
- **Accept:** each template renders with fixtures; handler idempotency tests; failure → retry → SENT.

### P08-WP4 — Invoices
- [ ] `orders` gains `invoices (order_id UNIQUE, invoice_number UNIQUE sequence-based `INV-YYYY-000001`, storage_key, generated_at)` (migration)
- [ ] `GenerateInvoiceUseCase` on `OrderPaid` (task in `documents` queue): render PDF (ReportLab, ADR entry) with seller details from settings, order snapshots, tax breakdown; store in object storage; idempotent
- [ ] `GET /orders/{order_id}/invoice` (owner/`orders:read`) → 200 PDF stream or 302 presigned URL; 404 if not generated yet with `INVOICE_NOT_READY`
- **Accept:** PDF contains order number, line items, totals; regeneration doesn't create a second invoice number.

### P08-WP5 — Scheduled jobs (Celery Beat)

| Job | Schedule | Use case |
|---|---|---|
| Expire reservations | 1 min | `ExpireReservationsUseCase` |
| Expire unpaid orders (with gateway status check) | 1 min | `ExpireUnpaidOrdersUseCase` |
| Reconcile pending payments | 5 min | `ReconcilePaymentsUseCase` |
| Expire checkout sessions | 5 min | `ExpireCheckoutSessionsUseCase` |
| Complete delivered orders | hourly | `CompleteDeliveredOrdersUseCase` |
| Low-stock scan | hourly | `ListLowStockQuery` → notification |
| Abandoned carts | hourly | `ExpireStaleCartsUseCase` / `CartAbandoned` |
| Orphan media cleanup | daily | media PENDING > 24h |
| Account deletion finalizer | daily | anonymize after 30-day window |
| Outbox/idempotency cleanup | daily | retention |

- [ ] Each job: thin task → use case → idempotent; Beat schedule in `workers/schedules/`
- [ ] Distributed lock (Redis `SET NX PX`) for jobs that must not overlap

## 5. API
Only `GET /orders/{order_id}/invoice` (above). No new public endpoints.

## 6. Business rules
- A handler that has processed an event never repeats side effects (email sent once per `(template, related_id)`).
- Emails are never sent inside the request transaction.
- Tasks pass **IDs**, never ORM objects or sessions.
- All tasks log `request_id`/`event_id`.

## 7. Events
Emitted: `NotificationSent`, `NotificationFailed`, `InvoiceGenerated`. Consumed: see handlers.

## 8. Error codes
`INVOICE_NOT_READY, INVOICE_NOT_FOUND`.

## 9. Tests required
Relay concurrency & crash-safety (critical) · worker retries completed task (critical) · template rendering · SMTP adapter against Mailpit (integration) · invoice idempotency · beat schedule registry test (every job registered with expected interval).

## 10. Definition of Done
Place order via API → within seconds Mailpit shows order & payment emails, invoice downloadable · killing the worker and restarting loses no events · all scheduled jobs registered and individually tested · `make check` green.

## 11. Open questions
_(agent appends here)_
