"""Offline Parquet ingestion and persistence using DuckDB."""

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import UTC
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from quant_backtest.data import Bar
from quant_backtest.ingestion import ImportedDataset


@dataclass(frozen=True, slots=True)
class StoredDataset:
    """Original declared lineage and separate storage-byte identity."""

    dataset: ImportedDataset
    storage_sha256: str


def _read(raw: bytes) -> tuple[tuple[Bar, ...], bytes | None]:
    with TemporaryDirectory() as directory:
        snapshot = Path(directory) / "input.parquet"
        snapshot.write_bytes(raw)
        with duckdb.connect(":memory:") as con:
            con.execute("SET threads = 1")
            con.execute("SET TimeZone = 'UTC'")
            con.execute("SET preserve_insertion_order = true")
            metadata = con.execute(
                "SELECT value FROM parquet_kv_metadata(?) WHERE key = ?",
                [str(snapshot), b"quant_backtest.provenance"],
            ).fetchall()
            if len(metadata) > 1:
                raise ValueError("duplicate provenance metadata")
            provenance: bytes | None = metadata[0][0] if metadata else None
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
    return tuple(bars), provenance


def load_parquet(
    path: Path, *, source: str, rights: str, synthetic: bool
) -> ImportedDataset:
    """Import external bytes; managed files must retain their original lineage."""
    if not source.strip() or not rights.strip():
        raise ValueError("source and rights declarations are required")
    raw = path.read_bytes()
    bars, provenance = _read(raw)
    if provenance is not None:
        raise ValueError("managed Parquet requires load_stored_parquet")
    return ImportedDataset(
        bars, hashlib.sha256(raw).hexdigest(), source, rights, synthetic
    )


def _metadata(dataset: ImportedDataset) -> str:
    if (
        not dataset.source.strip()
        or not dataset.rights.strip()
        or not re.fullmatch(r"[0-9a-f]{64}", dataset.sha256)
        or type(dataset.synthetic) is not bool
        or dataset.symbol != "XAUUSD"
        or dataset.units != "USD/oz"
    ):
        raise ValueError("invalid provenance declarations")
    return json.dumps(
        {
            "version": 1,
            "source": dataset.source,
            "rights": dataset.rights,
            "synthetic": dataset.synthetic,
            "sha256": dataset.sha256,
            "symbol": dataset.symbol,
            "units": dataset.units,
        },
        sort_keys=True,
        ensure_ascii=True,
    )


def load_stored_parquet(path: Path) -> StoredDataset:
    """Restore embedded lineage; metadata is a declaration, not authentication."""
    raw = path.read_bytes()
    bars, provenance = _read(raw)
    if provenance is None:
        raise ValueError("missing provenance metadata")
    try:
        meta = json.loads(provenance)
        if not isinstance(meta, dict) or type(meta.get("version")) is not int:
            raise ValueError("invalid provenance version")
        if meta["version"] != 1:
            raise ValueError("unsupported provenance version")
        if set(meta) != {
            "version",
            "source",
            "rights",
            "synthetic",
            "sha256",
            "symbol",
            "units",
        }:
            raise ValueError("invalid provenance fields")
        if not all(
            isinstance(meta[key], str)
            for key in ("source", "rights", "sha256", "symbol", "units")
        ):
            raise ValueError("invalid provenance types")
        dataset = ImportedDataset(
            bars,
            meta["sha256"],
            meta["source"],
            meta["rights"],
            meta["synthetic"],
            meta["symbol"],
            meta["units"],
        )
        _metadata(dataset)
    except (ValueError, TypeError, UnicodeError) as exc:
        raise ValueError("invalid provenance metadata") from exc
    return StoredDataset(dataset, hashlib.sha256(raw).hexdigest())


def write_parquet(path: Path, dataset: ImportedDataset) -> None:
    """Publish observations and versioned lineage in one atomic file."""
    if path.exists():
        raise FileExistsError(path)
    if not dataset.bars:
        raise ValueError("dataset must not be empty")
    if any(
        a.timestamp >= b.timestamp
        for a, b in zip(dataset.bars, dataset.bars[1:], strict=False)
    ):
        raise ValueError("timestamps must be strictly increasing")
    metadata = _metadata(dataset)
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
            # SQL string literal escaping preserves arbitrary declared source text.
            literal = metadata.replace("'", "''")
            con.execute(
                "COPY bars TO ? (FORMAT PARQUET, KV_METADATA "
                f"{{'quant_backtest.provenance': '{literal}'}})",
                [str(output)],
            )
        # Atomic publication without overwriting an existing destination.
        path.hardlink_to(output)
