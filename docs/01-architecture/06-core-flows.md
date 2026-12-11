# 06 — Core Flows & State Machines

These are the **authoritative** workflows. Phases 04–09 implement them. Do not change a transition without updating this file and the relevant ADR.

## 1. State machines

**Checkout session:** `OPEN → CONFIRMED` · `OPEN → EXPIRED` · `OPEN → CANCELLED`

**Inventory reservation:** `ACTIVE → COMMITTED` (payment captured) · `ACTIVE → RELEASED` (order cancelled/payment failed) · `ACTIVE → EXPIRED` (TTL elapsed)

**Order:**
```
PENDING_PAYMENT ─paid──► PAID ─► PROCESSING ─ship──► SHIPPED ─deliver──► DELIVERED ─► COMPLETED
      │                    │          │
      ├─payment failed/expired─► CANCELLED (reason)      (cancel allowed before SHIPPED)
      └─customer/admin cancel──► CANCELLED
```
- Cancel after PAID triggers refund through payments.
- Return/refund progress is tracked in `returns`/`payments`; the order only records `refunded_amount` and emits events. (An order never "moves back" from DELIVERED.)

**Payment:** `CREATED → REQUIRES_ACTION → AUTHORIZED → CAPTURED` · `→ FAILED` · `→ CANCELLED` · `→ EXPIRED`

**Refund:** `PENDING → PROCESSING → SUCCEEDED | FAILED`

**Shipment:** `PENDING → LABEL_CREATED → IN_TRANSIT → OUT_FOR_DELIVERY → DELIVERED` · `→ FAILED` · `→ RETURNED` · `→ CANCELLED`

**Return:** `REQUESTED → APPROVED | REJECTED` · `APPROVED → RECEIVED → INSPECTED → REFUND_INITIATED → COMPLETED` · `REQUESTED/APPROVED → CANCELLED`

Every transition lives in the domain entity as a method that raises `InvalidStateTransition` (→ HTTP 409). Every transition appends an `order_status_history` / equivalent row.

## 2. Checkout → Order → Payment (the critical path)

**Step A — `POST /checkout/sessions`**
Snapshot the cart (variant IDs, quantities). No stock is reserved yet. Session TTL 30 min.

**Step B — address / shipping selection**
Validate address belongs to actor; compute shipping options via `ShippingContract`.

**Step C — `POST /checkout/sessions/{id}/confirm`** (requires `Idempotency-Key`)
Single DB transaction:
1. Lock/validate session is `OPEN` and not expired.
2. Re-fetch effective prices (`PricingContract`) — reject with `PRICE_CHANGED` listing deltas if different from the quoted totals.
3. Validate coupons (`PromotionContract`) and compute discounts.
4. Compute tax (`PricingContract.calculate_tax`) and shipping fee.
5. Reserve inventory (`InventoryContract.reserve`) with `expires_at = now + RESERVATION_TTL` (default 15 min). Sorted variant order; atomic SQL (see DB conventions).
6. Redeem coupon in `RESERVED` state (atomic usage increment).
7. Create `Order` (PENDING_PAYMENT) with full snapshots (names, SKUs, unit prices, tax, addresses).
8. Create `Payment` (CREATED) for order total.
9. Mark session `CONFIRMED`; mark cart converted.
10. Write outbox events: `OrderCreated`, `StockReserved`, `CouponRedeemed`. **COMMIT.**

**Step D — after commit (outside the DB transaction)**
Call `PaymentGateway.create_intent(...)`. Success → store provider reference, status `REQUIRES_ACTION`, return `client_secret`/gateway order ID to the client. Failure/timeout → payment stays `CREATED`; response is `202`-style with `payment.retryable=true`; client may call `POST /payments/{id}/retry`. **Never roll back the order because the gateway call failed.**

**Step E — payment success (source of truth = verified webhook)**
`POST /payments/webhooks/{provider}`:
1. Verify signature on the **raw body**. Reject invalid → 400.
2. Insert into `payment_webhook_events (provider, event_id)`; duplicate → return 200 (already handled).
3. One transaction: payment `CAPTURED`; order `PAID`; reservation `COMMITTED` (stock deducted, movement logged); coupon `CONFIRMED`; outbox `PaymentCaptured`, `OrderPaid`. Commit.
4. Return 200 quickly. Heavy work happens via events (email, invoice, shipment creation).

`POST /payments/{id}/confirm` (client says "I finished") **never** marks anything paid by itself: it asks the gateway for the real status, then runs the same transition as the webhook (idempotent). Webhook and confirm may race — the transition is guarded by status checks + row lock.

**Step F — failure / expiry**
- Gateway reports failure → payment `FAILED`, order stays `PENDING_PAYMENT` until reservation expiry (user may retry).
- Scheduled job (every minute): find orders `PENDING_PAYMENT` with expired reservation. **First ask the gateway for the payment's real status** (late success race). If still unpaid → order `CANCELLED(reason=PAYMENT_TIMEOUT)`, reservation `EXPIRED` and stock released, coupon released. If paid → run success transition.

## 3. Cancellation
- Customer cancel allowed while `PENDING_PAYMENT`, `PAID`, `PROCESSING` (before shipment). Admin cancel same plus overrides with permission.
- `PENDING_PAYMENT` cancel: cancel gateway intent (best effort), release stock/coupon.
- `PAID/PROCESSING` cancel: release/restock, create refund via payments, event `OrderCancelled`.

## 4. Fulfilment
`OrderPaid` event → shipping creates `Shipment(PENDING)` → admin marks shipped with carrier + tracking number → order `SHIPPED` → admin/webhook marks delivered → order `DELIVERED` → scheduled job moves `DELIVERED → COMPLETED` after the return window (default 7 days, configurable).

## 5. Returns & refunds
1. Customer requests return for order items (eligibility: order `DELIVERED`, within window, quantity ≤ purchased − already returned).
2. Admin approves/rejects. On approval, optional pickup/instructions.
3. Warehouse marks `RECEIVED`, then `INSPECTED` (accept/partial/reject, restock yes/no).
4. On accepted items: `ReturnsContract` → `PaymentsContract.refund(payment_id, amount, idempotency_key)`; refund `PENDING → PROCESSING` → gateway; webhook/poll → `SUCCEEDED`.
5. Restock via `InventoryContract` (movement type `RETURN`).
6. Refund amount is computed server-side from order item prices/taxes/discounts; customers never submit an amount.

## 6. Failure matrix (each row needs a test — see testing standards)

| Failure | Required behaviour |
|---|---|
| Two buyers, last item | Exactly one reservation succeeds; other gets `409 INSUFFICIENT_STOCK` |
| Confirm called twice (same Idempotency-Key) | Same response replayed; one order |
| Confirm called twice (different key, same session) | Second gets `409 CHECKOUT_ALREADY_CONFIRMED` |
| Duplicate webhook | 200, no state change |
| Webhook arrives before client returns | Order already `PAID`; client confirm is a no-op |
| Client timeout after payment success | Webhook completes the order; client can poll order |
| Gateway down at intent creation | Order + reservation exist; payment retryable |
| Reservation expires while payment in flight | Gateway status checked first; no double cancel/refund |
| Coupon limit reached concurrently | Only N redemptions succeed |
| Product archived while in cart | Cart read flags item `unavailable`; checkout rejects |
| Worker retries completed task | No duplicate email/invoice/refund |
| Customer reads another customer's order | `404` (don't leak existence) |
