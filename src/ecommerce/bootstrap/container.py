"""Application composition root wiring shared ports to infrastructure adapters."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from ecommerce.core.config import OutboxRelayMode, Settings
from ecommerce.infrastructure.audit.sqlalchemy_audit_logger import SqlAlchemyAuditLogger
from ecommerce.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from ecommerce.infrastructure.idempotency.store import IdempotencyStore
from ecommerce.infrastructure.messaging.event_bus import InProcessEventBus
from ecommerce.shared.application.clock import Clock, SystemClock
from ecommerce.shared.application.events import EventBus


@dataclass(slots=True)
class Container:
    """Holds shared infrastructure singletons and factories."""

    settings: Settings
    clock: Clock
    session_factory: async_sessionmaker[AsyncSession]
    event_bus: EventBus
    idempotency_store: IdempotencyStore

    def uow(self, session: AsyncSession) -> SqlAlchemyUnitOfWork:
        """Build a request/task-scoped Unit of Work."""
        return SqlAlchemyUnitOfWork(
            session=session,
            clock=self.clock,
            event_bus=self.event_bus,
            relay_mode=self.settings.observability.outbox_relay_mode,
        )

    def audit_logger(self, session: AsyncSession) -> SqlAlchemyAuditLogger:
        """Build a session-scoped AuditLogger."""
        return SqlAlchemyAuditLogger(session=session, clock=self.clock)


def build_container(
    *,
    settings: Settings,
    session_factory: async_sessionmaker[AsyncSession],
    clock: Clock | None = None,
    event_bus: EventBus | None = None,
) -> Container:
    """Construct the application Container."""
    resolved_clock = clock or SystemClock()
    resolved_bus: EventBus = event_bus or InProcessEventBus(
        session_factory=session_factory,
        clock=resolved_clock,
    )
    if settings.observability.outbox_relay_mode not in (
        OutboxRelayMode.INLINE,
        OutboxRelayMode.WORKER,
    ):
        raise ValueError(
            f"Unsupported outbox relay mode: {settings.observability.outbox_relay_mode}"
        )
    return Container(
        settings=settings,
        clock=resolved_clock,
        session_factory=session_factory,
        event_bus=resolved_bus,
        idempotency_store=IdempotencyStore(clock=resolved_clock),
    )
