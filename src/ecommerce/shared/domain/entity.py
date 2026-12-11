"""Base Entity class with domain event collection."""

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import UUID

from ecommerce.shared.domain.domain_event import DomainEvent


def _empty_events() -> list[DomainEvent]:
    return []


@dataclass(eq=False)
class Entity:
    """Base aggregate/entity with identity equality and outbox event collection."""

    id: UUID
    _events: list[DomainEvent] = field(default_factory=_empty_events, init=False, repr=False)

    def record_event(self, event: DomainEvent) -> None:
        """Record a domain event to be flushed on unit-of-work commit."""
        self._events.append(event)

    def pull_events(self) -> list[DomainEvent]:
        """Return and clear all pending domain events."""
        events = list(self._events)
        self._events.clear()
        return events

    def __eq__(self, other: object) -> bool:
        if type(self) is not type(other) or not isinstance(other, Entity):
            return False
        return self.id == other.id

    def __hash__(self) -> int:
        return hash((type(self), self.id))
