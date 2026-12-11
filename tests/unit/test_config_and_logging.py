"""Unit tests for core configuration and structured logging."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from ecommerce.core.config import AppEnv, LogFormat, Settings, get_settings
from ecommerce.core.constants import REDACTED_VALUE
from ecommerce.core.logging import configure_logging, redact_sensitive_fields


@pytest.mark.unit
def test_settings_load_grouped_views(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_NAME", "Shop API")
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "https://a.example, https://b.example")
    get_settings.cache_clear()
    settings = Settings(_env_file=None)  # type: ignore[call-arg]

    assert settings.app.name == "Shop API"
    assert settings.api.cors_allowed_origins == ["https://a.example", "https://b.example"]
    assert settings.database.pool_size == 10
    assert settings.security.access_token_ttl_minutes == 15
    assert settings.observability.log_format == LogFormat.JSON


@pytest.mark.unit
@pytest.mark.parametrize(
    ("overrides", "expected_msg"),
    [
        ({"debug": True}, "DEBUG must be false"),
        ({"debug": False, "docs_enabled": True}, "DOCS_ENABLED must be false"),
        (
            {"debug": False, "docs_enabled": False, "jwt_secret": "short"},
            "JWT_SECRET",
        ),
        (
            {
                "debug": False,
                "docs_enabled": False,
                "jwt_secret": "prod-super-strong-secret-key-at-least-32-bytes",
                "storage_secret_key": "minioadmin",
            },
            "STORAGE_SECRET_KEY",
        ),
    ],
)
def test_production_validator_rejects_insecure_settings(
    overrides: dict[str, object],
    expected_msg: str,
) -> None:
    with pytest.raises(ValidationError, match=expected_msg):
        Settings(
            _env_file=None,  # type: ignore[call-arg]
            app_env=AppEnv.PRODUCTION,
            **overrides,  # type: ignore[arg-type]
        )


@pytest.mark.unit
def test_production_validator_accepts_hardened_settings() -> None:
    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        app_env=AppEnv.PRODUCTION,
        debug=False,
        docs_enabled=False,
        jwt_secret="x" * 40,
        storage_secret_key="strong-prod-storage-secret",
    )
    assert settings.app.env == AppEnv.PRODUCTION


@pytest.mark.unit
def test_redact_sensitive_fields_recursive() -> None:
    payload: dict[str, object] = {
        "event": "user_login",
        "password": "secret-password",
        "headers": {"Authorization": "Bearer abc.def.ghi", "X-Request-ID": "req-1"},
        "items": [{"token": "tok-123", "sku": "SKU-1"}],
    }
    redacted = redact_sensitive_fields(None, "info", payload)
    assert redacted["password"] == REDACTED_VALUE
    assert redacted["headers"] == {"Authorization": REDACTED_VALUE, "X-Request-ID": "req-1"}
    assert redacted["items"] == [{"token": REDACTED_VALUE, "sku": "SKU-1"}]


@pytest.mark.unit
def test_configure_logging_smoke() -> None:
    configure_logging(log_level="DEBUG", log_format=LogFormat.CONSOLE)
    configure_logging(log_level="INFO", log_format=LogFormat.JSON)
