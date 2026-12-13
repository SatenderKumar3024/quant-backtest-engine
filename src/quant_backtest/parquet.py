"""Offline Parquet ingestion and persistence using DuckDB."""

import hashlib
from datetime import UTC
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from quant_backtest.data import Bar
from quant_backtest.ingestion import ImportedDataset


def load_parquet(
    path: Path, *, source: str, rights: str, synthetic: bool
) -> ImportedDataset:
    """Read a snapshot of the exact bytes hashed, preserving input row order."""
    if not source.strip() or not rights.strip():
        raise ValueError("source and rights declarations are required")
    raw = path.read_bytes()
    with TemporaryDirectory() as directory:
        snapshot = Path(directory) / "input.parquet"
        snapshot.write_bytes(raw)
        with duckdb.connect(":memory:") as con:
            con.execute("SET threads = 1")
            con.execute("SET TimeZone = 'UTC'")
            con.execute("SET preserve_insertion_order = true")
            schema = con.execute(
                "DESCRIBE SELECT * FROM read_parquet(?)", [str(snapshot)]
            ).fetchall()
            expected = [
                ("timestamp", "TIMESTAMP WITH TIME ZONE"),
                ("open", "DOUBLE"),
                ("high", "DOUBLE"),
                ("low", "DOUBLE"),
                ("close", "DOUBLE"),
            ]
            if [(row[0], row[1]) for row in schema] != expected:
                raise ValueError("unexpected Parquet schema")
            rows = con.execute(
                "SELECT timestamp AT TIME ZONE 'UTC', open, high, low, close "
                "FROM read_parquet(?)",
                [str(snapshot)],
            ).fetchall()
    bars: list[Bar] = []
    for row in rows:
        if any(value is None for value in row):
            raise ValueError("null Parquet observation")
        bar = Bar(row[0].replace(tzinfo=UTC), *row[1:])
        if bars and bar.timestamp <= bars[-1].timestamp:
            raise ValueError("timestamps must be strictly increasing")
        bars.append(bar)
    if not bars:
        raise ValueError("dataset must not be empty")
    return ImportedDataset(
        tuple(bars), hashlib.sha256(raw).hexdigest(), source, rights, synthetic
    )


def write_parquet(path: Path, dataset: ImportedDataset) -> None:
    """Persist validated observations; caller retains original provenance."""
    if path.exists():
        raise FileExistsError(path)
    if not dataset.bars:
        raise ValueError("dataset must not be empty")
    if any(
        a.timestamp >= b.timestamp
        for a, b in zip(dataset.bars, dataset.bars[1:], strict=False)
    ):
        raise ValueError("timestamps must be strictly increasing")
    with TemporaryDirectory(dir=path.parent) as directory:
        output = Path(directory) / "output.parquet"
        with duckdb.connect(":memory:") as con:
            con.execute("SET threads = 1")
            con.execute("SET TimeZone = 'UTC'")
            con.execute(
                "CREATE TABLE bars(timestamp TIMESTAMPTZ, open DOUBLE, "
                "high DOUBLE, low DOUBLE, close DOUBLE)"
            )
            con.executemany(
                "INSERT INTO bars VALUES (?, ?, ?, ?, ?)",
                [(b.timestamp, b.open, b.high, b.low, b.close) for b in dataset.bars],
            )
            con.execute("COPY bars TO ? (FORMAT PARQUET)", [str(output)])
        # Atomic publication without overwriting an existing destination.
        path.hardlink_to(output)
