# Phase 09 — Returns, Refunds, Reviews & Wishlist

> **Release:** MVP · **Depends on:** 07, 08 · **Unlocks:** 10 · **Size:** L
> Read first: `06-core-flows.md` §5, `05-domain-map.md` (returns, reviews, wishlist).

## 1. Goal
Complete the post-purchase lifecycle (returns → refunds) and add the lightweight engagement features (reviews, wishlist).

## 2. Scope
**In:** `returns` module (request, eligibility, approve/reject, received, inspected, completed, cancel), refund visibility endpoints (execution lives in `payments`), restocking, `reviews` (submit/update/delete/report, verified purchase, moderation, rating aggregation), `wishlist` (single default wishlist: add/remove/list/move-to-cart).
**Out (→13):** exchanges, return pickup scheduling/courier, multiple wishlists, availability notifications, review images, review helpfulness votes.

## 3. Prerequisites
Phases 07 & 08 (refund execution, notifications).

## 4. Work packages

### Stream A — Returns (Full)
**P09-WP1 — Domain & persistence**
- [ ] `ReturnRequest` aggregate (state machine in core flows §1) with `ReturnItem(order_item_id, quantity, reason_code, comment, resolution REFUND, condition after inspection, restock bool)`; reason codes: `DEFECTIVE, WRONG_ITEM, NOT_AS_DESCRIBED, NO_LONGER_NEEDED, SIZE_FIT, OTHER`
- [ ] Tables `return_requests, return_items` (+ history table); migration `p09_wp1_returns`
- **Accept:** transition tests.

**P09-WP2 — Use cases**
- [ ] `RequestReturnUseCase`: eligibility — order `DELIVERED/COMPLETED`, within `RETURN_WINDOW_DAYS` of delivery (default 7; configurable per product category in R2), quantity ≤ purchased − returned − pending; owner only
- [ ] `CancelReturnUseCase` (REQUESTED/APPROVED only), `ListMyReturnsUseCase`, `GetReturnUseCase`
- [ ] Admin: `ApproveReturnUseCase`, `RejectReturnUseCase` (reason), `MarkReturnReceivedUseCase`, `InspectReturnUseCase` (per-item accept/reject + restock flag), `CompleteReturnUseCase`
- [ ] On inspection accepted: compute refund amount **server-side** (item unit price − proportional discount + proportional tax; shipping refunded only if policy flag and whole order returned) → `PaymentsContract.refund(..., idempotency_key=return_id)`; restock via `InventoryContract.restock(movement RETURN)` for restockable items
- [ ] Handler `RefundSucceeded/Failed` → return `COMPLETED` / `REFUND_FAILED` (admin retry)
- **Accept:** critical scenarios: ineligible order, over-quantity, double inspection idempotent, refund > paid rejected.

**P09-WP3 — Refund read APIs (`payments` module)**
- [ ] `GET /refunds`, `GET /refunds/{id}` (owner/`payments:read`); admin `POST /admin/refunds` (manual refund against order with `orders:refund`, amount ≤ remaining, reason mandatory, audited, idempotency key)

**P09-WP4 — Routes** `/api/v1/returns`, `/api/v1/admin/returns`, `/api/v1/refunds`.

### Stream B — Reviews (Lite)
**P09-WP5 — Reviews**
- [ ] Tables `reviews (product_id, customer_id, order_item_id NULL, rating 1–5, title, body, status PENDING|APPROVED|REJECTED|HIDDEN, is_verified_purchase, deleted_at)`, `review_reports`, `product_rating_stats (product_id, count, sum, avg, histogram JSONB)`; UNIQUE `(customer_id, product_id)`
- [ ] Use cases: submit (verified purchase via `OrdersContract.has_purchased`; unverified allowed only if `ALLOW_UNVERIFIED_REVIEWS`), update (re-moderation if text changed), delete (own), report (rate-limited; auto-hide at N reports), list product reviews (approved only; sort recent/rating; pagination), admin moderate (approve/reject/hide)
- [ ] Rating stats updated transactionally on moderation changes; `ReviewsContract.get_rating_summary(product_ids)` consumed by catalog responses
- [ ] Routes: `/reviews*`, `GET /products/{product_id}/reviews` (mounted by reviews router), `/admin/reviews`

### Stream C — Wishlist (Lite)
**P09-WP6 — Wishlist**
- [ ] Tables `wishlists (customer_id UNIQUE, is_default)`, `wishlist_items (wishlist_id, product_id, variant_id NULL, added_at, UNIQUE(wishlist_id, product_id, variant_id))`
- [ ] Use cases: get (with availability/price from contracts), add (published products only; max 200), remove, `MoveToCartUseCase` (calls `CartContract`; removes from wishlist only on success)
- [ ] Routes `/api/v1/wishlist*`

## 5. API endpoints

| Method | Path | Auth |
|---|---|---|
| POST | `/returns` | user |
| GET | `/returns` | user |
| GET | `/returns/{id}` | owner / `returns:read` |
| POST | `/returns/{id}/cancel` | owner |
| GET | `/refunds` · `/refunds/{id}` | owner / `payments:read` |
| GET | `/admin/returns` · `/admin/returns/{id}` | `returns:read` |
| POST | `/admin/returns/{id}/approve` · `/reject` · `/receive` · `/inspect` · `/complete` | `returns:manage` |
| POST | `/admin/refunds` | `orders:refund` + Idempotency-Key |
| POST | `/reviews` | user |
| GET | `/reviews/{id}` | public (approved) |
| PATCH/DELETE | `/reviews/{id}` | owner |
| POST | `/reviews/{id}/report` | user |
| GET | `/products/{product_id}/reviews` | public |
| GET | `/admin/reviews` · POST `/admin/reviews/{id}/approve|reject|hide` | `reviews:moderate` |
| GET | `/wishlist` | user |
| POST | `/wishlist/items` | user |
| DELETE | `/wishlist/items/{item_id}` | user |
| POST | `/wishlist/items/{item_id}/move-to-cart` | user |

## 6. Business rules
- Refund amount is never client-supplied.
- Returned quantity can never exceed purchased quantity across all returns for an item.
- Review requires a delivered purchase of that product (default); one review per product per customer.
- Rating average is computed from approved reviews only.
- Moving wishlist item to cart is atomic from the user's view (compensate on failure).

## 7. Events
`ReturnRequested, ReturnApproved, ReturnRejected, ReturnReceived, ReturnCompleted, ReviewSubmitted, ReviewModerated, RefundSucceeded/Failed (from P07)`.

## 8. Error codes
`RETURN_NOT_FOUND, RETURN_NOT_ELIGIBLE, RETURN_WINDOW_EXPIRED, RETURN_QUANTITY_EXCEEDED, INVALID_RETURN_TRANSITION, REVIEW_NOT_FOUND, REVIEW_ALREADY_EXISTS, REVIEW_NOT_ELIGIBLE, WISHLIST_ITEM_NOT_FOUND, WISHLIST_LIMIT_REACHED`.

## 9. Tests required
Return eligibility matrix · full return→refund→restock flow with FakeGateway (e2e) · refund idempotency · review verified-purchase rules · rating aggregation correctness · wishlist move-to-cart failure compensation · ownership 404s.

## 10. Definition of Done
Delivered order → return → inspection → refund SUCCEEDED → stock restocked → emails sent; reviews appear in product detail summary; wishlist works · `make check` green.

## 11. Open questions
_(agent appends here)_
