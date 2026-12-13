"""Strict offline CSV ingestion with source-byte provenance."""

import csv
import hashlib
import io
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from quant_backtest.data import Bar

FIELDS = ("timestamp", "open", "high", "low", "close")


@dataclass(frozen=True, slots=True)
class ImportedDataset:
    """Validated observations and caller-declared provenance."""

    bars: tuple[Bar, ...]
    sha256: str
    source: str
    rights: str
    synthetic: bool
    symbol: str = "XAUUSD"
    units: str = "USD/oz"


def load_csv(
    path: Path, *, source: str, rights: str, synthetic: bool
) -> ImportedDataset:
    """Read exact UTF-8 bytes; require completed UTC bars in input order."""
    if not source.strip() or not rights.strip():
        raise ValueError("source and rights declarations are required")
    raw = path.read_bytes()
    reader = csv.reader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True)
    if next(reader, None) != list(FIELDS):
        raise ValueError("unexpected CSV header")
    bars: list[Bar] = []
    for row in reader:
        if len(row) != len(FIELDS):
            raise ValueError(f"invalid column count at line {reader.line_num}")
        try:
            bar = Bar(
                datetime.fromisoformat(row[0]),
                float(row[1]),
                float(row[2]),
                float(row[3]),
                float(row[4]),
            )
        except ValueError as exc:
            raise ValueError(f"invalid bar at line {reader.line_num}") from exc
        if bars and bar.timestamp <= bars[-1].timestamp:
            raise ValueError("timestamps must be strictly increasing")
        bars.append(bar)
    if not bars:
        raise ValueError("dataset must not be empty")
    return ImportedDataset(
        tuple(bars), hashlib.sha256(raw).hexdigest(), source, rights, synthetic
    )
