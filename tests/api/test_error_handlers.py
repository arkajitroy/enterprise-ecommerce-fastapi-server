"""API tests for global exception handlers and standard error envelopes."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import BaseModel

from ecommerce.api.errors.handlers import register_exception_handlers
from ecommerce.core.exceptions import ConflictError, NotFoundError


class _Payload(BaseModel):
    qty: int


def _make_test_app() -> FastAPI:
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/not-found")
    async def _not_found() -> dict[str, str]:
        raise NotFoundError("Item not found", code="ITEM_NOT_FOUND")

    @app.get("/conflict")
    async def _conflict() -> dict[str, str]:
        raise ConflictError("Duplicate key", code="CONFLICT")

    @app.post("/validate")
    async def _validate(body: _Payload) -> dict[str, int]:
        return {"qty": body.qty}

    @app.get("/boom")
    async def _boom() -> dict[str, str]:
        raise RuntimeError("sensitive internal db password failure")

    return app


@pytest.mark.api
async def test_error_envelopes_for_404_409_422_500() -> None:
    app = _make_test_app()
    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r404 = await client.get("/not-found")
        assert r404.status_code == 404
        assert r404.json()["error"]["code"] == "ITEM_NOT_FOUND"
        assert r404.json()["data"] is None

        r409 = await client.get("/conflict")
        assert r409.status_code == 409
        assert r409.json()["error"]["code"] == "CONFLICT"

        r422 = await client.post("/validate", json={"qty": "not-an-int"})
        assert r422.status_code == 422
        assert r422.json()["error"]["code"] == "VALIDATION_ERROR"
        assert isinstance(r422.json()["error"]["details"], list)

        r500 = await client.get("/boom")
        assert r500.status_code == 500
        body = r500.json()
        assert body["error"]["code"] == "INTERNAL_ERROR"
        assert "sensitive" not in r500.text
        assert "RuntimeError" not in r500.text
