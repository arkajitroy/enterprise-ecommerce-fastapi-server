"""Structured logging with structlog, stdlib bridge, and sensitive-field redaction."""

from __future__ import annotations

import logging
import sys
from collections.abc import MutableMapping
from typing import Any, cast

import structlog

from ecommerce.core.config import LogFormat
from ecommerce.core.constants import REDACTED_VALUE, SENSITIVE_KEYS


def _redact_value(value: object) -> object:
    if isinstance(value, dict):
        typed_dict = cast(dict[object, object], value)
        return {
            k: (REDACTED_VALUE if str(k).lower() in SENSITIVE_KEYS else _redact_value(v))
            for k, v in typed_dict.items()
        }
    if isinstance(value, list):
        typed_list = cast(list[object], value)
        return [_redact_value(item) for item in typed_list]
    return value


def redact_sensitive_fields(
    _logger: object,
    _method_name: str,
    event_dict: MutableMapping[str, Any],  # structlog EventDict is MutableMapping[str, Any]
) -> MutableMapping[str, Any]:
    """Structlog processor that redacts passwords, tokens, and authorization headers."""
    for key in list(event_dict.keys()):
        if key.lower() in SENSITIVE_KEYS:
            event_dict[key] = REDACTED_VALUE
        else:
            event_dict[key] = _redact_value(event_dict[key])
    return event_dict


def configure_logging(log_level: str = "INFO", log_format: LogFormat = LogFormat.JSON) -> None:
    """Configure structlog and bridge stdlib logging through structlog formatting."""
    shared_processors: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        redact_sensitive_fields,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    renderer: structlog.types.Processor = (
        structlog.processors.JSONRenderer()
        if log_format == LogFormat.JSON
        else structlog.dev.ConsoleRenderer()
    )

    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=shared_processors,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            renderer,
        ],
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    for noisy in ("uvicorn.access", "uvicorn.error"):
        logging.getLogger(noisy).handlers.clear()
        logging.getLogger(noisy).propagate = True
