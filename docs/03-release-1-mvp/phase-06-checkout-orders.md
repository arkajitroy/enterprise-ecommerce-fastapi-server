# Phase 06 — Checkout & Orders

> **Release:** MVP · **Depends on:** 04, 05 · **Unlocks:** 07 · **Size:** XL
> **Read first (mandatory):** `01-architecture/06-core-flows.md` — this phase implements §1 (Order/Checkout), §2 steps A–C, §3.

## 1. Goal
A customer can start checkout from a cart, choose address & shipping, and confirm — producing an immutable-snapshot **order in `PENDING_PAYMENT`** with stock reserved, a coupon redeemed and a payment record created. Orders can be listed, viewed, cancelled and operated by admins.

## 2. Scope
**In:** checkout sessions (create/get/address/shipping/validate/confirm/cancel/expire), shipping method selection (flat/zone-based rates — minimal `shipping` stub here, full in P07), tax calculation (simple rate table), orders (create from checkout only, list, get, cancel, timeline, status history), admin order management & status transitions, order number generation, address snapshots, reservation expiry handling for unpaid orders.
**Out:** payment gateway call and webhook (→07 — here `PaymentsContract` is satisfied by a stub that creates a `CREATED` payment row via a minimal port), invoice (→08), shipments (→07), returns/refunds (→09).
> Because Orders/Checkout depend on `PaymentsContract` and `ShippingContract`, **P06-WP1 defines those contracts and provides in-memory/stub adapters**; Phase 07 replaces the stubs with real modules. The stubs live in `modules/<m>/infrastructure/adapters/stub_*.py` and are removed in Phase 07.

## 3. Prerequisites
Phases 04, 05 DoD · `EMAIL_VERIFICATION_REQUIRED_FOR_CHECKOUT` setting (default true).

## 4. Work packages

### P06-WP1 — Contracts & stubs
- [ ] `OrdersContract` (create_from_snapshot, mark_paid, mark_cancelled, get_summary, has_purchased(customer, product)), `PaymentsContract` (create_payment(order_ref, amount) → `PaymentRef`), `ShippingContract` (get_rates(destination, items) → options, `get_method(id)`)
- [ ] Stub adapters for payments & shipping returning deterministic values
- [ ] Tax: `pricing` gains `tax_rates (country, region NULL, category_id NULL, rate, name, is_active)` + `PricingContract.calculate_tax(lines, destination)` (tax-exclusive prices; rounding per line); admin seeding script `seed_tax_rates`; migration `p06_wp1_tax`
- **Accept:** contract tests for stubs.

### P06-WP2 — Orders domain & persistence (Full)
- [ ] `Order` aggregate: number `ORD-YYYYMMDD-XXXXXX` (random base32, unique, retry on collision), `status` (state machine in 06-core-flows), customer_id, currency, `subtotal, discount_total, tax_total, shipping_total, grand_total`, `refunded_amount`, coupon snapshot, placed_at, cancelled_at/reason, version
- [ ] `OrderItem` snapshot: product_id, variant_id, product_name, variant_name, sku, image_url, attributes, unit_price, quantity, line_discount, line_tax, line_total
- [ ] `OrderAddress` snapshots (shipping + billing), `OrderStatusHistory` (append-only: from, to, reason, actor, at)
- [ ] Methods: `cancel`, `mark_paid`, `mark_processing`, `mark_shipped`, `mark_delivered`, `complete`; invalid transitions → `InvalidStateTransition`
- [ ] Tables `orders, order_items, order_addresses, order_status_history`; indexes `orders(customer_id, created_at DESC)`, `orders(status, created_at)`; migration `p06_wp2_orders`
- **Accept:** parametrized state-machine tests (all legal/illegal).

### P06-WP3 — Checkout domain & persistence (Full)
- [ ] `CheckoutSession` (id, customer_id, cart_id, status, items snapshot, shipping/billing address ids, shipping_method_id, quote (totals + per-line prices), expires_at 30 min, confirmed_order_id)
- [ ] Tables `checkout_sessions, checkout_items`; migration `p06_wp3_checkout`

### P06-WP4 — Checkout use cases
- [ ] `StartCheckoutUseCase`: requires authenticated, verified-email user; snapshots cart; rejects if cart empty/any item unavailable; one OPEN session per cart (returns existing)
- [ ] `SetCheckoutAddressUseCase` (addresses must belong to actor; snapshot via `CustomerContract`), `SetCheckoutShippingUseCase` (rate valid for destination)
- [ ] `ValidateCheckoutUseCase` → fresh quote: prices, coupon, tax, shipping, stock check (non-reserving), returns `price_changed` deltas
- [ ] `ConfirmCheckoutUseCase` implements **06-core-flows §2 Step C exactly** (single transaction; sorted-variant reservation; coupon reserve; order + payment creation; cart converted; outbox events). Requires `Idempotency-Key`
- [ ] `CancelCheckoutUseCase`, `ExpireCheckoutSessionsUseCase` (batch; scheduled in P08)
- **Accept:** unit tests with fake contracts for every failure in the failure matrix rows that apply here; integration test: transaction atomicity (force failure at step 7 → stock/coupon unchanged).

### P06-WP5 — Order use cases
- [ ] `GetOrderUseCase` (owner or `orders:read`; 404 otherwise), `ListMyOrdersUseCase` (cursor pagination, status filter), `CancelOrderUseCase` (rules in core flows §3; for PAID orders creates a pending refund via `PaymentsContract` once P07 exists — until then raises `NotImplemented` guarded by feature flag and **tested as pending**), `GetOrderTimelineUseCase`
- [ ] Admin: `ListOrdersUseCase` (filters: status, customer, date range, number; cursor), `TransitionOrderStatusUseCase` (allowed admin transitions with reason), `AdminCancelOrderUseCase`
- [ ] `OrdersContract` adapter used by checkout/payments/reviews
- [ ] `ExpireUnpaidOrdersUseCase` (core flows §2 Step F — gateway status check hook is a port `PaymentStatusChecker`, stub now)
- **Accept:** ownership & permission tests.

### P06-WP6 — Routes
- [ ] Checkout router (`/api/v1/checkout`), Orders router (`/api/v1/orders`), Orders admin router (`/api/v1/admin/orders`) — **no `POST /orders`**
- **Accept:** API tests incl. duplicate confirm (same key → replay; new key → 409), price-changed response shape, unverified-email rejection.

## 5. API endpoints

| Method | Path | Auth | Notes |
|---|---|---|---|
| POST | `/checkout/sessions` | user | start from active cart |
| GET | `/checkout/sessions/{session_id}` | owner | |
| PATCH | `/checkout/sessions/{session_id}/address` | owner | shipping_address_id, billing_address_id |
| PATCH | `/checkout/sessions/{session_id}/shipping` | owner | shipping_method_id |
| POST | `/checkout/sessions/{session_id}/validate` | owner | fresh quote |
| POST | `/checkout/sessions/{session_id}/confirm` | owner + `Idempotency-Key` | creates order |
| DELETE | `/checkout/sessions/{session_id}` | owner | cancel |
| GET | `/orders` | user | own orders |
| GET | `/orders/{order_id}` | owner / `orders:read` | |
| POST | `/orders/{order_id}/cancel` | owner / `orders:cancel` | |
| GET | `/orders/{order_id}/timeline` | owner / `orders:read` | |
| GET | `/admin/orders` | `orders:read` | |
| GET | `/admin/orders/{order_id}` | `orders:read` | |
| POST | `/admin/orders/{order_id}/transition` | `orders:update` | body: to_status, reason |
| POST | `/admin/orders/{order_id}/cancel` | `orders:cancel` | |
| `GET /orders/{id}/invoice` | → Phase 08 · `GET /orders/{id}/tracking` → Phase 07 |

## 6. Business rules
- Prices at confirm come from `PricingContract` at confirm time; if the grand total differs from the last validated quote by any amount → `409 PRICE_CHANGED` with line deltas; the client re-validates and re-confirms.
- Order snapshots are immutable; later product/customer edits never alter them.
- Reservation TTL (`RESERVATION_TTL_MINUTES`) is set when the order is created; `order.payment_expires_at` mirrors it.
- Max one non-terminal checkout session per cart.
- Only `PENDING_PAYMENT/PAID/PROCESSING` orders are cancellable.
- Order totals invariant: `grand_total = subtotal − discount_total + tax_total + shipping_total` (asserted in domain).

## 7. Events
`CheckoutStarted, CheckoutExpired, OrderCreated, OrderCancelled, (OrderPaid/Shipped/Delivered/Completed defined here, emitted from P07+)`.

## 8. Error codes
`CHECKOUT_NOT_FOUND, CHECKOUT_EXPIRED, CHECKOUT_ALREADY_CONFIRMED, CART_EMPTY, ADDRESS_REQUIRED, SHIPPING_METHOD_REQUIRED, SHIPPING_NOT_AVAILABLE, PRICE_CHANGED, EMAIL_NOT_VERIFIED, ORDER_NOT_FOUND, ORDER_NOT_CANCELLABLE, INVALID_ORDER_TRANSITION`.

## 9. Tests required
Critical scenarios: duplicate confirm (idempotency) · price changed · last-item race through the whole confirm path · atomic rollback · customer accessing another's order → 404 · unverified email · expired session. State-machine parametrized tests.

## 10. Definition of Done
Full flow via API: cart → checkout → address → shipping → validate → confirm → `PENDING_PAYMENT` order with reserved stock and redeemed coupon; cancel releases everything · stubs documented for replacement in P07 · `make check` green.

## 11. Open questions
_(agent appends here)_
