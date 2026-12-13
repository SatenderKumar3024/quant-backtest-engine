"""Command-line entry point for the development foundation."""

import json
import platform
import sys

import typer

from quant_backtest import __version__

app = typer.Typer(no_args_is_help=True, help="Offline quantitative research engine.")


@app.command()
def version() -> None:
    """Print the installed development version."""
    typer.echo(__version__)


@app.command()
def doctor() -> None:
    """Report runtime compatibility without accessing external services."""
    supported = (3, 12) <= sys.version_info[:2] < (3, 14)
    typer.echo(
        json.dumps(
            {
                "package_version": __version__,
                "python": platform.python_version(),
                "supported_python": supported,
                "target_python": "3.12",
                "live_trading": False,
                "simulation_available": False,
            },
            sort_keys=True,
        )
    )
    if not supported:
        raise typer.Exit(code=1)


def main() -> None:
    """Run the CLI."""
    app()
