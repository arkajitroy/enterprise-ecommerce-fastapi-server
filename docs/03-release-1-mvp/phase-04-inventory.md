# Phase 04 — Inventory

> **Release:** MVP · **Depends on:** 03 · **Unlocks:** 05, 06 · **Size:** M
> Read first: `04-database-conventions.md` §5 (concurrency recipes), `06-core-flows.md` §1–2.

## 1. Goal
Correct, concurrency-safe stock tracking with warehouses, adjustments, an auditable movement ledger and a reservation mechanism that checkout will use.

## 2. Scope
**In:** warehouses (schema supports many, MVP uses one default), inventory items per variant/warehouse, adjustments, movement ledger, reservations (reserve / commit / release / expire), low-stock reporting & event, availability query for catalog/cart, admin inventory routes, stock transfers between warehouses.
**Out (→13):** backorders, allocation across multiple warehouses by rules, reconciliation tooling, stock-level notifications to customers (→ wishlist availability P13).
Transfers are small enough to include now because they reuse the movement ledger.

## 3. Prerequisites
Phase 03 DoD (variants exist).

## 4. Work packages

### P04-WP1 — Domain & persistence (Full)
- [ ] Entities: `InventoryItem` (on_hand, reserved, reorder_level; `available` property), `Warehouse`, `StockMovement` (append-only: type `ADJUSTMENT|RESERVE|RELEASE|COMMIT|RETURN|TRANSFER_OUT|TRANSFER_IN|INITIAL`, quantity delta, reference_type/id, reason, actor), `Reservation` (variant, warehouse, qty, status, expires_at, reference_type/id)
- [ ] Domain rules as methods (`reserve`, `release`, `commit`, `adjust`) raising `InsufficientStockError` etc.
- [ ] Tables + CHECK constraints per DB conventions §2; migration `p04_wp1_inventory`
- **Accept:** unit tests for invariants.

### P04-WP2 — Atomic SQL repository
- [ ] `SqlAlchemyInventoryRepository` implementing atomic `UPDATE ... WHERE on_hand-reserved >= :qty` (do **not** read-modify-write); sorted-variant locking order for multi-item reserve; every mutation writes a `stock_movements` row in the same transaction
- **Accept:** integration test with N concurrent reserves on stock=1 → exactly one success; deadlock-free multi-item test (A,B vs B,A).

### P04-WP3 — Use cases
- [ ] `AdjustStockUseCase` (positive/negative with reason), `CreateWarehouseUseCase`, `UpdateWarehouseUseCase`, `TransferStockUseCase`
- [ ] `ReserveStockUseCase(items, reference, ttl)` → returns reservation IDs; **all-or-nothing** across items
- [ ] `CommitReservationUseCase`, `ReleaseReservationUseCase`, `ExpireReservationsUseCase` (batch, for scheduler; idempotent)
- [ ] `GetAvailabilityQuery(variant_ids)` → map of `available` + `in_stock` (+ capped "max purchasable")
- [ ] `ListLowStockQuery`; emit `StockLow` when `available <= reorder_level` crossing downward
- **Accept:** unit tests with fake repo; expiry idempotency.

### P04-WP4 — Contract & wiring
- [ ] `InventoryContract` in `contracts.py`: `get_availability`, `reserve`, `commit`, `release`, `restock`
- [ ] Replace `TODO(P04)` in catalog listing/detail with real availability
- [ ] Single default warehouse seeded and configured (`DEFAULT_WAREHOUSE_CODE`); `WarehouseAllocator` port with `DefaultWarehouseAllocator`
- **Accept:** catalog `in_stock` filter works.

### P04-WP5 — Routes
- [ ] `presentation/router.py` (see table); all require inventory permissions; reservations list is read-only; **no public reserve/release routes**
- **Accept:** API tests incl. 403 for customer role.

## 5. API endpoints (prefix `/api/v1/inventory`)

| Method | Path | Permission | Notes |
|---|---|---|---|
| GET | `/items` | `inventory:read` | filters: variant, warehouse, low_stock |
| GET | `/items/{variant_id}` | `inventory:read` | per-warehouse breakdown |
| POST | `/adjustments` | `inventory:adjust` | body: variant_id, warehouse_id, delta, reason |
| GET | `/movements` | `inventory:read` | cursor pagination, filter by variant/type/date |
| GET | `/reservations` | `inventory:read` | status filter |
| GET/POST | `/warehouses` | `inventory:read` / `inventory:manage_warehouses` | |
| GET/PATCH | `/warehouses/{id}` | same | |
| GET | `/low-stock` | `inventory:read` | |
| POST | `/transfers` | `inventory:transfer` | atomic out+in with movements |

## 6. Business rules
- Adding to cart never changes stock.
- Reservation TTL from settings (`RESERVATION_TTL_MINUTES`, default 15).
- `commit` converts reservation → on_hand deduction; `release/expire` restores availability. Each is idempotent per reservation ID.
- Adjustments cannot drive `on_hand` below `reserved`.
- Movement ledger is immutable; corrections are new movements.
- Initial stock for a new variant is created by an `INITIAL` adjustment (admin), not automatically.

## 7. Events
`StockReserved, StockCommitted, StockReleased, StockLow, StockAdjusted`.

## 8. Error codes
`INSUFFICIENT_STOCK, RESERVATION_NOT_FOUND, RESERVATION_EXPIRED, RESERVATION_ALREADY_FINALIZED, WAREHOUSE_NOT_FOUND, INVALID_ADJUSTMENT, TRANSFER_INSUFFICIENT_STOCK`.

## 9. Tests required
Concurrency (critical scenario #1 and #2 in testing standards), expiry job idempotency, movement ledger completeness (every change has a row), transfer atomicity, constraint violations rejected at DB level.

## 10. Definition of Done
WPs ticked · concurrency integration tests pass repeatedly (run 20×) · catalog shows real stock · `make check` green.

## 11. Open questions
_(agent appends here)_
