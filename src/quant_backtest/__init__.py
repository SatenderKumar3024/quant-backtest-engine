"""Quantitative research software; no live trading connectivity."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("quant-backtest-engine")
except PackageNotFoundError:
    __version__ = "0.1.0.dev0"
