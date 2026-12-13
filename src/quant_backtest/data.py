"""Immutable completed bars and deterministic synthetic research data."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from math import isfinite
from random import Random


@dataclass(frozen=True, slots=True)
class Bar:
    """Single XAUUSD-style completed bar; prices in USD per troy ounce."""

    timestamp: datetime
    open: float
    high: float
    low: float
    close: float

    def __post_init__(self) -> None:
        if self.timestamp.utcoffset() != timedelta(0):
            raise ValueError("timestamp must be UTC-aware")
        prices = (self.open, self.high, self.low, self.close)
        if not all(isfinite(p) and p > 0 for p in prices):
            raise ValueError("prices must be finite and positive")
        if self.low > min(self.open, self.close):
            raise ValueError("low exceeds open or close")
        if self.high < max(self.open, self.close):
            raise ValueError("high below open or close")


@dataclass(frozen=True, slots=True)
class SyntheticDataset:
    """Single-instrument synthetic observations and generation provenance."""

    seed: int
    bars: tuple[Bar, ...]
    source: str = "synthetic-v1"
    symbol: str = "XAUUSD"
    units: str = "USD/oz"

    def __post_init__(self) -> None:
        if not self.bars:
            raise ValueError("dataset must not be empty")
        if any(
            a.timestamp >= b.timestamp
            for a, b in zip(self.bars, self.bars[1:], strict=False)
        ):
            raise ValueError("timestamps must be strictly increasing")


def generate_bars(
    *, seed: int, start: datetime, count: int, interval: timedelta
) -> SyntheticDataset:
    """Generate fictional bars; start is the first completion timestamp."""
    if count <= 0 or interval <= timedelta(0):
        raise ValueError("count and interval must be positive")
    if start.utcoffset() != timedelta(0):
        raise ValueError("start must be UTC-aware")
    rng = Random(seed)
    price = 2000.0
    bars: list[Bar] = []
    for i in range(count):
        close = price * (0.999 + 0.002 * rng.random())
        high = max(price, close) * (1 + 0.001 * rng.random())
        low = min(price, close) * (1 - 0.001 * rng.random())
        bars.append(Bar(start + i * interval, price, high, low, close))
        price = close
    return SyntheticDataset(seed, tuple(bars))
