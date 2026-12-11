"""EventBus port for dispatching domain events."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from ecommerce.shared.domain.domain_event import DomainEvent


class EventBus(Protocol):
    """Dispatches committed domain events to registered handlers."""

    async def publish(self, events: Sequence[DomainEvent]) -> None: ...
