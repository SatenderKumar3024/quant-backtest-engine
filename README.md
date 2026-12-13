# Quantitative Backtesting & Statistical Validation Engine

**Development status:** Phase 01 foundation, version `0.1.0.dev0`. Not a released backtesting engine. Implemented CLI: version and offline diagnostics. No actual trading results, order simulation or broker integration.

## Research question

How do execution assumptions, transaction costs, risk constraints and statistical validation methods influence measured performance of systematic trading strategies?

Initial focus: XAUUSD-style research, with troy-ounce quantities and USD accounting.

## Target architecture (planned)

```mermaid
flowchart TD
  D[Historical or synthetic data] --> V[Validation and provenance]
  V --> E[Chronological market events]
  E --> S[Strategy and target position]
  S --> R{Risk controls}
  R -->|Accepted| O[Order lifecycle]
  R -->|Rejected| L[Audit log]
  O --> F[Next eligible simulated execution]
  F --> P[Portfolio accounting]
  P -->|Updated state| S
  P --> A[Metrics and statistical validation]
  A --> H[Research report]
  classDef input fill:#dbeafe,stroke:#2563eb,color:#172554
  classDef process fill:#ccfbf1,stroke:#0d9488,color:#134e4a
  classDef decision fill:#fef3c7,stroke:#d97706,color:#451a03
  classDef output fill:#dcfce7,stroke:#16a34a,color:#14532d
  class D input
  class V,E,O,F,P process
  class R decision
  class H output
```

See [architecture](docs/architecture.md) and [mathematical foundation](docs/mathematical_foundation.md).

## Installation and verification

Target Python 3.12. Until the real lockfile is committed, CI generates an actual resolver artifact as a bootstrap step; that is not a reproducibility sign-off.

```sh
uv python install 3.12
uv lock
uv sync --locked
uv run --locked quant-backtest --help
uv run --locked quant-backtest doctor
uv run --locked pytest --cov=quant_backtest
```

## Feature status

| Capability | Status |
|---|---|
| CLI diagnostics and smoke tests | Implemented |
| Locked environment and remote CI | Open gate |
| Synthetic data and schemas | Planned |
| Causal event processing and execution | Planned |
| Portfolio accounting and risk | Planned |
| Strategies and performance analytics | Planned |
| Walk-forward, purged CV, CPCV, DSR, PBO | Planned |
| Historical data and research reports | Planned |

## Repository layout

- `src/quant_backtest/`: executable package.
- `tests/unit/`: CLI tests.
- `docs/`: technical architecture and mathematical conventions.
- `.github/workflows/ci.yml`: remote quality gate.

No retrospective fills. Do not tune on the final holdout or present synthetic data as historical. No empirical results or performance benchmarks exist yet.

See [roadmap](ROADMAP.md), [development log](DEVELOPMENT_LOG.md), [file inventory](docs/file_inventory.md), [MIT license](LICENSE), [data policy](DATA_LICENSE.md), [disclaimer](DISCLAIMER.md) and [citation](CITATION.cff).

## References

- [uv locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/)
- [Typer testing](https://typer.tiangolo.com/tutorial/testing/)
