"""Rate limiting middleware backed by Redis with in-memory fallback for tests."""

from __future__ import annotations

import time
from collections import defaultdict
from dataclasses import dataclass

from fastapi.responses import JSONResponse
from redis.asyncio import Redis
from redis.exceptions import RedisError
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

from ecommerce.api.errors.error_schemas import ErrorDetail, ErrorEnvelope
from ecommerce.core.responses import Meta


@dataclass(frozen=True, slots=True)
class RateLimitRule:
    """Fixed-window rate limit configuration."""

    limit: int
    window_seconds: int


class _InMemoryWindowStore:
    """Simple fixed-window counter store for test/fallback environments."""

    def __init__(self) -> None:
        self._counts: dict[str, tuple[int, float]] = defaultdict(lambda: (0, 0.0))

    def increment(self, key: str, window_seconds: int) -> tuple[int, int]:
        now = time.monotonic()
        count, reset_at = self._counts[key]
        if now >= reset_at:
            reset_at = now + window_seconds
            count = 1
        else:
            count += 1
        self._counts[key] = (count, reset_at)
        ttl = max(1, int(reset_at - now))
        return count, ttl


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Per-IP fixed-window rate limiter with per-route-prefix rules."""

    def __init__(
        self,
        app: ASGIApp,
        *,
        enabled: bool = True,
        default_rule: RateLimitRule | None = None,
        route_rules: dict[str, RateLimitRule] | None = None,
    ) -> None:
        super().__init__(app)
        self._enabled = enabled
        self._default_rule = default_rule or RateLimitRule(limit=120, window_seconds=60)
        self._route_rules = route_rules or {}
        self._memory_store = _InMemoryWindowStore()

    def _rule_for_path(self, path: str) -> RateLimitRule:
        for prefix, rule in self._route_rules.items():
            if path.startswith(prefix):
                return rule
        return self._default_rule

    async def _increment_redis(
        self, redis: Redis, key: str, window_seconds: int
    ) -> tuple[int, int] | None:
        try:
            async with redis.pipeline(transaction=True) as pipe:
                pipe.incr(key)
                pipe.ttl(key)
                results = await pipe.execute()
            count = int(results[0])
            ttl = int(results[1])
            if ttl < 0:
                await redis.expire(key, window_seconds)
                ttl = window_seconds
            return count, max(1, ttl)
        except (RedisError, AttributeError):
            return None

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        if not self._enabled or request.url.path.startswith("/health/"):
            return await call_next(request)

        rule = self._rule_for_path(request.url.path)
        client_ip = request.client.host if request.client else "unknown"
        bucket_key = f"rl:{client_ip}:{request.url.path}"

        redis_client: Redis | None = getattr(request.app.state, "redis", None)
        counted: tuple[int, int] | None = None
        if redis_client is not None:
            counted = await self._increment_redis(redis_client, bucket_key, rule.window_seconds)
        if counted is None:
            counted = self._memory_store.increment(bucket_key, rule.window_seconds)

        count, ttl = counted
        remaining = max(0, rule.limit - count)
        if count > rule.limit:
            req_id = getattr(request.state, "request_id", None)
            envelope = ErrorEnvelope(
                data=None,
                meta=Meta(request_id=str(req_id) if req_id else None),
                error=ErrorDetail(code="RATE_LIMITED", message="Too many requests."),
            )
            return JSONResponse(
                status_code=429,
                content=envelope.model_dump(mode="json"),
                headers={
                    "Retry-After": str(ttl),
                    "X-RateLimit-Limit": str(rule.limit),
                    "X-RateLimit-Remaining": "0",
                },
            )

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(rule.limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response
