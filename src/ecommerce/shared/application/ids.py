"""Application ID generator."""

from __future__ import annotations

from uuid import UUID, uuid4


def new_id() -> UUID:
    """Generate a new UUID primary key (ADR-008)."""
    return uuid4()
