# Phase 13 — Advanced Commerce

> **Release:** 2 · **Depends on:** 11 · **Size:** XL (stream-based; each stream shippable alone)

## 1. Goal
Business-flexibility features that a basic store doesn't need on day one.

## 2. Streams & work packages

### Stream A — Pricing (pricing module)
- [ ] **P13-WP1 Price lists & regional pricing:** `price_lists (id, name, currency, region, priority, valid window)`, `price_list_items`; resolution order: customer-specific list → regional list → default; `PricingContract.get_effective_prices` gains `context(customer, region)`; cache-aware
- [ ] **P13-WP2 Multi-currency:** enable per-request currency with fixed admin-managed FX rates table (no live FX); order stores currency + rate snapshot; payments adapter currency support
- [ ] **P13-WP3 Tax integration port:** `TaxProvider` port; keep rate-table impl; add region/category rules & tax-inclusive pricing option

### Stream B — Promotions
- [ ] **P13-WP4 Automatic promotions:** rules evaluated without coupon (cart-level and item-level), priority + stacking policy (`EXCLUSIVE|STACKABLE` with caps), explain-discount breakdown in cart/order
- [ ] **P13-WP5 BOGO / bundles / tiered discounts** as pluggable `DiscountRule` strategies (pure domain, property-tested)
- [ ] **P13-WP6 Customer segments** (first-time, VIP by spend, tag-based)

### Stream C — Inventory
- [ ] **P13-WP7 Backorders & pre-orders:** per-variant policy `DENY|BACKORDER|PREORDER` with promised date; reservation may exceed on_hand within `backorder_limit`; order items flagged; customer messaging
- [ ] **P13-WP8 Multi-warehouse allocation:** rule-based allocator (nearest/priority/split), split shipments support, per-warehouse reservations
- [ ] **P13-WP9 Reconciliation tooling:** cycle counts, discrepancy report, adjustment workflow with approval (`inventory:approve_adjustment`)

### Stream D — Post-purchase
- [ ] **P13-WP10 Exchanges:** return → new order at equal/diff price with settlement (refund or pay difference)
- [ ] **P13-WP11 Return pickup scheduling** (manual/ops workflow; courier API in P15), category-specific return windows, restocking fees
- [ ] **P13-WP12 Review enhancements:** review images (via media), helpfulness votes, seller responses
- [ ] **P13-WP13 Wishlist v2:** multiple wishlists, sharing link, back-in-stock/price-drop notifications (uses P15 channels)
- [ ] **P13-WP14 Slug redirects** table for renamed products/categories

## 3. Rules
Each WP: ADR if it changes a flow in `06-core-flows.md` · backward-compatible API (additive) · feature flag until proven · keep Full-tier discipline for pricing/promotions engines.

## 4. Definition of Done
Per stream: tests incl. property-based tests for pricing/discount rules · docs updated (`06-core-flows.md`, route inventory) · MVP regression suite and e2e unchanged and green.

## 5. Open questions
_(agent appends here)_
