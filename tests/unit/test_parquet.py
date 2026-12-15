"""Parquet round-trip and rejection tests."""

import hashlib
from datetime import UTC, datetime
from pathlib import Path

import duckdb
import pytest

from quant_backtest.data import Bar
from quant_backtest.ingestion import ImportedDataset
from quant_backtest.parquet import load_parquet, load_stored_parquet, write_parquet


def test_roundtrip(tmp_path: Path) -> None:
    bar = Bar(datetime(2026, 1, 1, tzinfo=UTC), 2000, 2002, 1999, 2001)
    dataset = ImportedDataset((bar,), "a" * 64, "fixture", "test", True)
    path = tmp_path / "bars.parquet"
    write_parquet(path, dataset)
    result = load_stored_parquet(path)
    assert result.dataset == dataset
    assert result.storage_sha256 == hashlib.sha256(path.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="managed Parquet"):
        load_parquet(path, source="other", rights="test", synthetic=False)
    with pytest.raises(FileExistsError):
        write_parquet(path, dataset)


def test_empty_write(tmp_path: Path) -> None:
    dataset = ImportedDataset((), "original", "fixture", "test", True)
    with pytest.raises(ValueError, match="empty"):
        write_parquet(tmp_path / "empty.parquet", dataset)


def test_missing_rights(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="declarations"):
        load_parquet(tmp_path / "missing", source="x", rights="", synthetic=True)


@pytest.mark.parametrize(
    ("rows", "message"),
    [
        ("(NULL, 2000, 2002, 1999, 2001)", "null"),
        (
            "('2026-01-01Z', 2000, 2002, 1999, 2001),"
            "('2026-01-01Z', 2000, 2002, 1999, 2001)",
            "strictly increasing",
        ),
        (
            "('2026-01-02Z', 2000, 2002, 1999, 2001),"
            "('2026-01-01Z', 2000, 2002, 1999, 2001)",
            "strictly increasing",
        ),
    ],
)
def test_invalid_observations(tmp_path: Path, rows: str, message: str) -> None:
    path = tmp_path / "invalid.parquet"
    with duckdb.connect(":memory:") as con:
        con.execute(
            "CREATE TABLE bars(timestamp TIMESTAMPTZ, open DOUBLE, "
            "high DOUBLE, low DOUBLE, close DOUBLE)"
        )
        con.execute("INSERT INTO bars VALUES " + rows.replace("Z'", " 00:00:00+00'"))
        con.execute("COPY bars TO ? (FORMAT PARQUET)", [str(path)])
    with pytest.raises(ValueError, match=message):
        load_parquet(path, source="fixture", rights="test", synthetic=True)


def test_external_schema_and_missing_metadata(tmp_path: Path) -> None:
    path = tmp_path / "external.parquet"
    with duckdb.connect(":memory:") as con:
        con.execute("COPY (SELECT 1 AS wrong) TO ? (FORMAT PARQUET)", [str(path)])
    with pytest.raises(ValueError, match="schema"):
        load_parquet(path, source="fixture", rights="test", synthetic=True)
    path = tmp_path / "valid.parquet"
    with duckdb.connect(":memory:") as con:
        con.execute(
            "COPY (SELECT TIMESTAMPTZ '2026-01-01 00:00:00+00' AS timestamp, "
            "2000::DOUBLE AS open, 2002::DOUBLE AS high, 1999::DOUBLE AS low, "
            "2001::DOUBLE AS close) TO ? (FORMAT PARQUET)",
            [str(path)],
        )
    result = load_parquet(path, source="fixture", rights="test", synthetic=True)
    assert result.sha256 == hashlib.sha256(path.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="missing provenance"):
        load_stored_parquet(path)
