"""Offset and cursor pagination primitives."""

from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from typing import cast
from uuid import UUID

from pydantic import BaseModel, Field

from ecommerce.core.constants import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
from ecommerce.core.exceptions import ValidationFailedError


class PageParams(BaseModel):
    """Offset-based pagination query parameters."""

    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size


class CursorParams(BaseModel):
    """Cursor-based pagination query parameters."""

    cursor: str | None = None
    limit: int = Field(default=DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE)


@dataclass(frozen=True, slots=True)
class Page[T]:
    """In-memory page container returned by repositories/queries."""

    items: list[T]
    total: int | None = None
    page: int | None = None
    page_size: int | None = None
    has_next: bool = False
    next_cursor: str | None = None


def encode_cursor(sort_key: str, item_id: UUID | str) -> str:
    """Encode `(sort_key, id)` into an opaque URL-safe base64 cursor."""
    payload = json.dumps({"k": sort_key, "id": str(item_id)}, separators=(",", ":")).encode("utf-8")
    return base64.urlsafe_b64encode(payload).decode("ascii").rstrip("=")


def decode_cursor(cursor: str) -> tuple[str, str]:
    """Decode an opaque cursor back into `(sort_key, id)`."""
    try:
        padded = cursor + "=" * (-len(cursor) % 4)
        raw = base64.urlsafe_b64decode(padded.encode("ascii"))
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict) or "k" not in data or "id" not in data:
            raise ValueError("Invalid cursor structure")
        typed_data = cast(dict[str, object], data)
        return str(typed_data["k"]), str(typed_data["id"])
    except Exception as exc:
        raise ValidationFailedError(
            message="Invalid pagination cursor", code="INVALID_CURSOR"
        ) from exc
