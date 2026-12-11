"""ASGI entry point."""

from __future__ import annotations

from ecommerce.application import create_app

app = create_app()
