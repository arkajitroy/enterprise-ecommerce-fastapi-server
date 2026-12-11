# Coding Standards

## 1. Python & tooling
- Python 3.13, UV, `src/` layout, package `ecommerce`.
- Ruff: line length 100; rules `E,F,I,B,UP,ASYNC,S,SIM,PL,RUF,C4,PT,TID` (tests may ignore `S101`).
- Pyright **strict**. No bare `Any`; if unavoidable use `# type: ignore[code]  # reason`.
- `from __future__ import annotations` not required (3.13). Use `X | None`, built-in generics.
- Every file < ~300 lines; every function does one thing.

## 2. Naming

| Item | Convention |
|---|---|
| Files/modules | `snake_case.py` |
| Classes | `PascalCase`; no `I` prefix on interfaces |
| Use case | `VerbNounUseCase`, single public `async execute(actor, command) -> Result` |
| Command/Query/DTO | `@dataclass(frozen=True, slots=True)` |
| Ports | `Protocol` named `NounRepository` / `NounGateway` / `NounPort` |
| ORM | `NounModel` with `__tablename__` plural |
| Pydantic | `XCreateRequest`, `XUpdateRequest`, `XResponse`, `XListResponse` |
| Events | past-tense `OrderPaid` |
| Exceptions | `NounVerbError` or `NounNotFoundError` deriving from module base |
| Constants | `UPPER_SNAKE` in `constants.py` |
| JSON keys | `snake_case`; URL paths `kebab-case` plural nouns |
| Error codes | `UPPER_SNAKE` (`PRODUCT_NOT_FOUND`) |

## 3. Typing & data
- Commands/results are dataclasses, **not** Pydantic models. Pydantic is used for HTTP schemas and settings only.
- Never return ORM models from repositories (Lite: return DTOs; Full: return domain entities).
- IDs are `uuid.UUID`. Money is `Money`/`Decimal`. Times are tz-aware `datetime`.
- Use `StrEnum` for enums.

## 4. Async rules
- No blocking I/O in `async def` (file, requests, CPU-heavy PDF/image work → `anyio.to_thread.run_sync`).
- `asyncio.gather` only over independent I/O that does **not** share a session.
- Every outbound HTTP call: explicit `timeout` (connect 3s, read 10s default), bounded retries with jitter on idempotent calls only.

## 5. Errors
- Domain/application errors derive from `core.exceptions.AppError(code, message, http_status_hint, details)`; each module defines its own subclasses.
- Handlers in `api/errors/handlers.py` convert `AppError`, `RequestValidationError`, `HTTPException`, and unhandled `Exception` to the standard envelope. Unhandled → log with request ID, return generic `INTERNAL_ERROR`.
- Don't catch broad `Exception` except at process boundaries (handlers, task wrappers).

## 6. Logging
- `structlog`; JSON in non-dev. Always bind `request_id`; add `user_id`, `order_id` etc. as structured fields.
- Never log: passwords, tokens, full card data, webhook secrets, full PII payloads. Use redaction processor.

## 7. Reference slice (copy this shape)

```python
# modules/orders/application/commands.py
@dataclass(frozen=True, slots=True)
class CancelOrderCommand:
    order_id: UUID
    reason: str

# modules/orders/application/use_cases/cancel_order.py
class CancelOrderUseCase:
    def __init__(self, uow: UnitOfWork, orders: OrderRepository, clock: Clock) -> None: ...

    async def execute(self, actor: Actor, cmd: CancelOrderCommand) -> OrderDTO:
        async with self._uow:
            order = await self._orders.get_for_update(cmd.order_id)
            if order is None or not actor.can_access_order(order.customer_id):
                raise OrderNotFoundError(cmd.order_id)          # 404, don't leak
            if not actor.is_owner(order.customer_id):
                actor.require(Permission.ORDERS_CANCEL)
            order.cancel(reason=cmd.reason, now=self._clock.now())   # domain rule + event
            await self._orders.save(order)
            self._uow.collect(order.pull_events())
            await self._uow.commit()
        return OrderDTO.from_entity(order)

# modules/orders/presentation/router.py
@router.post("/{order_id}/cancel", response_model=Envelope[OrderResponse])
async def cancel_order(order_id: UUID, body: CancelOrderRequest,
                       actor: Actor = Depends(get_actor),
                       use_case: CancelOrderUseCase = Depends(get_cancel_order_use_case)):
    dto = await use_case.execute(actor, CancelOrderCommand(order_id, body.reason))
    return ok(OrderResponse.from_dto(dto))
```

## 8. Comments & docs
- Docstrings on use cases, ports, and non-obvious domain methods (what + invariants).
- Each phase updates `docs/blueprint/05-appendices/route-inventory.md` status column if a route's behaviour changed.
