"""Explicit registry mapping domain event types to their handler factories."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

EventHandlerFn = Callable[
    [UUID, str, dict[str, Any], async_sessionmaker[AsyncSession]],
    Awaitable[None],
]


@dataclass(frozen=True, slots=True)
class EventSubscription:
    """Named handler subscription for idempotent event processing."""

    handler_name: str
    handler: EventHandlerFn


# Populated per business phase as modules subscribe to domain events.
EVENT_SUBSCRIPTIONS: dict[str, list[EventSubscription]] = {}
