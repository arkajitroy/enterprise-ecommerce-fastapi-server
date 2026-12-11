"""Audit logger port."""

from __future__ import annotations

from typing import Any, Protocol
from uuid import UUID


class AuditLogger(Protocol):
    """Append-only audit trail port."""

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
    ) -> None: ...
