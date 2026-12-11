"""Standard API response envelopes and helpers."""

from __future__ import annotations

import structlog
from pydantic import BaseModel


def _current_request_id() -> str | None:
    ctx = structlog.contextvars.get_contextvars()
    req_id = ctx.get("request_id")
    return str(req_id) if req_id is not None else None


class Meta(BaseModel):
    """Response metadata."""

    request_id: str | None = None
    page: int | None = None
    page_size: int | None = None
    total: int | None = None
    has_next: bool | None = None
    next_cursor: str | None = None


class Envelope[T](BaseModel):
    """Standard single-item response envelope."""

    data: T | None = None
    meta: Meta = Meta()
    error: dict[str, object] | None = None


class ListEnvelope[T](BaseModel):
    """Standard paginated list response envelope."""

    data: list[T]
    meta: Meta = Meta()
    error: dict[str, object] | None = None


def ok[T](data: T, *, request_id: str | None = None) -> Envelope[T]:
    """Build a success Envelope."""
    return Envelope(
        data=data,
        meta=Meta(request_id=request_id or _current_request_id()),
        error=None,
    )


def ok_list[T](
    items: list[T],
    *,
    request_id: str | None = None,
    page: int | None = None,
    page_size: int | None = None,
    total: int | None = None,
    has_next: bool | None = None,
    next_cursor: str | None = None,
) -> ListEnvelope[T]:
    """Build a success ListEnvelope."""
    return ListEnvelope(
        data=items,
        meta=Meta(
            request_id=request_id or _current_request_id(),
            page=page,
            page_size=page_size,
            total=total,
            has_next=has_next,
            next_cursor=next_cursor,
        ),
        error=None,
    )
