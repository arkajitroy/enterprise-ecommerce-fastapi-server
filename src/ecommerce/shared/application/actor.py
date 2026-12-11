"""Authenticated actor context passed to every use case."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Self
from uuid import UUID

from ecommerce.core.exceptions import ForbiddenError, UnauthenticatedError


def _empty_str_set() -> frozenset[str]:
    return frozenset()


@dataclass(frozen=True, slots=True)
class Actor:
    """Represents the caller executing a use case."""

    user_id: UUID | None
    roles: frozenset[str] = field(default_factory=_empty_str_set)
    permissions: frozenset[str] = field(default_factory=_empty_str_set)

    @classmethod
    def anonymous(cls) -> Self:
        """Return an unauthenticated anonymous actor."""
        return cls(user_id=None)

    @property
    def is_authenticated(self) -> bool:
        return self.user_id is not None

    def require(self, permission: str) -> None:
        """Enforce authentication and permission check."""
        if self.user_id is None:
            raise UnauthenticatedError()
        if permission not in self.permissions:
            raise ForbiddenError(f"Missing required permission: {permission}")

    def is_owner(self, owner_id: UUID | None) -> bool:
        """Return True if actor is authenticated and owns the resource."""
        return self.user_id is not None and owner_id is not None and self.user_id == owner_id
