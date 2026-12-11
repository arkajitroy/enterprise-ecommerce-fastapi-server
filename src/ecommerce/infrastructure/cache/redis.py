"""Async Redis client factory."""

from __future__ import annotations

from redis.asyncio import Redis

from ecommerce.core.config import RedisSettings


def create_redis_client(redis_settings: RedisSettings) -> Redis:
    """Create an async Redis client."""
    return Redis.from_url(  # type: ignore[no-untyped-call]
        redis_settings.url,
        encoding="utf-8",
        decode_responses=True,
    )
