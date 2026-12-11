# Phase 05 — Cart & Promotions

> **Release:** MVP · **Depends on:** 03, 04 · **Unlocks:** 06 · **Size:** L
> Read first: `05-domain-map.md` (cart, promotions), `04-database-conventions.md` §5 (coupon SQL).

## 1. Goal
Guest and authenticated carts with live pricing, availability warnings and coupon support; a promotions engine for the MVP discount types.

## 2. Scope
**In:** cart create/get/add/update/remove/clear, guest cart via `X-Cart-Token`, merge on login, expiry, coupon apply/remove, totals (subtotal, discount, estimated tax/shipping placeholders), promotions: coupons with percentage/fixed discount, min order value, max discount cap, global & per-customer usage limits, validity window, product/category targeting, first-order discount, campaign grouping, list/validate/available coupons.
**Out (→13):** buy-one-get-one, automatic (non-coupon) promotions, stacking rules beyond "one coupon per cart", customer-segment targeting.
Wishlist is in Phase 09 (it depends on cart).

## 3. Prerequisites
Phases 03 & 04.

## 4. Work packages

### Stream A — Promotions (Full)
**P05-WP1 — Domain & persistence**
- [ ] Entities: `Promotion` (campaign), `Coupon` (code UNIQUE case-insens., type `PERCENTAGE|FIXED`, value, min_order_value, max_discount, usage_limit, usage_count, per_customer_limit, starts_at, ends_at, status, scope `ALL|PRODUCTS|CATEGORIES`, targets, first_order_only), `CouponRedemption` (status `RESERVED|CONFIRMED|RELEASED`)
- [ ] Domain policy `DiscountCalculator` (pure): computes discount on eligible lines, applies cap, never exceeds subtotal, `Decimal` rounding via `Money`
- [ ] Tables `promotions, coupons, coupon_redemptions`; migration `p05_wp1_promotions`
- **Accept:** property-style unit tests for calculator.

**P05-WP2 — Use cases & contract**
- [ ] CRUD/archive promotions & coupons (`promotions:*`), `ValidateCouponUseCase` (returns discount preview for a given cart snapshot), `ListAvailableCouponsUseCase` (public & eligible for actor)
- [ ] `PromotionContract`: `validate(code, cart_snapshot, customer)`, `reserve_redemption(code, order_ref, customer, uow)`, `confirm_redemption(order_id)`, `release_redemption(order_id)` — atomic usage increment SQL
- **Accept:** concurrency test: limit N, 3N parallel redemptions → exactly N succeed.

### Stream B — Cart (Full)
**P05-WP3 — Domain & persistence**
- [ ] `Cart` aggregate (id, customer_id NULL, token_hash NULL, status `ACTIVE|CONVERTED|ABANDONED|MERGED`, currency, expires_at, version) with `CartItem(variant_id, quantity, added_price_snapshot)`; invariants: quantity 1..`MAX_QTY_PER_ITEM` (default 10), max 50 lines, one line per variant
- [ ] Tables `carts, cart_items, cart_coupons`; one ACTIVE cart per customer (partial unique index); migration `p05_wp3_cart`
- **Accept:** aggregate unit tests.

**P05-WP4 — Cart use cases**
- [ ] `GetCartUseCase` builds a **priced view** on every read: effective prices (`PricingContract`), availability (`InventoryContract`), item flags (`unavailable`, `price_changed`, `low_stock`, `max_available`), coupon discount (re-validated), subtotal/discount/estimated totals
- [ ] `AddItemUseCase` (merges quantity if exists; rejects archived/unpublished variants; caps to available), `UpdateItemQuantityUseCase`, `RemoveItemUseCase`, `ClearCartUseCase`
- [ ] Guest flow: first mutating call without token creates cart and returns token in `X-Cart-Token` response header + body; token stored hashed
- [ ] `ApplyCouponUseCase` (one coupon per cart; validates), `RemoveCouponUseCase`
- [ ] `MergeGuestCartUseCase` (auth required): sums quantities per variant capped by limits/availability, keeps coupon of the authenticated cart if present else guest's, marks guest cart `MERGED`; idempotent
- [ ] `CartContract`: `get_checkout_snapshot(cart_id|actor)`, `mark_converted(cart_id)`
- **Accept:** use-case tests with fake contracts.

**P05-WP5 — Routes (`/api/v1/cart`, `/api/v1/promotions`)**
- [ ] See tables. Cart routes accept either auth or `X-Cart-Token`; a cart is never accessible by guessing IDs (no cart ID in URLs).
- **Accept:** API tests: guest add → login → merge; token of another cart rejected.

**P05-WP6 — Cart expiry cleanup (stub)**
- [ ] `ExpireStaleCartsUseCase` (guest carts untouched > 30 days → deleted/marked; auth carts > 90 days) — scheduled in Phase 08; `CartAbandoned` event for ACTIVE carts idle > 24h with items (used by analytics in R2)

## 5. API endpoints

| Method | Path | Auth | Notes |
|---|---|---|---|
| GET | `/cart` | user or cart token | priced view |
| POST | `/cart/items` | user or token | add (creates guest cart if none) |
| PATCH | `/cart/items/{item_id}` | user or token | update quantity |
| DELETE | `/cart/items/{item_id}` | user or token | |
| DELETE | `/cart/items` | user or token | clear |
| POST | `/cart/coupons` | user or token | body: code |
| DELETE | `/cart/coupons/{coupon_code}` | user or token | |
| POST | `/cart/merge` | user + guest token | |
| GET | `/promotions` | public | active public promotions |
| GET | `/promotions/{id}` | public | |
| POST | `/promotions` | `promotions:create` | |
| PATCH | `/promotions/{id}` | `promotions:update` | |
| DELETE | `/promotions/{id}` | `promotions:delete` | archive |
| POST | `/promotions/validate-coupon` | public (rate-limited) | |
| GET | `/promotions/available-coupons` | user | eligible for actor/cart |
| GET/POST/PATCH | `/promotions/{id}/coupons` | `promotions:*` | coupon management (+) |

## 6. Business rules
- Cart prices are **never trusted at checkout**; they're informational. Checkout re-prices.
- Coupon validity: active, in window, below usage limit, per-customer limit, min order value, eligible lines non-empty, first-order rule.
- Discount ≤ eligible subtotal; capped by `max_discount`.
- Archived/unpublished product in cart → item flagged `unavailable`, excluded from totals, never silently deleted.
- Cart currency = store currency.

## 7. Events
`CouponRedeemed, CouponReleased, CartAbandoned, CartConverted`.

## 8. Error codes
`CART_NOT_FOUND, CART_ITEM_NOT_FOUND, ITEM_UNAVAILABLE, QUANTITY_EXCEEDS_STOCK, QUANTITY_LIMIT_EXCEEDED, CART_LINE_LIMIT, COUPON_NOT_FOUND, COUPON_EXPIRED, COUPON_NOT_STARTED, COUPON_USAGE_LIMIT_REACHED, COUPON_CUSTOMER_LIMIT_REACHED, COUPON_MIN_ORDER_NOT_MET, COUPON_NOT_APPLICABLE, COUPON_ALREADY_APPLIED, CART_TOKEN_INVALID`.

## 9. Tests required
Calculator properties · coupon concurrency (critical) · archived product in cart (critical) · merge idempotency · guest token isolation · totals rounding · API for each route.

## 10. Definition of Done
WPs ticked · guest→login merge works end-to-end via API test · coupon concurrency test stable · `make check` green.

## 11. Open questions
_(agent appends here)_
