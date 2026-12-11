"""Integration tests for UoW->outbox, inline dispatch idempotency, and idempotency store."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from uuid import UUID

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from ecommerce.bootstrap.event_subscriptions import EventSubscription
from ecommerce.core.config import OutboxRelayMode
from ecommerce.core.exceptions import ConflictError
from ecommerce.infrastructure.database.outbox import OutboxEventModel
from ecommerce.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from ecommerce.infrastructure.idempotency.store import IdempotencyStore, hash_request_body
from ecommerce.infrastructure.messaging.event_bus import InProcessEventBus
from ecommerce.shared.application.clock import FakeClock
from ecommerce.shared.application.ids import new_id
from ecommerce.shared.domain.domain_event import DomainEvent


@dataclass(frozen=True, slots=True)
class _OrderCreated(DomainEvent):
    order_number: str


@pytest.mark.integration
async def test_uow_rollback_writes_no_outbox_rows(
    db_session: AsyncSession,
    fake_clock: FakeClock,
) -> None:
    event = _OrderCreated(
        event_id=new_id(),
        occurred_at=fake_clock.now(),
        aggregate_type="Order",
        aggregate_id="ord-1",
        order_number="ORD-001",
    )

    async def _failing_uow() -> None:
        async with SqlAlchemyUnitOfWork(
            session=db_session,
            clock=fake_clock,
            relay_mode=OutboxRelayMode.WORKER,
        ) as uow:
            uow.collect([event])
            raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        await _failing_uow()

    row = await db_session.scalar(
        select(OutboxEventModel).where(OutboxEventModel.id == event.event_id)
    )
    assert row is None


@pytest.mark.integration
async def test_inline_dispatch_is_idempotent(
    db_engine: Any,  # AsyncEngine from fixture
    fake_clock: FakeClock,
) -> None:
    session_factory = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)
    calls: list[UUID] = []

    async def _handle(
        event_id: UUID,
        _event_type: str,
        _payload: dict[str, Any],
        _sf: async_sessionmaker[AsyncSession],
    ) -> None:
        calls.append(event_id)

    bus = InProcessEventBus(
        session_factory=session_factory,
        clock=fake_clock,
        subscriptions={"_OrderCreated": [EventSubscription("test_handler", _handle)]},
    )
    event = _OrderCreated(
        event_id=new_id(),
        occurred_at=fake_clock.now(),
        aggregate_type="Order",
        aggregate_id="ord-2",
        order_number="ORD-002",
    )

    async with (
        session_factory() as session,
        SqlAlchemyUnitOfWork(
            session=session,
            clock=fake_clock,
            event_bus=bus,
            relay_mode=OutboxRelayMode.INLINE,
        ) as uow,
    ):
        uow.collect([event])
        await uow.commit()

    # Re-publishing the exact same event must be a no-op for the handler.
    await bus.publish([event])
    assert calls == [event.event_id]


@pytest.mark.integration
async def test_idempotency_replay_and_conflict(
    db_session: AsyncSession,
    fake_clock: FakeClock,
) -> None:
    store = IdempotencyStore(clock=fake_clock)
    body_hash = hash_request_body(b'{"amount":100}')

    first = await store.begin(db_session, scope="checkout", key="k1", request_hash=body_hash)
    assert first is None
    await store.complete(db_session, scope="checkout", key="k1", status_code=201, body={"ok": True})

    replay = await store.begin(db_session, scope="checkout", key="k1", request_hash=body_hash)
    assert replay is not None
    assert replay.status_code == 201
    assert replay.body == {"ok": True}

    with pytest.raises(ConflictError) as exc_info:
        await store.begin(
            db_session,
            scope="checkout",
            key="k1",
            request_hash=hash_request_body(b'{"amount":200}'),
        )
    assert exc_info.value.code == "IDEMPOTENCY_KEY_REUSED"
