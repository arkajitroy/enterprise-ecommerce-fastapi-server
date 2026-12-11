"""Unit of Work protocol."""

from __future__ import annotations

from collections.abc import Iterable
from types import TracebackType
from typing import Protocol, Self

from ecommerce.shared.domain.domain_event import DomainEvent


class UnitOfWork(Protocol):
    """Transactional boundary that flushes domain events to the outbox on commit."""

    async def __aenter__(self) -> Self: ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None: ...

    async def commit(self) -> None: ...

    async def rollback(self) -> None: ...

    def collect(self, events: Iterable[DomainEvent]) -> None: ...
