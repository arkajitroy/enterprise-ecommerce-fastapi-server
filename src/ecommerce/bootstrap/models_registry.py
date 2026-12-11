"""Imports every SQLAlchemy ORM model so Alembic metadata sees all tables."""

from __future__ import annotations

from ecommerce.infrastructure.audit.models import AuditLogModel
from ecommerce.infrastructure.database.base import Base
from ecommerce.infrastructure.database.outbox import OutboxEventModel, ProcessedEventModel
from ecommerce.infrastructure.idempotency.models import IdempotencyKeyModel

__all__ = [
    "AuditLogModel",
    "Base",
    "IdempotencyKeyModel",
    "OutboxEventModel",
    "ProcessedEventModel",
]
