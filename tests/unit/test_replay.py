from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta

import pytest

from quant_backtest.data import Bar, generate_bars
from quant_backtest.replay import Decision, Fill, replay


def test_replay_order_and_expiry() -> None:
    bars = generate_bars(
        seed=7,
        start=datetime(2024, 1, 1, tzinfo=UTC),
        count=3,
        interval=timedelta(minutes=1),
    ).bars
    result = replay(bars, lambda history: 1.0)
    assert result == replay(bars, lambda history: 1.0)
    assert [event.sequence for event in result.events] == list(range(5))
    fill = result.events[1]
    assert isinstance(fill, Fill)
    assert fill.price == bars[1].open
    assert fill.timestamp == bars[1].timestamp
    assert fill.decision_sequence == 0
    assert result.expired == result.events[-1]
    with pytest.raises(FrozenInstanceError):
        fill.price = 0


def test_future_perturbation_and_no_action() -> None:
    bars = generate_bars(
        seed=8,
        start=datetime(2024, 1, 1, tzinfo=UTC),
        count=3,
        interval=timedelta(minutes=1),
    ).bars
    last = bars[-1]
    changed = (*bars[:-1], Bar(last.timestamp, 100, 110, 90, 105))

    def strategy(history: tuple[Bar, ...]) -> float | None:
        return history[-1].close if len(history) == 1 else None

    first = replay(bars, strategy)
    second = replay(changed, strategy)
    assert first == second
    assert isinstance(first.events[0], Decision)
    assert first.expired is None
    assert replay(bars, lambda history: None).events == ()


def test_reject_invalid_input() -> None:
    bars = generate_bars(
        seed=9,
        start=datetime(2024, 1, 1, tzinfo=UTC),
        count=2,
        interval=timedelta(minutes=1),
    ).bars
    with pytest.raises(ValueError, match="empty"):
        replay((), lambda history: None)
    with pytest.raises(ValueError, match="increasing"):
        replay(reversed(bars), lambda history: None)
    for quantity in (0.0, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="quantity"):
            replay(bars, lambda history, quantity=quantity: quantity)
