# Phase 10 — Admin & Reporting

> **Release:** MVP · **Depends on:** 09 · **Unlocks:** 11 · **Size:** M
> Read first: ADR-009, `permissions-catalog.md`, `security-standards.md` §2.

## 1. Goal
Give operators visibility and control: dashboard KPIs, audit-log browsing, operational reports and dead-event/notification monitoring. (Per-module admin routes already exist from earlier phases; this phase adds the cross-module read side.)

## 2. Scope
**In:** `admin` module (Lite): dashboard overview, audit-log read API, sales/revenue/inventory/customer/product-performance reports using **read-only SQL queries with proper indexes against the primary DB**, report export (CSV), operations endpoints (dead outbox events, failed notifications, reconciliation status), permission audit, final admin RBAC review.
**Out (→16):** analytics read-models, conversion/funnel/abandoned-cart analytics, scheduled report snapshots, replica-based reporting, BI integration.

## 3. Prerequisites
Phase 09 DoD.

## 4. Work packages

### P10-WP1 — Admin read infrastructure
- [ ] `admin/infrastructure/queries/` with typed SQL (SQLAlchemy Core) — **read-only**; a dedicated read-only DB role/session factory (`READ_ONLY_DATABASE_URL`, defaults to primary) so heavy queries can move to a replica later
- [ ] Enforce date-range limits (max 366 days) and pagination; statement timeout (`SET LOCAL statement_timeout`) for reports

### P10-WP2 — Dashboard
- [ ] `GET /admin/dashboard` (`dashboard:read`): today/7d/30d orders, revenue, AOV, new customers, pending orders by status, low-stock count, pending returns, pending reviews, failed payments, top 5 products
- [ ] Cache for 60 s in Redis **if** Redis available (introduced here only as TTL cache helper; broad caching is Phase 12)

### P10-WP3 — Reports (`reports:read`)
- [ ] `GET /admin/reports/sales` (group by day/week/month; filters: date range, category, brand), `/revenue` (gross, discounts, tax, shipping, refunds, net), `/orders` (status breakdown), `/inventory` (stock valuation, low stock, movements summary), `/customers` (new vs returning, top customers), `/products` (best/worst performers, views not tracked in MVP)
- [ ] `?format=csv` export streaming for each report
- **Accept:** numbers verified against seeded fixtures; revenue excludes cancelled/unpaid orders and subtracts refunds.

### P10-WP4 — Audit logs & operations
- [ ] `GET /admin/audit-logs` (`audit:read`; cursor; filters actor/action/resource/date); read-only, no mutation routes
- [ ] Ensure audit entries exist for: role/permission changes, user status changes, price changes, inventory adjustments, manual refunds, order transitions, coupon/promotion changes, order cancellations by admin (add missing writes in owning modules)
- [ ] `GET /admin/ops/outbox/dead`, `POST /admin/ops/outbox/{id}/retry`, `GET /admin/ops/notifications/failed`, `POST /admin/ops/notifications/{id}/retry`, `GET /admin/ops/payments/pending` (`ops:manage`)

### P10-WP5 — RBAC review
- [ ] Verify every admin route has an explicit permission; add a test that **walks the OpenAPI routes** and fails if any `/admin/*` route lacks a permission dependency
- [ ] Permission matrix test: for each seeded role, assert allowed/denied sample routes

## 5. API endpoints

| Method | Path | Permission |
|---|---|---|
| GET | `/admin/dashboard` | `dashboard:read` |
| GET | `/admin/reports/{sales,revenue,orders,inventory,customers,products}` | `reports:read` |
| GET | `/admin/audit-logs` | `audit:read` |
| GET/POST | `/admin/ops/...` (see above) | `ops:manage` |

Already delivered earlier (verify only): `/admin/users`, `/admin/roles`, `/admin/permissions`, `/admin/customers` (P02), `/admin/orders` (P06), `/admin/shipments` (P07), `/admin/returns`, `/admin/refunds`, `/admin/reviews` (P09).

## 6. Business rules
- Reports are read-only and never block transactional traffic (timeouts, limits).
- Money in reports is summed per currency; MVP single currency.
- Audit logs are append-only; no deletion API.
- Admin ≠ superuser: each endpoint has its own permission.

## 7. Error codes
`REPORT_RANGE_TOO_LARGE, REPORT_FORMAT_UNSUPPORTED`.

## 8. Tests required
Aggregations on fixtures · CSV export · OpenAPI walk test for admin permissions · permission matrix · audit entries exist for each audited action (parametrized).

## 9. Definition of Done
Admin can monitor the store and operate every workflow without DB access · `make check` green · the OpenAPI permission walk test is in CI.

## 10. Open questions
_(agent appends here)_
