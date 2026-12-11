"""FastAPI dependency for idempotent endpoints."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Annotated, Any

from fastapi import Depends, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession

from ecommerce.api.dependencies.database import get_db_session
from ecommerce.core.constants import IDEMPOTENCY_KEY_HEADER
from ecommerce.core.exceptions import ValidationFailedError
from ecommerce.infrastructure.idempotency.store import (
    IdempotencyReplay,
    IdempotencyStore,
    hash_request_body,
)
from ecommerce.shared.application.clock import SystemClock


@dataclass(frozen=True, slots=True)
class IdempotencyGuard:
    """Per-request idempotency state passed into route handlers."""

    scope: str
    key: str | None
    replay: IdempotencyReplay | None
    store: IdempotencyStore
    session: AsyncSession

    async def save_response(
        self,
        *,
        status_code: int,
        body: dict[str, Any] | list[Any] | None,  # JSON response payload
    ) -> None:
        """Persist response if an Idempotency-Key was supplied."""
        if self.key is not None:
            await self.store.complete(
                self.session,
                scope=self.scope,
                key=self.key,
                status_code=status_code,
                body=body,
            )


def idempotent(
    scope: str,
    *,
    required: bool = True,
) -> Callable[..., Awaitable[IdempotencyGuard]]:
    """Build a FastAPI dependency enforcing idempotency for `scope`."""

    async def _dependency(
        request: Request,
        session: Annotated[AsyncSession, Depends(get_db_session)],
        idempotency_key: Annotated[str | None, Header(alias=IDEMPOTENCY_KEY_HEADER)] = None,
    ) -> IdempotencyGuard:
        container = getattr(request.app.state, "container", None)
        store: IdempotencyStore = (
            container.idempotency_store
            if container is not None
            else IdempotencyStore(clock=SystemClock())
        )
        if not idempotency_key:
            if required:
                raise ValidationFailedError(
                    message=f"Missing required {IDEMPOTENCY_KEY_HEADER} header.",
                    code="IDEMPOTENCY_KEY_REQUIRED",
                )
            return IdempotencyGuard(
                scope=scope,
                key=None,
                replay=None,
                store=store,
                session=session,
            )

        raw_body = await request.body()
        replay = await store.begin(
            session,
            scope=scope,
            key=idempotency_key,
            request_hash=hash_request_body(raw_body),
        )
        return IdempotencyGuard(
            scope=scope,
            key=idempotency_key,
            replay=replay,
            store=store,
            session=session,
        )

    return _dependency
