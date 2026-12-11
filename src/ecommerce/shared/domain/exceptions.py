"""Framework-free domain exceptions."""

from __future__ import annotations


class InvalidStateTransition(Exception):
    """Raised when an entity state transition violates domain rules."""
