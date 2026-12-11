"""Base domain event primitive."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any
from uuid import UUID


@dataclass(frozen=True, slots=True)
class DomainEvent:
    """Immutable domain event collected by entities and persisted to the outbox."""

    event_id: UUID
    occurred_at: datetime
    aggregate_type: str
    aggregate_id: str

    @property
    def event_type(self) -> str:
        """Canonical event name."""
        return type(self).__name__

    def to_payload(self) -> dict[str, Any]:  # JSON-serializable event payload
        """Convert event fields into a JSON-safe dictionary."""
        raw = asdict(self)
        serialized: dict[str, Any] = {}
        for key, value in raw.items():
            if isinstance(value, UUID):
                serialized[key] = str(value)
            elif isinstance(value, datetime):
                serialized[key] = value.isoformat()
            else:
                serialized[key] = value
        return serialized
