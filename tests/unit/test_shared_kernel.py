"""Unit tests for shared kernel: Money, Entity, Actor, FakeClock."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

import pytest

from ecommerce.core.exceptions import ForbiddenError, UnauthenticatedError
from ecommerce.shared.application.actor import Actor
from ecommerce.shared.application.clock import FakeClock
from ecommerce.shared.domain.domain_event import DomainEvent
from ecommerce.shared.domain.entity import Entity
from ecommerce.shared.domain.money import Money


@dataclass(frozen=True, slots=True)
class _SampleEvent(DomainEvent):
    value: str


@pytest.mark.unit
def test_money_rounding_arithmetic_and_currency_guards() -> None:
    a = Money.of("10.005", "inr")
    b = Money.of("2.50", "INR")
    assert a.currency == "INR"
    assert a.amount == Decimal("10.01")
    assert (a + b).to_str() == "12.51"
    assert (a - b).to_str() == "7.51"
    assert (b * 3).to_str() == "7.50"
    assert b < a

    usd = Money.of("1.00", "USD")
    with pytest.raises(ValueError, match="Currency mismatch"):
        _ = a + usd
    with pytest.raises(ValueError, match="Currency mismatch"):
        _ = a < usd
    with pytest.raises(TypeError, match="float"):
        _ = Money(1.5, "INR")  # type: ignore[arg-type]


@pytest.mark.unit
def test_entity_events_and_identity() -> None:
    eid = uuid4()
    e1 = Entity(id=eid)
    e2 = Entity(id=eid)
    assert e1 == e2
    assert hash(e1) == hash(e2)

    ev = _SampleEvent(
        event_id=uuid4(),
        occurred_at=datetime(2026, 1, 1, tzinfo=UTC),
        aggregate_type="Order",
        aggregate_id=str(eid),
        value="created",
    )
    e1.record_event(ev)
    pulled = e1.pull_events()
    assert pulled == [ev]
    assert e1.pull_events() == []
    assert ev.event_type == "_SampleEvent"
    assert ev.to_payload()["value"] == "created"


@pytest.mark.unit
def test_actor_permissions_and_ownership() -> None:
    anon = Actor.anonymous()
    assert not anon.is_authenticated
    with pytest.raises(UnauthenticatedError):
        anon.require("orders:read")

    uid = uuid4()
    user = Actor(user_id=uid, roles=frozenset({"customer"}), permissions=frozenset({"orders:read"}))
    user.require("orders:read")
    assert user.is_owner(uid)
    assert not user.is_owner(uuid4())
    with pytest.raises(ForbiddenError):
        user.require("orders:refund")


@pytest.mark.unit
def test_fake_clock_advance() -> None:
    clock = FakeClock(datetime(2026, 1, 1, 0, 0, tzinfo=UTC))
    later = clock.advance(minutes=15)
    assert later == datetime(2026, 1, 1, 0, 15, tzinfo=UTC)
    assert clock.now() == later
