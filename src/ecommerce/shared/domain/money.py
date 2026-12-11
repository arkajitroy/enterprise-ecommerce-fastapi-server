"""Money value object (ADR-007)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Self

_TWO_PLACES = Decimal("0.01")


def _quantize(amount: Decimal) -> Decimal:
    return amount.quantize(_TWO_PLACES, rounding=ROUND_HALF_UP)


@dataclass(frozen=True, slots=True)
class Money:
    """Immutable monetary amount paired with an ISO-4217 currency code."""

    amount: Decimal
    currency: str

    def __post_init__(self) -> None:
        raw_amount: object = self.amount
        if isinstance(raw_amount, float):
            raise TypeError("Money amount must be Decimal, int, or str; float is forbidden.")
        dec = Decimal(str(raw_amount))
        if not dec.is_finite():
            raise ValueError("Money amount must be finite.")
        norm_currency = self.currency.strip().upper()
        if len(norm_currency) != 3 or not norm_currency.isalpha():
            raise ValueError(f"Invalid ISO currency code: {self.currency!r}")
        object.__setattr__(self, "amount", _quantize(dec))
        object.__setattr__(self, "currency", norm_currency)

    @classmethod
    def zero(cls, currency: str = "INR") -> Self:
        """Return a zero Money instance for the given currency."""
        return cls(Decimal("0.00"), currency)

    @classmethod
    def of(cls, amount: Decimal | int | str, currency: str = "INR") -> Self:
        """Construct Money from Decimal, int, or str."""
        dec = amount if isinstance(amount, Decimal) else Decimal(str(amount))
        return cls(dec, currency)

    def _assert_same_currency(self, other: Money) -> None:
        if self.currency != other.currency:
            raise ValueError(f"Currency mismatch: {self.currency} vs {other.currency}")

    def __add__(self, other: Money) -> Money:
        self._assert_same_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def __sub__(self, other: Money) -> Money:
        self._assert_same_currency(other)
        return Money(self.amount - other.amount, self.currency)

    def __mul__(self, factor: int | Decimal) -> Money:
        if isinstance(factor, float):  # type: ignore[unreachable]
            raise TypeError("Cannot multiply Money by float.")
        dec_factor = factor if isinstance(factor, Decimal) else Decimal(factor)
        return Money(_quantize(self.amount * dec_factor), self.currency)

    def __rmul__(self, factor: int | Decimal) -> Money:
        return self.__mul__(factor)

    def __lt__(self, other: Money) -> bool:
        self._assert_same_currency(other)
        return self.amount < other.amount

    def __le__(self, other: Money) -> bool:
        self._assert_same_currency(other)
        return self.amount <= other.amount

    def __gt__(self, other: Money) -> bool:
        self._assert_same_currency(other)
        return self.amount > other.amount

    def __ge__(self, other: Money) -> bool:
        self._assert_same_currency(other)
        return self.amount >= other.amount

    def to_str(self) -> str:
        """Serialize amount as fixed-scale decimal string for API responses."""
        return f"{self.amount:.2f}"
