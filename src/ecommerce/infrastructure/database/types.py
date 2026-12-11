"""Custom SQLAlchemy column type helpers."""

from __future__ import annotations

from decimal import Decimal

from sqlalchemy import CHAR, NUMERIC, DateTime

MONEY_PRECISION = 14
MONEY_SCALE = 2
CURRENCY_LENGTH = 3


def money_numeric() -> NUMERIC[Decimal]:
    """Return NUMERIC(14, 2) column type for monetary amounts."""
    return NUMERIC(precision=MONEY_PRECISION, scale=MONEY_SCALE)


def currency_char() -> CHAR:
    """Return CHAR(3) column type for ISO-4217 currency codes."""
    return CHAR(length=CURRENCY_LENGTH)


def utc_datetime() -> DateTime:
    """Return timezone-aware TIMESTAMP WITH TIME ZONE."""
    return DateTime(timezone=True)
