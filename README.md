# Quantitative Backtesting & Statistical Validation Engine

**XAUUSD research · Event-driven simulation design · Reproducible quantitative experiments**

[Start here](docs/index.md) · [Architecture](docs/architecture.md) · [Runtime walkthrough](docs/runtime-execution.md) · [Roadmap](ROADMAP.md) · [CI results](../../actions)

> [!IMPORTANT]
> Current status: **M0 — research foundation**, version `0.1.0.dev0`. The CLI and diagnostics work. Market data, strategy simulation, execution, portfolio accounting and statistical validation remain planned. This is not a live trading bot or a released backtesting engine.

## What problem does this solve?

A strategy can look profitable in a historical test while relying on future information, unrealistic execution prices, ignored costs or selection bias. The intended engine will isolate these effects and measure their impact using reproducible research experiments.

**Research question:** How do execution assumptions, transaction costs, risk constraints and statistical validation influence measured systematic strategy performance?

| Scope | Design choice |
|---|---|
| Instrument | XAUUSD-style research initially |
| Units | USD and troy ounces; no implicit broker lots |
| Runtime | Python 3.12 target, Typer CLI |
| Execution | Offline historical or synthetic simulation only |
| Evidence | Tests, experiment manifests and genuine out-of-sample results |

## System at a glance — target architecture (proposed)

```mermaid
flowchart TD
  A["1 · Market data"] -->|Bars or quotes| B["2 · Data validation"]
  B -->|Chronological observations| C["3 · Event engine"]
  C -->|Completed bar and state| D["4 · Strategy"]
  D -->|Target ounces| E{"5 · Risk approval"}
  E -->|Approved order| F["6 · Simulated execution"]
  E -->|Rejected| X["Audit rejection"]
  F -->|Fill and commission| G["7 · Portfolio ledger"]
  G -.->|State at next decision| C
  G -->|Equity and returns| H["8 · Statistical validation"]
  H -->|Out-of-sample evidence| I["9 · Research reports"]
  class A input
  class B ingest
  class C,F,G process
  class D,H logic
  class E control
  class X error
  class I output
  classDef input fill:#dbeafe,stroke:#2563eb,color:#172554
  classDef ingest fill:#cffafe,stroke:#0891b2,color:#164e63
  classDef process fill:#ccfbf1,stroke:#0d9488,color:#134e4a
  classDef logic fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
  classDef control fill:#fef3c7,stroke:#d97706,color:#451a03
  classDef output fill:#dcfce7,stroke:#16a34a,color:#14532d
  classDef error fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
  classDef infra fill:#f1f5f9,stroke:#64748b,color:#1e293b
```

Read top to bottom. A completed market bar informs a strategy; approved orders wait for a subsequent eligible execution opportunity. The ledger feeds state into the next decision. Research validation is not a live order-control mechanism.

**Color legend:** blue inputs; cyan ingestion; teal processing; purple quantitative logic; amber controls; green outputs; red failures; gray infrastructure.

## What actually runs today (confirmed)

```mermaid
flowchart TD
  U["Researcher / terminal"] -->|quant-backtest or python -m| M["cli.main()"]
  M -->|Dispatch via Typer| C{"Command"}
  C -->|version| V["version()"]
  C -->|doctor| D["doctor()"]
  C -->|help| H["Typer help"]
  C -->|Unknown command| X["CLI error"]
  V -->|Package version| O["Terminal output"]
  D -->|JSON diagnostics| O
  H --> O
  class U input
  class M process
  class C,D control
  class V,H logic
  class O output
  class X error
  classDef input fill:#dbeafe,stroke:#2563eb,color:#172554
  classDef ingest fill:#cffafe,stroke:#0891b2,color:#164e63
  classDef process fill:#ccfbf1,stroke:#0d9488,color:#134e4a
  classDef logic fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
  classDef control fill:#fef3c7,stroke:#d97706,color:#451a03
  classDef output fill:#dcfce7,stroke:#16a34a,color:#14532d
  classDef error fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
  classDef infra fill:#f1f5f9,stroke:#64748b,color:#1e293b
```

The CLI does not read prices, generate signals or place orders. It returns package/runtime information and terminates.

## Implementation and verification dashboard

| Milestone | Capability | Status at inspected baseline |
|---|---|---|
| M0 | CLI, packaging, diagnostics, CI | Implemented; lockfile gate open |
| M1 | Data schemas, synthetic data, ingestion | Planned |
| M2 | Event engine and causal timing | Planned |
| M3 | Execution, accounting and risk | Planned |
| M4 | Benchmark and trading strategies | Planned |
| M5 | Walk-forward, purging, CPCV, DSR, PBO | Planned |
| M6 | Analytics, experiments and reports | Planned |
| M7 | Benchmarks, integration and release | Planned |

The [first observed CI run](https://github.com/SatenderKumar3024/quant-backtest-engine/actions/runs/49104325628) completed successfully: Python 3.12.16, six tests passed, 92% foundation line coverage, Ruff and mypy passed. The resolver generated a lock artifact, but it is not yet tracked on main. These results apply to the inspected baseline, not future code. See [all Actions runs](../../actions).

## Quickstart

Requires uv and Python 3.12; initial dependency resolution needs package-index access. Once the lockfile is committed, use locked synchronization without regenerating it.

```sh
uv python install 3.12
uv lock
uv sync --locked
uv run --locked quant-backtest --help
uv run --locked quant-backtest version
uv run --locked quant-backtest doctor
```

Expected development version: `0.1.0.dev0`. The doctor command emits JSON containing the installed package version, Python runtime, target version, runtime support, and false flags for simulation and live trading.

```sh
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy src
uv run --locked pytest --cov=quant_backtest --cov-report=term-missing
```

## Explore the documentation

| If you want to understand… | Read |
|---|---|
| Overall system and component connections | [Architecture](docs/architecture.md) |
| Where data comes from and how it is validated | [Data pipeline](docs/data-pipeline.md) |
| How a command or market event moves through the system | [Runtime execution](docs/runtime-execution.md) |
| Strategy, risk, orders and state changes | [Decision logic](docs/decision-logic.md) |
| Financial formulas and units | [Mathematical foundation](docs/mathematical_foundation.md) |
| Build, CI, errors and recovery | [Operations](docs/operations.md) |
| Source-file responsibilities | [Component inventory](docs/file_inventory.md) |
| Limitations and implementation gates | [Quality audit](docs/quality-audit.md) |

## Repository layout

```text
src/quant_backtest/   Python package and CLI
tests/unit/           Foundation CLI tests
docs/                Architecture, workflows, mathematics, audit
.github/workflows/   Continuous integration
pyproject.toml       Package, dependency and tool configuration
ROADMAP.md           Milestones and release gates
DEVELOPMENT_LOG.md   Actual verification and change history
AGENTS.md            Repository development/documentation rules
```

No market dataset or broker credentials are required for current commands. There are no empirical performance results or benchmarks yet.

[MIT license](LICENSE) · [Data rights](DATA_LICENSE.md) · [Financial disclaimer](DISCLAIMER.md) · [Citation](CITATION.cff)

Technical references: [uv projects and sync](https://docs.astral.sh/uv/concepts/projects/sync/), [Typer testing](https://typer.tiangolo.com/tutorial/testing/).
