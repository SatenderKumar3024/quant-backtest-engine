"""Explicit interval feed and causal offline simulation clock."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import isfinite

from quant_backtest.data import Bar
from quant_backtest.replay import Decision, Fill, ReplayResult


@dataclass(frozen=True, slots=True)
class TimedBar:
    """Caller-supplied opening time paired with a validated completed bar."""

    opened_at: datetime
    bar: Bar

    def __post_init__(self) -> None:
        if self.opened_at.utcoffset() != timedelta(0):
            raise ValueError("opening time must be UTC-aware")
        if self.opened_at >= self.bar.timestamp:
            raise ValueError("opening time must precede completion")


@dataclass(frozen=True, slots=True)
class OpenEvent:
    timestamp: datetime
    bar_index: int
    price: float


@dataclass(frozen=True, slots=True)
class CloseEvent:
    timestamp: datetime
    bar_index: int
    bar: Bar


def market_events(records: Iterable[TimedBar]) -> tuple[OpenEvent | CloseEvent, ...]:
    """Validate all intervals; at a shared timestamp, open precedes close."""
    bars = tuple(records)
    if not bars:
        raise ValueError("empty timed feed")
    for previous, current in zip(bars, bars[1:], strict=False):
        if current.opened_at < previous.bar.timestamp:
            raise ValueError("overlapping or out-of-order intervals")
    events: list[OpenEvent | CloseEvent] = []
    for index, record in enumerate(bars):
        events.append(OpenEvent(record.opened_at, index, record.bar.open))
        events.append(CloseEvent(record.bar.timestamp, index, record.bar))
    return tuple(
        sorted(
            events,
            key=lambda event: (
                event.timestamp,
                0 if isinstance(event, OpenEvent) else 1,
                event.bar_index,
            ),
        )
    )


def replay_timed(
    records: Iterable[TimedBar],
    strategy: Callable[[tuple[Bar, ...]], float | None],
) -> ReplayResult:
    """Fill one pending decision at the first strictly later opening.

    A shared close/open timestamp is not a proven later opportunity.
    While an intent is pending, the strategy is not asked for another.
    Only completed bars are exposed; no cash, risk or costs are modeled.
    """
    events: list[Decision | Fill] = []
    history: list[Bar] = []
    pending: Decision | None = None
    for event in market_events(records):
        if isinstance(event, OpenEvent):
            if pending is not None and event.timestamp > pending.timestamp:
                events.append(
                    Fill(
                        len(events),
                        event.timestamp,
                        pending.sequence,
                        pending.quantity,
                        event.price,
                    )
                )
                pending = None
            continue
        history.append(event.bar)
        if pending is not None:
            continue
        quantity = strategy(tuple(history))
        if quantity is None:
            continue
        if not isfinite(quantity) or quantity == 0:
            raise ValueError("quantity must be finite and nonzero")
        pending = Decision(len(events), event.timestamp, quantity)
        events.append(pending)
    return ReplayResult(tuple(events), pending)
