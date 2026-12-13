"""Data contract and deterministic generation tests."""

from datetime import UTC, datetime, timedelta

import pytest

from quant_backtest.data import Bar, SyntheticDataset, generate_bars

START = datetime(2026, 1, 1, tzinfo=UTC)
STEP = timedelta(minutes=1)


def test_generation_invariants() -> None:
    for seed in range(20):
        data = generate_bars(seed=seed, start=START, count=50, interval=STEP)
        assert data == generate_bars(seed=seed, start=START, count=50, interval=STEP)
        assert data.source == "synthetic-v1"
        assert data.seed == seed
        assert len(data.bars) == 50
        for i, bar in enumerate(data.bars):
            assert bar.timestamp == START + i * STEP
            assert 0 < bar.low <= min(bar.open, bar.close)
            assert bar.high >= max(bar.open, bar.close)
            if i:
                assert bar.open == data.bars[i - 1].close


@pytest.mark.parametrize(
    "prices",
    [
        (0.0, 2.0, 1.0, 1.0),
        (1.0, float("inf"), 1.0, 1.0),
        (float("nan"), 2.0, 1.0, 1.0),
        (1.0, 2.0, 1.5, 1.0),
        (1.0, 0.5, 0.1, 1.0),
    ],
)
def test_invalid_prices(prices: tuple[float, float, float, float]) -> None:
    with pytest.raises(ValueError):
        Bar(START, *prices)


def test_invalid_time() -> None:
    with pytest.raises(ValueError, match="UTC"):
        Bar(START.replace(tzinfo=None), 1, 2, 1, 2)
    with pytest.raises(ValueError, match="UTC"):
        generate_bars(
            seed=1, start=START.replace(tzinfo=None), count=1, interval=STEP
        )


def test_invalid_generation() -> None:
    with pytest.raises(ValueError):
        generate_bars(seed=1, start=START, count=0, interval=STEP)
    with pytest.raises(ValueError):
        generate_bars(seed=1, start=START, count=1, interval=timedelta(0))


def test_dataset_order() -> None:
    bar = Bar(START, 1, 2, 1, 2)
    with pytest.raises(ValueError, match="increasing"):
        SyntheticDataset(1, (bar, bar))
    with pytest.raises(ValueError, match="empty"):
        SyntheticDataset(1, ())
