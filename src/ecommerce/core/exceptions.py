"""Application-level exception hierarchy mapped to HTTP responses at the API edge."""

from __future__ import annotations

from typing import Any


class AppError(Exception):
    """Base application exception with machine-readable code and HTTP status hint."""

    def __init__(
        self,
        code: str,
        message: str,
        status_hint: int = 400,
        details: dict[str, Any] | list[dict[str, Any]] | None = None,  # structured error payload
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_hint = status_hint
        self.details = details


class NotFoundError(AppError):
    """Resource not found (or hidden due to ownership)."""

    def __init__(
        self,
        message: str = "Resource not found",
        code: str = "NOT_FOUND",
        details: dict[str, Any] | None = None,  # optional structured details
    ) -> None:
        super().__init__(code=code, message=message, status_hint=404, details=details)


class ConflictError(AppError):
    """Resource state conflict (duplicate, version mismatch, idempotency)."""

    def __init__(
        self,
        message: str = "Resource conflict",
        code: str = "CONFLICT",
        details: dict[str, Any] | None = None,  # optional structured details
    ) -> None:
        super().__init__(code=code, message=message, status_hint=409, details=details)


class ForbiddenError(AppError):
    """Authenticated actor lacks permission for the operation."""

    def __init__(
        self,
        message: str = "Forbidden",
        code: str = "FORBIDDEN",
        details: dict[str, Any] | None = None,  # optional structured details
    ) -> None:
        super().__init__(code=code, message=message, status_hint=403, details=details)


class UnauthenticatedError(AppError):
    """Missing, expired, or invalid authentication credentials."""

    def __init__(
        self,
        message: str = "Authentication required",
        code: str = "UNAUTHENTICATED",
        details: dict[str, Any] | None = None,  # optional structured details
    ) -> None:
        super().__init__(code=code, message=message, status_hint=401, details=details)


class ValidationFailedError(AppError):
    """Semantic or domain validation failure."""

    def __init__(
        self,
        message: str = "Validation failed",
        code: str = "VALIDATION_ERROR",
        details: dict[str, Any] | list[dict[str, Any]] | None = None,  # field error details
    ) -> None:
        super().__init__(code=code, message=message, status_hint=422, details=details)


class InvalidStateTransitionError(AppError):
    """Aggregate state machine transition is not allowed."""

    def __init__(
        self,
        message: str = "Invalid state transition",
        code: str = "INVALID_STATE_TRANSITION",
        details: dict[str, Any] | None = None,  # optional state transition metadata
    ) -> None:
        super().__init__(code=code, message=message, status_hint=409, details=details)


class UpstreamError(AppError):
    """External upstream dependency failure (payment gateway, storage, etc.)."""

    def __init__(
        self,
        message: str = "Upstream service error",
        code: str = "UPSTREAM_ERROR",
        details: dict[str, Any] | None = None,  # sanitized upstream metadata
    ) -> None:
        super().__init__(code=code, message=message, status_hint=502, details=details)
