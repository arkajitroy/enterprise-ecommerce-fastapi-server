# Phase 07 — Payments & Shipping

> **Release:** MVP · **Depends on:** 06 · **Unlocks:** 08, 09 · **Size:** XL
> **Read first (mandatory):** `06-core-flows.md` §2 Steps D–F, §3, §4 · ADR-011 · `security-standards.md` §8.

## 1. Goal
Real money flow: create gateway payment intents, process verified webhooks idempotently, reconcile stuck payments, and fulfil orders through shipments with tracking.

## 2. Scope
**In:** `payments` module (replacing stub): gateway port, **one real adapter (default Razorpay)** + `FakeGateway`, payment intent/confirm/retry, webhook endpoint, transaction history, reconciliation use case, refund execution primitive (`PaymentsContract.refund`, used by cancellations now and returns in P09), `shipping` module (replacing stub): methods & zones, rate calculation, shipments (auto-created on `OrderPaid`), admin ship/deliver/cancel, tracking view, order status progression.
**Out (→15):** additional gateways (Stripe, PayPal), courier API integrations & courier webhooks, label generation, multi-shipment splitting rules, shipping-address validation services.

## 3. Prerequisites
Phase 06 DoD. Gateway sandbox credentials in `.env`.

## 4. Work packages

### Stream A — Payments (Full)
**P07-WP1 — Domain & persistence**
- [ ] `Payment` aggregate (state machine in core flows), `PaymentTransaction` (append-only: type `INTENT|AUTH|CAPTURE|FAILURE|REFUND`, amount, provider_reference, raw JSONB scrubbed, at), `WebhookEvent`, `Refund` (state machine) + `RefundTransaction`
- [ ] Tables `payments, payment_transactions, payment_webhook_events, refunds, refund_transactions`; uniques per DB conventions §2; migration `p07_wp1_payments`
- **Accept:** state-machine unit tests; refund ≤ captured − refunded invariant.

**P07-WP2 — Gateway port & adapters**
- [ ] `PaymentGateway` Protocol: `create_intent`, `fetch_payment_status`, `verify_webhook(headers, raw_body)`, `parse_webhook`, `refund`, `fetch_refund_status`
- [ ] `FakeGateway` (configurable success/failure/delay, produces signed fake webhooks) used by dev/tests
- [ ] `RazorpayGateway` (httpx async, timeouts 3s/10s, retries only on idempotent GETs, `Idempotency` header/receipt IDs on creates) — contract tests with RESPX
- [ ] Gateway selection via `PAYMENT_PROVIDER` setting in container
- **Accept:** contract tests incl. timeout/5xx mapping to `UpstreamError`.

**P07-WP3 — Use cases**
- [ ] `CreatePaymentIntentUseCase` (Step D; requires `Idempotency-Key`; order must be `PENDING_PAYMENT` and reservation active; reuses existing intent if still valid)
- [ ] `ConfirmPaymentUseCase` (server-side verification via gateway fetch + signature if provided; delegates to shared transition `ApplyPaymentCapturedUseCase`)
- [ ] `RetryPaymentUseCase` (creates new intent after FAILED/EXPIRED if order still payable)
- [ ] `ProcessWebhookUseCase` (verify → dedupe insert → transition in one txn → 200 fast); handles `payment.captured/authorized/failed`, `refund.processed/failed`; unknown events stored & ignored
- [ ] `ApplyPaymentCapturedUseCase` (**shared** by webhook/confirm/reconciliation; row-locks payment; idempotent): payment CAPTURED → `OrdersContract.mark_paid` → `InventoryContract.commit` → `PromotionContract.confirm_redemption` → events
- [ ] `ReconcilePaymentsUseCase` (pending > N min: fetch status, apply), `ExpireUnpaidOrdersUseCase` wired to real `PaymentStatusChecker` (Step F)
- [ ] `RefundPaymentUseCase` / `PaymentsContract.refund(payment_id, amount, reason, idempotency_key)`; cancellation of PAID orders now creates a refund (remove the P06 feature flag)
- [ ] Queries: get payment (owner or `payments:read`), list transactions
- **Accept:** failure-matrix tests: duplicate/out-of-order webhook, confirm-vs-webhook race (concurrent test), client timeout, gateway down at intent, late success after expiry.

**P07-WP4 — Payments routes** (`/api/v1/payments`) — see table. Webhook route has no auth dependency; raw body read via `Request.body()` before parsing; rate limit generous but present.

### Stream B — Shipping (Lite)
**P07-WP5 — Persistence & rates**
- [ ] Tables `shipping_zones (countries/regions/postal prefixes)`, `shipping_methods (code, name, carrier, estimated_days_min/max, is_active)`, `shipping_rates (method_id, zone_id, rate_type FLAT|WEIGHT_TABLE|FREE_OVER, amount, free_over_amount, min/max weight)`, `shipments (order_id, status, carrier, tracking_number, tracking_url, shipped_at, delivered_at)`, `shipment_items`, `shipment_events` (append-only tracking timeline); migration `p07_wp5_shipping`
- [ ] `ShippingContract.get_rates(destination, items)` computes via zones/weights (weights from variant `weight_grams` via `CatalogContract`); replaces stub
- [ ] Admin: manage methods/zones/rates (`shipping:manage`)

**P07-WP6 — Shipment lifecycle**
- [ ] Handler `OrderPaid` → create `Shipment(PENDING)` (idempotent per order) and order → `PROCESSING`
- [ ] `MarkShippedUseCase` (carrier + tracking number; order → SHIPPED; event), `MarkDeliveredUseCase` (order → DELIVERED; sets `deliver_at` for completion job), `CancelShipmentUseCase` (only before shipped), `MarkShipmentFailedUseCase`
- [ ] `GetTrackingQuery` (owner/admin) returns shipment + event timeline
- [ ] Order completion: `CompleteDeliveredOrdersUseCase` (DELIVERED + return window → COMPLETED; scheduled in P08)

**P07-WP7 — Routes** — customer & admin shipping routes per table.

**P07-WP8 — Remove P06 stubs; wire container; update e2e skeleton**
- [ ] Delete stub adapters; contract tests keep passing against real modules
- [ ] `tests/e2e/test_purchase_flow.py` skeleton: register → cart → checkout → confirm → fake webhook → order PAID → ship → deliver

## 5. API endpoints

| Method | Path | Auth | Notes |
|---|---|---|---|
| POST | `/payments/intent` | owner + `Idempotency-Key` | create/refresh intent for a PENDING_PAYMENT order |
| GET | `/payments/{payment_id}` | owner / `payments:read` | |
| POST | `/payments/{payment_id}/confirm` | owner | server verifies with gateway |
| POST | `/payments/{payment_id}/retry` | owner + `Idempotency-Key` | |
| POST | `/payments/webhooks/{provider}` | signature | raw body, idempotent |
| GET | `/payments/{payment_id}/transactions` | owner / `payments:read` | |
| GET | `/shipping/methods` | public | |
| POST | `/shipping/rates` | public | destination + items/cart |
| GET | `/shipping/shipments/{id}` | owner / `shipping:read` | |
| GET | `/shipping/shipments/{id}/tracking` | owner / `shipping:read` | |
| POST | `/shipping/shipments/{id}/cancel` | `shipping:update` | before shipped only |
| GET | `/orders/{order_id}/tracking` | owner / `orders:read` | delegates to shipping |
| GET | `/admin/shipments` | `shipping:read` | |
| POST | `/admin/shipments/{id}/ship` · `/deliver` · `/fail` | `shipping:update` | |
| CRUD | `/admin/shipping/methods`, `/zones`, `/rates` | `shipping:manage` | |
| `POST /shipping/webhooks/{provider}` | → Phase 15 |

## 6. Business rules
- Payment amount is taken from the **order**, never from the client.
- Webhook is authoritative; client confirm only triggers a server-side status fetch.
- Payment success after order cancelled/expired → auto-refund + alert (`PAYMENT_AFTER_CANCEL`), never resurrect the order silently.
- A payment can be refunded at most `captured − refunded`; refunds require an idempotency key.
- Shipment can be created only for PAID orders; marking shipped requires tracking number (or `carrier=SELF` with note).
- No card data stored; `raw` payloads scrubbed of PII/secrets.

## 7. Events
`PaymentCaptured, PaymentFailed, RefundSucceeded, RefundFailed, OrderPaid, ShipmentCreated, ShipmentShipped, ShipmentDelivered, ShipmentFailed, OrderShipped, OrderDelivered`.

## 8. Error codes
`PAYMENT_NOT_FOUND, PAYMENT_NOT_PAYABLE, PAYMENT_ALREADY_CAPTURED, PAYMENT_GATEWAY_ERROR, WEBHOOK_SIGNATURE_INVALID, REFUND_EXCEEDS_PAID, REFUND_NOT_ALLOWED, SHIPMENT_NOT_FOUND, SHIPMENT_INVALID_STATE, TRACKING_REQUIRED, SHIPPING_ZONE_NOT_FOUND`.

## 9. Tests required
All Payments critical scenarios (duplicate webhook, race, timeout, late success, gateway down) · signature verification (valid/invalid/tampered body) · refund limits · shipment lifecycle · e2e skeleton green with FakeGateway · RESPX contract tests for Razorpay.

## 10. Definition of Done
Fake-gateway purchase journey passes e2e; real sandbox smoke test documented in `docs/development/payments-sandbox.md` · stubs removed · webhook idempotency proven · `make check` green.

## 11. Open questions
_(agent appends here)_
