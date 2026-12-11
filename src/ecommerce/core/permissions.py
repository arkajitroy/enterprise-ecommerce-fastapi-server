"""Granular RBAC permission catalog (populated per phase)."""

from __future__ import annotations

from enum import StrEnum


class Permission(StrEnum):
    """Canonical resource:action permission strings."""

    # Populated per business phase starting in Phase 02.
