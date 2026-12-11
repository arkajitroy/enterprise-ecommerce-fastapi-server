"""Global FastAPI exception handlers returning the standard error envelope."""

from __future__ import annotations

from typing import Any

import structlog
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from ecommerce.api.errors.error_schemas import ErrorDetail, ErrorEnvelope
from ecommerce.core.exceptions import AppError
from ecommerce.core.responses import Meta

logger = structlog.get_logger(__name__)


def _resolve_request_id(request: Request) -> str | None:
    state_req_id = getattr(request.state, "request_id", None)
    if state_req_id is not None:
        return str(state_req_id)
    ctx_req_id = structlog.contextvars.get_contextvars().get("request_id")
    return str(ctx_req_id) if ctx_req_id is not None else None


def _error_response(
    *,
    status_code: int,
    code: str,
    message: str,
    request: Request,
    details: dict[str, Any] | list[dict[str, Any]] | None = None,  # structured error details
) -> JSONResponse:
    envelope = ErrorEnvelope(
        data=None,
        meta=Meta(request_id=_resolve_request_id(request)),
        error=ErrorDetail(code=code, message=message, details=details),
    )
    return JSONResponse(status_code=status_code, content=envelope.model_dump(mode="json"))


async def app_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle domain/application AppError instances."""
    if not isinstance(exc, AppError):
        return await unhandled_exception_handler(request, exc)
    return _error_response(
        status_code=exc.status_hint,
        code=exc.code,
        message=exc.message,
        request=request,
        details=exc.details,
    )


async def validation_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle FastAPI/Pydantic RequestValidationError."""
    if not isinstance(exc, RequestValidationError):
        return await unhandled_exception_handler(request, exc)
    details: list[dict[str, Any]] = [
        {
            "loc": [str(part) for part in err.get("loc", ())],
            "msg": str(err.get("msg", "")),
            "type": str(err.get("type", "")),
        }
        for err in exc.errors()
    ]
    return _error_response(
        status_code=422,
        code="VALIDATION_ERROR",
        message="Request validation failed",
        request=request,
        details=details,
    )


async def http_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle Starlette/FastAPI HTTPException."""
    if not isinstance(exc, HTTPException):
        return await unhandled_exception_handler(request, exc)
    code_map = {
        400: "BAD_REQUEST",
        401: "UNAUTHENTICATED",
        403: "FORBIDDEN",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
        409: "CONFLICT",
        429: "RATE_LIMITED",
    }
    code = code_map.get(exc.status_code, f"HTTP_{exc.status_code}")
    message = exc.detail
    return _error_response(
        status_code=exc.status_code,
        code=code,
        message=message,
        request=request,
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions without leaking stack traces."""
    logger.exception("unhandled_exception", exc_info=exc)
    return _error_response(
        status_code=500,
        code="INTERNAL_ERROR",
        message="An unexpected internal error occurred.",
        request=request,
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register global exception handlers on the FastAPI application."""
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
