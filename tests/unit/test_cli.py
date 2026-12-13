"""Verify the public CLI and its honest capability reporting."""

import json

import pytest
from typer.testing import CliRunner

from quant_backtest import __version__
from quant_backtest.cli import app

runner = CliRunner()


def test_help() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "doctor" in result.stdout
    assert "version" in result.stdout


def test_version() -> None:
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert result.stdout.strip() == __version__


def test_doctor() -> None:
    result = runner.invoke(app, ["doctor"])
    assert result.exit_code == 0
    state = json.loads(result.stdout)
    assert state["supported_python"] is True
    assert state["target_python"] == "3.12"
    assert state["live_trading"] is False
    assert state["simulation_available"] is False


def test_unknown_command() -> None:
    assert runner.invoke(app, ["not-a-command"]).exit_code != 0


def test_unsupported_runtime(monkeypatch: pytest.MonkeyPatch) -> None:
    from types import SimpleNamespace

    from quant_backtest import cli

    monkeypatch.setattr(cli, "sys", SimpleNamespace(version_info=(3, 11, 0)))
    result = runner.invoke(app, ["doctor"])
    assert result.exit_code == 1
    assert json.loads(result.stdout)["supported_python"] is False


def test_module_entrypoint(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    import runpy
    import sys

    monkeypatch.setattr(sys, "argv", ["quant-backtest", "version"])
    with pytest.raises(SystemExit) as exc:
        runpy.run_module("quant_backtest", run_name="__main__")
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == __version__
