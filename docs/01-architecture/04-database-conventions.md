# 04 — Database Conventions

PostgreSQL is the single source of truth. Redis is never authoritative.

## 1. Mandatory conventions

| Topic | Rule |
|---|---|
| IDs | UUID primary keys generated in application via `shared/application/ids.new_id()` (UUIDv4 now; swap to time-ordered UUIDv7 by changing that one function). Human-facing numbers (order number, invoice number) are separate columns |
| Money | `NUMERIC(14,2)` + `currency CHAR(3)`. Python `Decimal` via `Money` value object. Rounding: `ROUND_HALF_UP` to currency exponent, only at defined points (line total, tax, final) |
| Time | `TIMESTAMPTZ`, always UTC. Python tz-aware datetimes. Use injected `Clock` |
| Naming | Tables plural snake_case. Columns snake_case. Booleans `is_`/`has_`. FK `<singular>_id` |
| Constraint names | Use SQLAlchemy `MetaData(naming_convention=...)` so Alembic produces deterministic names (`pk_`, `fk_`, `uq_`, `ix_`, `ck_`) |
| Audit columns | `created_at`, `updated_at` on mutable tables. `created_by`/`updated_by` only where an actor exists. **Not** on append-only tables |
| Soft delete | `deleted_at` only on: products, variants, categories, brands, customers, promotions. Never on payments, inventory movements, audit logs, order history |
| Enums | Store as `VARCHAR` + `CHECK` constraint (not native PG enums) to keep migrations simple |
| JSON | `JSONB` only for provider payloads, snapshots, attributes. Never for data you filter/join on |
| Concurrency | Optimistic `version INT` on aggregates with user edits (cart, product). Pessimistic/atomic SQL for inventory and coupons (see §5) |
| Pool | `pool_size`, `max_overflow` from settings; total = (API replicas × pool) + (worker replicas × pool) must stay under `max_connections` |

## 2. Required constraints (examples that must exist)
- `users.email_normalized` UNIQUE (lowercased, trimmed)
- `product_variants.sku` UNIQUE
- `inventory_items`: `CHECK (on_hand >= 0)`, `CHECK (reserved >= 0)`, `CHECK (reserved <= on_hand)`, UNIQUE `(variant_id, warehouse_id)`
- `payments.provider_reference` UNIQUE per provider
- `payment_webhook_events (provider, event_id)` UNIQUE
- `coupon_redemptions (coupon_id, order_id)` UNIQUE
- `idempotency_keys (scope, key)` UNIQUE
- `orders.order_number` UNIQUE
- `processed_events (handler, event_id)` UNIQUE

## 3. Indexing checklist
FKs · status columns used in filters · `orders(customer_id, created_at DESC)` · `products(slug)` · `variants(sku)` · `payments(provider_reference)` · `inventory_items(variant_id)` · partial indexes for "active" rows · `GIN` on `tsvector` for catalog search (Phase 03). Add an index only with a query that needs it (record the query in the migration docstring).

## 4. Session & Unit of Work

```python
# shared/application/unit_of_work.py
class UnitOfWork(Protocol):
    async def __aenter__(self) -> "UnitOfWork": ...
    async def __aexit__(self, *exc) -> None: ...      # rollback on exception
    async def commit(self) -> None: ...               # flushes aggregate events to outbox, then commits
    def collect(self, events: Iterable[DomainEvent]) -> None: ...
```
- One `AsyncSession` per UoW. Request-scoped via `api/dependencies/database.py`.
- Repositories receive the session from the UoW; they never commit.
- Use cases own the transaction boundary: `async with uow: ...; await uow.commit()`.
- `expire_on_commit=False`.

## 5. Concurrency recipes (copy these, don't invent)

**Reserve stock atomically (no read-then-write):**
```sql
UPDATE inventory_items
   SET reserved = reserved + :qty, updated_at = now()
 WHERE variant_id = :variant_id AND warehouse_id = :warehouse_id
   AND (on_hand - reserved) >= :qty;
-- rowcount == 0  ->  InsufficientStock
```
**Commit a reservation (after payment):** `on_hand = on_hand - qty, reserved = reserved - qty` in one statement, and insert a `stock_movements` row.
**Release/expire:** `reserved = reserved - qty` guarded by `reserved >= qty`.

**Coupon usage limit:**
```sql
UPDATE coupons SET usage_count = usage_count + 1
 WHERE id = :id AND (usage_limit IS NULL OR usage_count < usage_limit);
```
**Multiple rows to lock** (multi-item reserve): always process variant IDs in sorted order to avoid deadlocks.

## 6. Transactional outbox

```
outbox_events(id, event_type, aggregate_type, aggregate_id, payload JSONB,
              occurred_at, available_at, published_at NULL, attempts INT, last_error NULL)
processed_events(handler, event_id, processed_at)  UNIQUE(handler, event_id)
```
1. UoW writes events to `outbox_events` in the same commit as business changes.
2. Relay (Phase 01: inline after-commit dispatcher; Phase 08: Celery task using `SELECT ... FOR UPDATE SKIP LOCKED`) delivers to handlers and sets `published_at`.
3. Failures increment `attempts`, back off via `available_at`. After N attempts → dead-letter state (`attempts >= max`) visible to admins.

## 7. Idempotency store
`idempotency_keys(scope, key, request_hash, response_status, response_body JSONB, locked_at, created_at, expires_at)`.
Flow: insert key (or read existing) → same hash & completed → replay stored response; same key different hash → `409 IDEMPOTENCY_KEY_REUSED`; in-flight → `409 REQUEST_IN_PROGRESS`. Required on: checkout confirm, payment intent/retry, refund initiation.

## 8. Migrations
- One migration per work package that changes schema; message `pXX_wpN_<what>`.
- Always review autogenerate output; remove noise; add constraints/indexes by hand when needed.
- Must `upgrade head` on an empty DB and `downgrade -1` cleanly (tested in CI).
- Never edit a migration after it is merged; add a new one.
- Data seeds (roles/permissions) are **idempotent code** (`scripts/seed_rbac.py`, run on deploy), not migrations.
