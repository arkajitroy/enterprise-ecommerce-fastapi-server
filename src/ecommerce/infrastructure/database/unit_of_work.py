"""SQLAlchemy Unit of Work with transactional outbox persistence."""

from __future__ import annotations

from collections.abc import Iterable
from types import TracebackType
from typing import Self

from sqlalchemy.ext.asyncio import AsyncSession

from ecommerce.core.config import OutboxRelayMode
from ecommerce.infrastructure.database.outbox import OutboxEventModel
from ecommerce.shared.application.clock import Clock
from ecommerce.shared.application.events import EventBus
from ecommerce.shared.domain.domain_event import DomainEvent


class SqlAlchemyUnitOfWork:
    """Manages an AsyncSession transaction and flushes collected events to outbox_events."""

    def __init__(
        self,
        *,
        session: AsyncSession,
        clock: Clock,
        event_bus: EventBus | None = None,
        relay_mode: OutboxRelayMode = OutboxRelayMode.INLINE,
    ) -> None:
        self.session = session
        self._clock = clock
        self._event_bus = event_bus
        self._relay_mode = relay_mode
        self._collected: list[DomainEvent] = []

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if exc_type is not None:
            await self.rollback()

    def collect(self, events: Iterable[DomainEvent]) -> None:
        """Collect domain events to be persisted on commit."""
        self._collected.extend(events)

    async def commit(self) -> None:
        """Write collected events to outbox_events, commit DB tx, and optionally dispatch."""
        now = self._clock.now()
        pending = list(self._collected)
        for event in pending:
            self.session.add(
                OutboxEventModel(
                    id=event.event_id,
                    event_type=event.event_type,
                    aggregate_type=event.aggregate_type,
                    aggregate_id=event.aggregate_id,
                    payload=event.to_payload(),
                    occurred_at=event.occurred_at,
                    available_at=now,
                    published_at=None,
                    attempts=0,
                    last_error=None,
                )
            )
        await self.session.commit()
        self._collected.clear()

        if pending and self._relay_mode == OutboxRelayMode.INLINE and self._event_bus is not None:
            await self._event_bus.publish(pending)

    async def rollback(self) -> None:
        """Roll back the current DB transaction and discard collected events."""
        self._collected.clear()
        await self.session.rollback()
