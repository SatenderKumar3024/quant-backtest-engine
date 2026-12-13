"""CSV contract and provenance tests."""

import hashlib
from pathlib import Path

import pytest

from quant_backtest.ingestion import load_csv

HEADER = "timestamp,open,high,low,close\n"
ROW = "2026-01-01T00:00:00Z,2000,2002,1999,2001\n"


def test_load(tmp_path: Path) -> None:
    path = tmp_path / "bars.csv"
    raw = (HEADER + ROW).encode()
    path.write_bytes(raw)
    result = load_csv(path, source="fixture", rights="original", synthetic=True)
    assert result.sha256 == hashlib.sha256(raw).hexdigest()
    assert result.bars[0].close == 2001
    assert result.synthetic
    assert result.source == "fixture"
    assert result.rights == "original"


@pytest.mark.parametrize(
    "content",
    [
        "",
        HEADER,
        HEADER + ROW + ROW,
        HEADER + ROW.replace("Z", ""),
        HEADER + ROW.replace("2002", "1998"),
        HEADER + ROW.replace("2001", "nan"),
        HEADER + ROW.rstrip() + ",extra\n",
        HEADER + ROW.replace("2001", "bad"),
    ],
)
def test_invalid(tmp_path: Path, content: str) -> None:
    path = tmp_path / "bars.csv"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        load_csv(path, source="fixture", rights="original", synthetic=True)


def test_missing_rights(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="declarations"):
        load_csv(tmp_path / "absent", source="fixture", rights="", synthetic=True)
