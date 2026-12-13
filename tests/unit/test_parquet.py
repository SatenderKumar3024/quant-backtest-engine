"""Parquet round-trip and rejection tests."""

import hashlib
from datetime import UTC, datetime
from pathlib import Path

import pytest

from quant_backtest.data import Bar
from quant_backtest.ingestion import ImportedDataset
from quant_backtest.parquet import load_parquet, write_parquet


def test_roundtrip(tmp_path: Path) -> None:
    bar = Bar(datetime(2026, 1, 1, tzinfo=UTC), 2000, 2002, 1999, 2001)
    dataset = ImportedDataset((bar,), "original", "fixture", "test", True)
    path = tmp_path / "bars.parquet"
    write_parquet(path, dataset)
    result = load_parquet(path, source="fixture", rights="test", synthetic=True)
    assert result.bars == dataset.bars
    assert result.sha256 == hashlib.sha256(path.read_bytes()).hexdigest()
    assert result.synthetic
    with pytest.raises(FileExistsError):
        write_parquet(path, dataset)


def test_empty_write(tmp_path: Path) -> None:
    dataset = ImportedDataset((), "original", "fixture", "test", True)
    with pytest.raises(ValueError, match="empty"):
        write_parquet(tmp_path / "empty.parquet", dataset)


def test_missing_rights(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="declarations"):
        load_parquet(tmp_path / "missing", source="x", rights="", synthetic=True)
