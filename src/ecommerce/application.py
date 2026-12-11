"""FastAPI application factory, lifespan resource management, middleware, and health routes."""

from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from ecommerce.api.errors.handlers import register_exception_handlers
from ecommerce.api.v1.router import api_v1_router
from ecommerce.bootstrap.container import build_container
from ecommerce.core.config import AppEnv, Settings, get_settings
from ecommerce.core.logging import configure_logging
from ecommerce.core.middleware.logging import AccessLogMiddleware
from ecommerce.core.middleware.rate_limit import RateLimitMiddleware
from ecommerce.core.middleware.request_id import RequestIDMiddleware
from ecommerce.core.middleware.security_headers import SecurityHeadersMiddleware
from ecommerce.infrastructure.cache.redis import create_redis_client
from ecommerce.infrastructure.database.session import create_engine, create_session_factory

health_router = APIRouter(prefix="/health", tags=["health"])


@health_router.get("/live")
async def health_live() -> dict[str, str]:
    """Liveness probe."""
    return {"status": "ok"}


@health_router.get("/startup")
async def health_startup(request: Request) -> JSONResponse:
    """Startup probe checking that core factories are initialized."""
    ready = bool(
        getattr(request.app.state, "session_factory", None) is not None
        and getattr(request.app.state, "redis", None) is not None
    )
    status_code = 200 if ready else 503
    return JSONResponse(status_code=status_code, content={"status": "ok" if ready else "starting"})


@health_router.get("/ready")
async def health_ready(request: Request) -> JSONResponse:
    """Readiness probe verifying PostgreSQL and Redis connectivity."""
    checks: dict[str, str] = {"database": "error", "redis": "error"}
    session_factory: async_sessionmaker[AsyncSession] | None = getattr(
        request.app.state, "session_factory", None
    )
    redis_client: Redis | None = getattr(request.app.state, "redis", None)

    if session_factory is not None:
        try:
            async with session_factory() as session:
                await session.execute(text("SELECT 1"))
            checks["database"] = "ok"
        except Exception:
            checks["database"] = "error"

    if redis_client is not None:
        try:
            await redis_client.ping()  # type: ignore[misc]
            checks["redis"] = "ok"
        except Exception:
            checks["redis"] = "error"

    all_ok = all(value == "ok" for value in checks.values())
    return JSONResponse(
        status_code=200 if all_ok else 503,
        content={"status": "ok" if all_ok else "degraded", "checks": checks},
    )


def create_app(settings: Settings | None = None) -> FastAPI:
    """Construct and configure the FastAPI application."""
    cfg = settings or get_settings()
    configure_logging(
        log_level=cfg.observability.log_level,
        log_format=cfg.observability.log_format,
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        engine = create_engine(cfg.database)
        session_factory = create_session_factory(engine)
        redis_client = create_redis_client(cfg.redis)

        app.state.settings = cfg
        app.state.engine = engine
        app.state.session_factory = session_factory
        app.state.redis = redis_client
        app.state.container = build_container(
            settings=cfg,
            session_factory=session_factory,
        )
        try:
            yield
        finally:
            await redis_client.aclose()
            await engine.dispose()

    docs_enabled = cfg.api.docs_enabled and cfg.app.env != AppEnv.PRODUCTION
    app = FastAPI(
        title=cfg.app.name,
        version="0.1.0",
        docs_url="/docs" if docs_enabled else None,
        redoc_url="/redoc" if docs_enabled else None,
        openapi_url="/openapi.json" if docs_enabled else None,
        lifespan=lifespan,
    )
    app.state.settings = cfg

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.api.cors_allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(
        SecurityHeadersMiddleware,
        is_production=cfg.app.env == AppEnv.PRODUCTION,
    )
    app.add_middleware(
        RateLimitMiddleware,
        enabled=cfg.redis.rate_limit_enabled,
    )
    app.add_middleware(AccessLogMiddleware)
    app.add_middleware(RequestIDMiddleware)

    register_exception_handlers(app)

    app.include_router(health_router)
    app.include_router(api_v1_router, prefix=cfg.api.v1_prefix)
    return app
