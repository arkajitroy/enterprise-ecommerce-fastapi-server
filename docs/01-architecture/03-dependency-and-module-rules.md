# 03 — Dependency & Module Rules

These rules are enforced by tooling (import-linter) from Phase 01. A violation fails CI.

## 1. Layer import matrix (inside a module)

| From ↓ / To → | presentation | application | domain | infrastructure |
|---|---|---|---|---|
| presentation | ✔ | ✔ | ✔ (enums/exceptions only) | ✘ |
| application | ✘ | ✔ | ✔ | ✘ |
| domain | ✘ | ✘ | ✔ | ✘ |
| infrastructure | ✘ | ✔ | ✔ | ✔ |

`bootstrap/container.py` is the **only** place allowed to import infrastructure and application together (composition root).

## 2. Cross-module rules

1. A module owns its tables and business rules. No other module reads or writes them via SQL/ORM.
2. Other modules may import **only** `modules.<name>.contracts` (Protocols, DTOs, event classes, enums intended to be public).
3. Synchronous collaboration = call a **contract Protocol**; the implementing adapter lives in the owner's `infrastructure/adapters/` and is wired in `bootstrap/container.py`.
4. Asynchronous side effects = **domain events** through the outbox. Consumers must be idempotent.
5. No circular dependencies between modules. Allowed dependency direction (arrows = "may depend on contracts of"):

```
identity ◄─ customers
catalog ◄─ pricing ◄─ cart ◄─ checkout ◄─ orders ◄─ payments
catalog ◄─ inventory ◄───────┘   ▲             ▲
promotions ◄──────────────── cart/checkout       └─ shipping, returns
orders ◄─ reviews, returns, shipping, notifications, analytics, admin
```
   Exact consumers per module are in `05-domain-map.md`. If you need an arrow that is not listed, **stop and ask** — use an event instead.
6. `shared/` is small and stable: kernel types only (Entity, Money, DomainEvent, ports like Clock/UnitOfWork). No business rules.
7. `core/` holds generic cross-cutting code. Business-specific exceptions never go in `core/exceptions.py`.

## 3. Collaboration patterns

| Need | Pattern | Example |
|---|---|---|
| Ask another module a question | Query contract | `PricingContract.get_effective_prices(variant_ids)` |
| Tell another module to do something in the same transaction | Command contract (same UoW) | `InventoryContract.reserve(items, ttl)` called by checkout |
| React to something that happened | Event + idempotent handler | `OrderPaid` → notifications sends email |
| Show data from another module in a response | Query contract returning a DTO; compose in a use case | order detail enriched with shipment status |

**Same-transaction rule:** contract commands that must be atomic with the caller (reserve stock, redeem coupon) accept the caller's `UnitOfWork`/session via the shared `UnitOfWork` abstraction. Calls to **external systems** (gateways, courier APIs, email) never run inside a DB transaction.

## 4. Event rules
- Event class lives in the **emitting** module's `contracts.py`. Past tense. Immutable dataclass: `event_id`, `occurred_at`, `aggregate_id`, plus minimal payload (IDs and facts, not whole aggregates).
- Aggregates collect events; the Unit of Work writes them to `outbox_events` in the same transaction as the state change.
- Consumers declare handlers in `application/event_handlers.py`; subscriptions are listed explicitly in `bootstrap/event_subscriptions.py`.
- Delivery is **at least once**. Every handler is idempotent (use `processed_events(handler, event_id)` unique constraint or naturally idempotent writes).

## 5. Authorization rules
- Router authenticates (`Depends(get_actor)`) and passes `Actor` to the use case.
- **Use case authorizes** (`actor.require(Permission.ORDERS_CANCEL)` and ownership checks like "this order belongs to actor").
- Router-level coarse guards (`Depends(require_permission(...))`) are allowed **in addition**, never instead.

## 6. import-linter configuration (add in Phase 01)

```toml
[tool.importlinter]
root_packages = ["ecommerce"]
include_external_packages = true

[[tool.importlinter.contracts]]
name = "Domain is framework-free"
type = "forbidden"
source_modules = ["ecommerce.modules.*.domain", "ecommerce.shared.domain"]
forbidden_modules = ["fastapi", "sqlalchemy", "redis", "celery", "httpx", "starlette"]

[[tool.importlinter.contracts]]
name = "Application does not import infrastructure or presentation"
type = "forbidden"
source_modules = ["ecommerce.modules.*.application"]
forbidden_modules = ["ecommerce.modules.*.infrastructure", "ecommerce.modules.*.presentation",
                     "sqlalchemy", "fastapi"]

[[tool.importlinter.contracts]]
name = "Modules only touch each other's contracts"
type = "forbidden"
# Generate one contract per module pair in Phase 01 script `scripts/gen_import_contracts.py`:
# source: ecommerce.modules.<a>   forbidden: ecommerce.modules.<b>.{domain,application,infrastructure,presentation}
# ignore: ecommerce.modules.<b>.contracts
source_modules = ["ecommerce.modules.*"]
forbidden_modules = ["ecommerce.modules.*.domain", "ecommerce.modules.*.application",
                     "ecommerce.modules.*.infrastructure", "ecommerce.modules.*.presentation"]
allow_indirect_imports = true
```
> The wildcard/same-module exemption is easiest to maintain with a small generator script that emits one `forbidden` contract per ordered module pair. The Phase 01 work package `P01-WP2` creates it. Whatever mechanism is used, the *behaviour* above is mandatory.

## 7. Dependency injection
- Use FastAPI `Depends` at the edge. Per-module `presentation/dependencies.py` builds use cases from `bootstrap/container.py`.
- No global mutable singletons for services. Settings, engine and Redis client are created in lifespan and stored on `app.state`.
- Use `Protocol` for ports. Don't create an interface for a class that has exactly one implementation **and** no cross-boundary use.
