from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta

import pytest

from quant_backtest.data import Bar, generate_bars
from quant_backtest.event_feed import (
    CloseEvent,
    OpenEvent,
    TimedBar,
    market_events,
    replay_timed,
)
from quant_backtest.replay import Decision, Fill

MINUTE = timedelta(minutes=1)
START = datetime(2024, 1, 1, tzinfo=UTC)


def feed(seed: int = 7, count: int = 5) -> tuple[TimedBar, ...]:
    bars = generate_bars(
        seed=seed, start=START + MINUTE, count=count, interval=MINUTE
    ).bars
    return tuple(TimedBar(bar.timestamp - MINUTE, bar) for bar in bars)


def test_tie_order_and_immutability() -> None:
    records = feed()
    events = market_events(records)
    assert len(events) == 10
    assert isinstance(events[1], OpenEvent)
    assert isinstance(events[2], CloseEvent)
    assert events[1].timestamp == events[2].timestamp
    with pytest.raises(FrozenInstanceError):
        events[1].timestamp = START


def test_strictly_later_open_and_expiry() -> None:
    records = feed(count=4)
    result = replay_timed(records, lambda history: 1.0)
    assert result == replay_timed(records, lambda history: 1.0)
    assert [event.sequence for event in result.events] == list(range(5))
    first, fill, second, last_fill, expired = result.events
    assert isinstance(first, Decision)
    assert isinstance(fill, Fill)
    assert isinstance(second, Decision)
    assert isinstance(last_fill, Fill)
    assert fill.timestamp == records[2].opened_at
    assert fill.price == records[2].bar.open
    assert fill.timestamp > first.timestamp
    assert fill.decision_sequence == first.sequence
    assert last_fill.timestamp == records[3].opened_at
    assert result.expired == expired


def test_gap_and_final_expiry() -> None:
    records = feed(count=2)
    first = records[0]
    later = Bar(START + 4 * MINUTE, 2000, 2002, 1999, 2001)
    second = TimedBar(START + 3 * MINUTE, later)
    result = replay_timed((first, second), lambda history: -1.0)
    fill = result.events[1]
    assert isinstance(fill, Fill)
    assert fill.timestamp == second.opened_at
    assert fill.price == 2000
    assert fill.quantity == -1.0
    assert result.expired == result.events[-1]
    assert replay_timed((first,), lambda history: None).events == ()


def test_invalid_intervals_and_quantity() -> None:
    records = feed()
    with pytest.raises(ValueError, match="UTC"):
        TimedBar(datetime(2024, 1, 1), records[0].bar)
    with pytest.raises(ValueError, match="precede"):
        TimedBar(records[0].bar.timestamp, records[0].bar)
    with pytest.raises(ValueError, match="empty"):
        market_events(())
    with pytest.raises(ValueError, match="overlapping"):
        market_events((records[0], records[0]))
    with pytest.raises(ValueError, match="out-of-order"):
        market_events(reversed(records))
    for quantity in (0.0, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="quantity"):
            replay_timed(records, lambda history, quantity=quantity: quantity)


@pytest.mark.parametrize("seed", range(12))
def test_causal_prefix_invariants(seed: int) -> None:
    records = feed(seed=seed, count=8)

    def strategy(history: tuple[Bar, ...]) -> float:
        return history[-1].close

    baseline = replay_timed(records, strategy)
    for cutoff in range(1, len(records)):
        last = records[cutoff - 1].bar.timestamp
        prefix = replay_timed(records[:cutoff], strategy)
        assert tuple(e for e in prefix.events if e.timestamp < last) == tuple(
            e for e in baseline.events if e.timestamp < last
        )
    changed = TimedBar(
        records[-1].opened_at,
        Bar(records[-1].bar.timestamp, 3000, 3100, 2900, 3050),
    )
    modified = replay_timed((*records[:-1], changed), strategy)
    boundary = changed.opened_at
    assert tuple(e for e in baseline.events if e.timestamp < boundary) == tuple(
        e for e in modified.events if e.timestamp < boundary
    )
