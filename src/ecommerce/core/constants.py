"""Application-wide constants."""

from __future__ import annotations

REQUEST_ID_HEADER = "X-Request-ID"
IDEMPOTENCY_KEY_HEADER = "Idempotency-Key"
CART_TOKEN_HEADER = "X-Cart-Token"  # noqa: S105

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

REDACTED_VALUE = "***REDACTED***"
SENSITIVE_KEYS: frozenset[str] = frozenset(
    {
        "password",
        "passwd",
        "secret",
        "token",
        "access_token",
        "refresh_token",
        "authorization",
        "cookie",
        "set-cookie",
        "api_key",
        "apikey",
        "jwt_secret",
        "secret_key",
        "webhook_secret",
        "client_secret",
    }
)
