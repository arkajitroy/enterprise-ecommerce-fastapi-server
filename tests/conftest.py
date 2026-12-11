"""Shared pytest fixtures for unit, integration, and API tests."""

from __future__ import annotations

import os
from collections.abc import AsyncGenerator, Iterator
from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from testcontainers.community.postgres import PostgresContainer  # type: ignore[import-untyped]

from ecommerce.application import create_app
from ecommerce.core.config import AppEnv, Settings
from ecommerce.shared.application.actor import Actor
from ecommerce.shared.application.clock import FakeClock


def _empty_sent_emails() -> list[dict[str, Any]]:
    return []


@dataclass
class InMemoryEmailCollector:
    """Placeholder in-memory email sink for tests."""

    sent: list[dict[str, Any]] = field(default_factory=_empty_sent_emails)


@dataclass
class FakePaymentGateway:
    """Placeholder payment gateway stub for tests."""

    provider: str = "fake"


@pytest.fixture
def settings() -> Settings:
    """Test settings instance."""
    return Settings(
        _env_file=None,  # type: ignore[call-arg]
        app_env=AppEnv.TEST,
        debug=False,
        docs_enabled=True,
        rate_limit_enabled=True,
    )


@pytest.fixture
def fake_clock() -> FakeClock:
    """Deterministic clock fixture."""
    return FakeClock()


@pytest.fixture
def in_memory_email() -> InMemoryEmailCollector:
    """In-memory email collector fixture."""
    return InMemoryEmailCollector()


@pytest.fixture
def fake_gateway() -> FakePaymentGateway:
    """Fake payment gateway placeholder fixture."""
    return FakePaymentGateway()


@pytest.fixture
def anonymous_actor() -> Actor:
    """Anonymous actor."""
    return Actor.anonymous()


@pytest.fixture
def customer_actor() -> Actor:
    """Authenticated customer actor."""
    return Actor(
        user_id=uuid4(),
        roles=frozenset({"customer"}),
        permissions=frozenset(),
    )


@pytest.fixture
def admin_actor() -> Actor:
    """Authenticated admin actor."""
    return Actor(
        user_id=uuid4(),
        roles=frozenset({"admin"}),
        permissions=frozenset({"*"}),
    )


@pytest.fixture(scope="session")
def db_url() -> Iterator[str]:
    """Provide PostgreSQL asyncpg URL via TEST_DATABASE_URL or testcontainers."""
    env_url = os.environ.get("TEST_DATABASE_URL")
    if env_url:
        yield env_url
        return

    with PostgresContainer("postgres:16-alpine") as pg:  # type: ignore[misc]
        sync_url = str(pg.get_connection_url())
        async_url = sync_url.replace("postgresql+psycopg2://", "postgresql+asyncpg://").replace(
            "postgresql://", "postgresql+asyncpg://"
        )
        yield async_url


@pytest.fixture(scope="session")
def migrated_db_url(db_url: str) -> str:
    """Run Alembic migrations once per test session."""
    os.environ["DATABASE_URL"] = db_url
    alembic_cfg = Config("alembic.ini")
    command.upgrade(alembic_cfg, "head")
    return db_url


@pytest.fixture
async def db_engine(migrated_db_url: str) -> AsyncGenerator[AsyncEngine]:
    """Function-scoped async engine bound to the current event loop."""
    engine = create_async_engine(migrated_db_url, pool_pre_ping=True)
    try:
        yield engine
    finally:
        await engine.dispose()


@pytest.fixture
async def db_session(db_engine: AsyncEngine) -> AsyncGenerator[AsyncSession]:
    """Transactional database session rolled back after each test."""
    async with db_engine.connect() as conn:
        tx = await conn.begin()
        session_factory = async_sessionmaker(
            bind=conn,
            class_=AsyncSession,
            expire_on_commit=False,
        )
        async with session_factory() as session:
            yield session
        await tx.rollback()


@pytest.fixture
def app(settings: Settings) -> FastAPI:
    """Configured FastAPI app for API tests."""
    application = create_app(settings)
    application.state.session_factory = None
    application.state.redis = None
    return application


@pytest.fixture
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient]:
    """Async HTTP test client."""
    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
