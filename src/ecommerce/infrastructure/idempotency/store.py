"""Idempotency store implementing DB conventions §7."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from sqlalchemy import delete, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ecommerce.core.exceptions import ConflictError
from ecommerce.infrastructure.idempotency.models import IdempotencyKeyModel
from ecommerce.shared.application.clock import Clock
from ecommerce.shared.application.ids import new_id


@dataclass(frozen=True, slots=True)
class IdempotencyReplay:
    """Stored response returned on idempotent replay."""

    status_code: int
    body: dict[str, Any] | list[Any] | None  # cached JSON response body


def hash_request_body(raw_body: bytes) -> str:
    """Compute SHA-256 hex digest of raw request bytes."""
    return hashlib.sha256(raw_body).hexdigest()


class IdempotencyStore:
    """Manages idempotency_keys rows for safe retries on money-moving endpoints."""

    def __init__(self, *, clock: Clock, default_ttl_seconds: int = 86400) -> None:
        self._clock = clock
        self._default_ttl_seconds = default_ttl_seconds

    async def begin(
        self,
        session: AsyncSession,
        *,
        scope: str,
        key: str,
        request_hash: str,
        ttl_seconds: int | None = None,
    ) -> IdempotencyReplay | None:
        """Acquire or replay an idempotency record.

        Returns IdempotencyReplay if already completed, None if caller should proceed.
        Raises ConflictError (409) on hash mismatch or in-flight request.
        """
        now = self._clock.now()
        existing = await session.scalar(
            select(IdempotencyKeyModel).where(
                IdempotencyKeyModel.scope == scope,
                IdempotencyKeyModel.key == key,
            )
        )

        if existing is not None:
            expires_at = existing.expires_at
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=now.tzinfo)
            if expires_at <= now:
                await session.execute(
                    delete(IdempotencyKeyModel).where(IdempotencyKeyModel.id == existing.id)
                )
                await session.flush()
            elif existing.request_hash != request_hash:
                raise ConflictError(
                    message="Idempotency-Key reused with a different request payload.",
                    code="IDEMPOTENCY_KEY_REUSED",
                )
            elif existing.response_status is not None:
                return IdempotencyReplay(
                    status_code=existing.response_status,
                    body=existing.response_body,
                )
            else:
                raise ConflictError(
                    message="Request with this Idempotency-Key is already in progress.",
                    code="REQUEST_IN_PROGRESS",
                )

        ttl = ttl_seconds if ttl_seconds is not None else self._default_ttl_seconds
        record = IdempotencyKeyModel(
            id=new_id(),
            scope=scope,
            key=key,
            request_hash=request_hash,
            response_status=None,
            response_body=None,
            locked_at=now,
            created_at=now,
            expires_at=now + timedelta(seconds=ttl),
        )
        session.add(record)
        try:
            await session.flush()
        except IntegrityError as exc:
            await session.rollback()
            raise ConflictError(
                message="Request with this Idempotency-Key is already in progress.",
                code="REQUEST_IN_PROGRESS",
            ) from exc
        return None

    async def complete(
        self,
        session: AsyncSession,
        *,
        scope: str,
        key: str,
        status_code: int,
        body: dict[str, Any] | list[Any] | None,  # JSON-serializable response body
    ) -> None:
        """Persist completed response for future idempotent replays."""
        await session.execute(
            update(IdempotencyKeyModel)
            .where(
                IdempotencyKeyModel.scope == scope,
                IdempotencyKeyModel.key == key,
            )
            .values(
                response_status=status_code,
                response_body=body,
                locked_at=None,
            )
        )
