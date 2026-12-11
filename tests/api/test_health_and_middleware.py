"""API tests for health probes, OpenAPI docs gating, and HTTP middleware."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from ecommerce.application import create_app
from ecommerce.core.config import AppEnv, Settings
from ecommerce.core.middleware.rate_limit import RateLimitMiddleware, RateLimitRule


class _FakeSession:
    async def __aenter__(self) -> _FakeSession:
        return self

    async def __aexit__(self, *_exc: object) -> None:
        return None

    async def execute(self, _stmt: object) -> int:
        return 1


class _FakeRedis:
    async def ping(self) -> bool:
        return True

    async def aclose(self) -> None:
        return None


@pytest.mark.api
async def test_health_endpoints_and_middleware_headers() -> None:
    settings = Settings(_env_file=None, app_env=AppEnv.TEST)  # type: ignore[call-arg]
    app = create_app(settings)
    app.state.session_factory = _FakeSession
    app.state.redis = _FakeRedis()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        live = await client.get("/health/live", headers={"X-Request-ID": "req-abc"})
        assert live.status_code == 200
        assert live.json() == {"status": "ok"}
        assert live.headers["X-Request-ID"] == "req-abc"
        assert live.headers["X-Content-Type-Options"] == "nosniff"
        assert live.headers["X-Frame-Options"] == "DENY"

        startup = await client.get("/health/startup")
        assert startup.status_code == 200

        ready = await client.get("/health/ready")
        assert ready.status_code == 200
        assert ready.json()["checks"] == {"database": "ok", "redis": "ok"}

        docs = await client.get("/docs")
        assert docs.status_code == 200


@pytest.mark.api
async def test_docs_disabled_and_rate_limit_fallback() -> None:
    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        app_env=AppEnv.TEST,
        docs_enabled=False,
        rate_limit_enabled=True,
    )
    app = create_app(settings)
    app.state.session_factory = None
    app.state.redis = None

    @app.get("/ping")
    async def _ping() -> dict[str, bool]:
        return {"ok": True}

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        docs = await client.get("/docs")
        assert docs.status_code == 404

        ping = await client.get("/ping")
        assert ping.status_code == 200
        assert "X-RateLimit-Limit" in ping.headers
        assert "X-RateLimit-Remaining" in ping.headers

        ready = await client.get("/health/ready")
        assert ready.status_code == 503
        assert ready.json()["status"] == "degraded"


@pytest.mark.api
async def test_rate_limit_exceeded_returns_429() -> None:
    app = FastAPI()
    app.state.redis = None
    app.add_middleware(
        RateLimitMiddleware,
        enabled=True,
        default_rule=RateLimitRule(limit=2, window_seconds=60),
    )

    @app.get("/limited")
    async def _limited() -> dict[str, bool]:
        return {"ok": True}

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        assert (await client.get("/limited")).status_code == 200
        assert (await client.get("/limited")).status_code == 200
        r3 = await client.get("/limited")
        assert r3.status_code == 429
        assert r3.json()["error"]["code"] == "RATE_LIMITED"
        assert "Retry-After" in r3.headers
