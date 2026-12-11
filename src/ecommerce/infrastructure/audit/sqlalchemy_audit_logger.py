"""SQLAlchemy append-only AuditLogger implementation."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from ecommerce.infrastructure.audit.models import AuditLogModel
from ecommerce.shared.application.clock import Clock
from ecommerce.shared.application.ids import new_id


class SqlAlchemyAuditLogger:
    """Persists immutable audit entries into audit_logs within the active session."""

    def __init__(self, *, session: AsyncSession, clock: Clock) -> None:
        self._session = session
        self._clock = clock

    async def log(
        self,
        *,
        actor_id: UUID | None,
        action: str,
        resource_type: str,
        resource_id: str,
        before: dict[str, Any] | None = None,  # pre-change state snapshot
        after: dict[str, Any] | None = None,  # post-change state snapshot
        ip: str | None = None,
        request_id: str | None = None,
    ) -> None:
        self._session.add(
            AuditLogModel(
                id=new_id(),
                actor_id=actor_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                before=before,
                after=after,
                ip=ip,
                request_id=request_id,
                at=self._clock.now(),
            )
        )
