# 02 — Repository Structure

Target structure. **Create directories only when the phase that needs them runs.** The "Phase" column says when.

```
ecommerce-backend/
├── AGENTS.md                              (01)
├── CLAUDE.md                              (01, optional copy of AGENTS.md)
├── .github/workflows/ ci.yml (01) · deploy.yml (11)
├── alembic/ versions/ env.py script.py.mako        (01)
├── docs/blueprint/                        (01) <- this blueprint
├── scripts/ create_admin.py (02) · seed_rbac.py (02) · seed_demo_data.py (03+) 
├── src/ecommerce/
│   ├── main.py                            ASGI entry: `app = create_app()` only        (01)
│   ├── application.py                     app factory, lifespan, middleware, routers   (01)
│   ├── bootstrap/                                                                       (01)
│   │   ├── container.py                   composition root: wires ports → adapters
│   │   ├── models_registry.py             imports every ORM model for Alembic
│   │   └── event_subscriptions.py         explicit event → handler map
│   ├── core/
│   │   ├── config.py constants.py exceptions.py logging.py security.py
│   │   ├── permissions.py pagination.py responses.py
│   │   └── middleware/ request_id.py logging.py security_headers.py rate_limit.py
│   ├── api/
│   │   ├── dependencies/ authentication.py authorization.py database.py pagination.py idempotency.py
│   │   ├── errors/ handlers.py error_schemas.py
│   │   └── v1/router.py                   ONLY aggregates module routers (no endpoints here)
│   ├── modules/
│   │   ├── identity/        customers/      catalog/       pricing/      media/
│   │   ├── inventory/       cart/           promotions/    checkout/     orders/
│   │   ├── payments/        shipping/       notifications/ returns/      reviews/
│   │   ├── wishlist/        search/ (12)    analytics/ (16)   admin/ (10)
│   ├── infrastructure/
│   │   ├── database/ base.py session.py types.py unit_of_work.py outbox.py
│   │   ├── cache/ redis.py keys.py
│   │   ├── messaging/ event_bus.py outbox_relay.py
│   │   ├── idempotency/  audit/  storage/  email/  payments/  shipping/  search/
│   │   └── observability/
│   ├── shared/
│   │   ├── domain/ entity.py value_object.py domain_event.py money.py
│   │   ├── application/ interfaces.py unit_of_work.py clock.py ids.py actor.py audit.py
│   │   └── types/common.py
│   └── workers/
│       ├── celery_app.py  async_bridge.py
│       ├── tasks/ email_tasks.py invoice_tasks.py inventory_tasks.py order_tasks.py
│       │         payment_tasks.py notification_tasks.py cleanup_tasks.py outbox_tasks.py
│       └── schedules/ inventory_schedule.py abandoned_cart_schedule.py payment_reconciliation_schedule.py
├── tests/ unit/ integration/ api/ contract/ e2e/ factories/ fixtures/ conftest.py
├── deploy/ docker/ compose/ nginx/
├── .env.example  .python-version  alembic.ini  pyproject.toml  uv.lock  Makefile  README.md
```

Notes:
- Single tool config: `ruff` and `pyright` configured inside `pyproject.toml` (no separate `ruff.toml`).
- `src/ecommerce/` is the import namespace (`ecommerce.main:app`). Rename the package created by `uv init`.

---

## Module template — FULL tier

```
modules/orders/
├── __init__.py
├── contracts.py                     PUBLIC surface: Protocols + DTOs + event classes other modules may import
├── presentation/
│   ├── router.py                    customer-facing routes
│   ├── admin_router.py              /admin/... routes owned by this module (if any)
│   ├── dependencies.py              builds use cases from container (Depends)
│   └── schemas/ order_request.py order_response.py
├── application/
│   ├── use_cases/ create_order_from_checkout.py cancel_order.py get_order.py list_orders.py ...
│   ├── commands.py queries.py       frozen dataclasses (inputs)
│   ├── dto.py                       frozen dataclasses (outputs)
│   ├── ports.py                     Protocols: OrderRepository, ... (module-private ports)
│   └── event_handlers.py            handlers for events from other modules
├── domain/
│   ├── entities/ order.py order_item.py
│   ├── value_objects/ order_number.py
│   ├── enums.py
│   ├── events.py
│   ├── policies.py                  pure business policies
│   └── exceptions.py
└── infrastructure/
    ├── persistence/ models.py repositories.py mappers.py
    └── adapters/                    implementations of this module's contracts for other modules
```

## Module template — LITE tier

```
modules/catalog/
├── __init__.py
├── contracts.py
├── presentation/ router.py admin_router.py dependencies.py schemas/
├── application/ use_cases/ commands.py queries.py dto.py ports.py
├── domain/ enums.py value_objects.py exceptions.py        (no entities, no mappers)
└── infrastructure/ models.py repositories.py              (repositories return DTOs)
```

## Naming rules (summary — full list in `02-standards/coding-standards.md`)

| Thing | Pattern | Example |
|---|---|---|
| Use case | `VerbNounUseCase` in `verb_noun.py` | `CancelOrderUseCase` / `cancel_order.py` |
| Command / Query | `VerbNounCommand`, `GetNounQuery` | `CancelOrderCommand` |
| Port | `NounRepository`, `NounGateway`, `NounPort` | `OrderRepository` |
| Adapter | `SqlAlchemyOrderRepository`, `RazorpayGateway` | |
| ORM model | `NounModel` | `OrderModel` |
| Schema | `NounCreateRequest`, `NounResponse` | |
| Event | past tense, `NounVerbed` | `OrderPaid` |
| Table | plural snake_case | `order_items` |
| Router tag | module name | `orders` |
