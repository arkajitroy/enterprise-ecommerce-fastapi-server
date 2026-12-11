"""Injected Clock port and SystemClock / FakeClock implementations."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Protocol


class Clock(Protocol):
    """Time source returning timezone-aware UTC datetimes."""

    def now(self) -> datetime: ...


class SystemClock:
    """Production clock returning current UTC time."""

    def now(self) -> datetime:
        return datetime.now(UTC)


class FakeClock:
    """Deterministic clock for unit and integration tests."""

    def __init__(self, initial: datetime | None = None) -> None:
        self._now = initial or datetime(2026, 1, 1, 12, 0, 0, tzinfo=UTC)

    def now(self) -> datetime:
        return self._now

    def advance(self, **kwargs: float) -> datetime:
        """Advance clock by timedelta keyword args (seconds, minutes, days, etc.)."""
        self._now = self._now + timedelta(**kwargs)
        return self._now
