"""Error payload schemas matching the standard API envelope."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from ecommerce.core.responses import Meta


class ErrorDetail(BaseModel):
    """Machine-readable error object."""

    code: str
    message: str
    details: dict[str, Any] | list[dict[str, Any]] | None = None  # structured validation/error info


class ErrorEnvelope(BaseModel):
    """Standard error response envelope."""

    data: None = None
    meta: Meta
    error: ErrorDetail
