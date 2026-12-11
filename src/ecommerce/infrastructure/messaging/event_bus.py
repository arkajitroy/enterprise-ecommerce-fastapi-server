"""In-process outbox event bus with processed_events idempotency."""

from __future__ import annotations

from collections.abc import Sequence

import structlog
from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from ecommerce.bootstrap.event_subscriptions import EVENT_SUBSCRIPTIONS, EventSubscription
from ecommerce.infrastructure.database.outbox import OutboxEventModel, ProcessedEventModel
from ecommerce.shared.application.clock import Clock
from ecommerce.shared.application.ids import new_id
from ecommerce.shared.domain.domain_event import DomainEvent

logger = structlog.get_logger(__name__)


class InProcessEventBus:
    """Dispatches committed domain events inline with idempotency tracking."""

    def __init__(
        self,
        *,
        session_factory: async_sessionmaker[AsyncSession],
        clock: Clock,
        subscriptions: dict[str, list[EventSubscription]] | None = None,
    ) -> None:
        self._session_factory = session_factory
        self._clock = clock
        self._subscriptions = subscriptions if subscriptions is not None else EVENT_SUBSCRIPTIONS

    async def _run_subscription(self, event: DomainEvent, sub: EventSubscription) -> None:
        async with self._session_factory() as session:
            async with session.begin():
                # Check if already processed (portable across dialects; PG uses ON CONFLICT).
                dialect_name = session.bind.dialect.name if session.bind is not None else ""
                if dialect_name == "postgresql":
                    stmt = (
                        pg_insert(ProcessedEventModel)
                        .values(
                            id=new_id(),
                            handler=sub.handler_name,
                            event_id=event.event_id,
                            processed_at=self._clock.now(),
                        )
                        .on_conflict_do_nothing(index_elements=["handler", "event_id"])
                    )
                    res = await session.execute(stmt)
                    if (res.rowcount or 0) == 0:  # type: ignore[attr-defined]
                        return
                else:
                    existing = await session.scalar(
                        select(ProcessedEventModel.id).where(
                            ProcessedEventModel.handler == sub.handler_name,
                            ProcessedEventModel.event_id == event.event_id,
                        )
                    )
                    if existing is not None:
                        return
                    session.add(
                        ProcessedEventModel(
                            id=new_id(),
                            handler=sub.handler_name,
                            event_id=event.event_id,
                            processed_at=self._clock.now(),
                        )
                    )

            await sub.handler(
                event.event_id,
                event.event_type,
                event.to_payload(),
                self._session_factory,
            )

    async def publish(self, events: Sequence[DomainEvent]) -> None:
        """Dispatch each event to subscribed handlers and mark outbox rows published."""
        for event in events:
            subs = self._subscriptions.get(event.event_type, [])
            try:
                for sub in subs:
                    await self._run_subscription(event, sub)
                async with self._session_factory() as session, session.begin():
                    await session.execute(
                        update(OutboxEventModel)
                        .where(OutboxEventModel.id == event.event_id)
                        .values(published_at=self._clock.now())
                    )
            except Exception as exc:
                logger.exception(
                    "inline_event_dispatch_failed",
                    event_id=str(event.event_id),
                    event_type=event.event_type,
                    exc_info=exc,
                )
                async with self._session_factory() as session, session.begin():
                    await session.execute(
                        update(OutboxEventModel)
                        .where(OutboxEventModel.id == event.event_id)
                        .values(
                            attempts=OutboxEventModel.attempts + 1,
                            last_error=str(exc)[:1000],
                        )
                    )
