"""Offline causal replay of completed bars; no accounting or execution costs."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime
from math import isfinite

from quant_backtest.data import Bar


@dataclass(frozen=True, slots=True)
class Decision:
    sequence: int
    timestamp: datetime
    quantity: float


@dataclass(frozen=True, slots=True)
class Fill:
    sequence: int
    timestamp: datetime
    decision_sequence: int
    quantity: float
    price: float


@dataclass(frozen=True, slots=True)
class ReplayResult:
    events: tuple[Decision | Fill, ...]
    expired: Decision | None


def replay(
    bars: Iterable[Bar],
    strategy: Callable[[tuple[Bar, ...]], float | None],
) -> ReplayResult:
    """Decide at completion; fill at next bar open, reported at its completion.

    Input timestamps denote completion, not open time. The fill timestamp
    is therefore the observation time, not an invented execution timestamp.
    Quantities are signed hypothetical ounces, not target positions.
    """
    records = tuple(bars)
    if not records:
        raise ValueError("empty replay")
    if any(
        a.timestamp >= b.timestamp
        for a, b in zip(records, records[1:], strict=False)
    ):
        raise ValueError("timestamps must be strictly increasing")
    events: list[Decision | Fill] = []
    history: list[Bar] = []
    pending: Decision | None = None
    for bar in records:
        if pending is not None:
            events.append(
                Fill(
                    len(events),
                    bar.timestamp,
                    pending.sequence,
                    pending.quantity,
                    bar.open,
                )
            )
            pending = None
        history.append(bar)
        quantity = strategy(tuple(history))
        if quantity is None:
            continue
        if not isfinite(quantity) or quantity == 0:
            raise ValueError("quantity must be finite and nonzero")
        pending = Decision(len(events), bar.timestamp, quantity)
        events.append(pending)
    return ReplayResult(tuple(events), pending)
