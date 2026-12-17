# Component responsibility matrix

[Documentation home](index.md) · [Repository README](../README.md)

Inspected baseline: [`e6069c4`](https://github.com/SatenderKumar3024/quant-backtest-engine/commit/e6069c4ac6baa780d55370315f98fbbb66be05d7). **Confirmed** = source or observed CI; **Proposed** = design, not implemented; **Unknown** = not independently verified.

## Confirmed implementation and configuration

| Component | Source file | Responsibility | Input | Processing | Output | Dependencies | Failure risk |
|---|---|---|---|---|---|---|---|
| Package metadata | [__init__.py](../src/quant_backtest/__init__.py) | Version discovery | Distribution metadata | Lookup with fallback | Version string | importlib.metadata | Stale fallback |
| Module entry | [__main__.py](../src/quant_backtest/__main__.py) | python -m | Arguments | Call main | CLI result | cli | Import error |
| CLI | [cli.py](../src/quant_backtest/cli.py) | Dispatch and diagnostics | Command, runtime | Typer and checks | Text/JSON, exit status | Typer, stdlib | Unsupported interpreter |
| Build | [pyproject.toml](../pyproject.toml) | Package and checks | Dependencies | setuptools, tool config | Installable package | uv, setuptools | Resolver failure |
| Target version | [.python-version](../.python-version) | Runtime target | Project config | Interpreter selection by tooling | 3.12 target | uv | Missing interpreter |
| Tests | [test_cli.py](../tests/unit/test_cli.py) | Six CLI checks | CLI invocations | Assertions | Pass/fail | pytest, Typer | Incomplete coverage |
| CI | [ci.yml](../.github/workflows/ci.yml) | Quality gate | Push / PR | Resolve, sync, test | Logs and artifact | GitHub Actions | Lock consistency failure |
| Secret/data policy | [.gitignore](../.gitignore), [.env.example](../.env.example) | Exclusions and env guidance | Local files | Ignore patterns | Clean tracked tree | Git | Patterns incomplete |

## Documentation and governance

README: visitor overview; docs/index: navigation; architecture: system boundaries; data-pipeline: proposed observation/storage contracts; runtime-execution: actual CLI and proposed simulation trace; decision-logic: proposed states and feedback; operations: CI and recovery; mathematical_foundation: proposed formulas; quality-audit: evidence and priorities; AGENTS: development rules; roadmap and development log: acceptance and history. License, data license, disclaimer and citation: research governance.

## Proposed component paths (not present at inspected baseline)

| Planned path | Purpose | Critical verification |
|---|---|---|
| Future data adapters | CSV/Parquet, provenance | UTC, OHLC and seed tests |
| src/quant_backtest/engine/ | Events and clock | Causal ordering |
| src/quant_backtest/strategies/ | Targets | Future perturbation invariance |
| src/quant_backtest/execution/ | Orders, fills and costs | Hand calculations |
| src/quant_backtest/portfolio/ | Cash and positions | Reconciliation invariants |
| src/quant_backtest/risk/ | Limits and collateral | Gap and short scenarios |
| src/quant_backtest/validation/ | OOS statistics | Reference cases and leakage |
| src/quant_backtest/analytics/, experiments/, reporting/ | Metrics and evidence | Reproducible manifests |

Do not treat planned paths as existing imports. No runtime execution is inferred for them.

## M0 lock update

`uv.lock`: resolver-generated dependency graph and distribution hashes; consumed by locked synchronization. Verify with `uv lock --check`; main CI accepted.

## M1a source additions

| File | Input | Processing | Output / failure |
|---|---|---|---|
| [data.py](../src/quant_backtest/data.py) | Seed, UTC start, count, interval | Generate and validate immutable OHLC | SyntheticDataset or ValueError |
| [test_data.py](../tests/unit/test_data.py) | Seeds and invalid cases | Invariant assertions | Test results pending CI |

## M1b additions (CI pending)

| File | Responsibility | Failure |
|---|---|---|
| [ingestion.py](../src/quant_backtest/ingestion.py) | Strict CSV parser, source-byte hash, provenance | Invalid input or file error |
| [test_ingestion.py](../tests/unit/test_ingestion.py) | Round-trip input and rejection assertions | CI failure |

## M1c branch increment (pending CI)

`src/quant_backtest/parquet.py` uses DuckDB for strict typed local Parquet input and non-overwriting output. `tests/unit/test_parquet.py` adds round-trip and rejection tests. CSV main CI 49154253978 passed. Parquet tests and provenance persistence remain open.

M1c lineage increment: `parquet.py` adds `StoredDataset`, `load_stored_parquet`, versioned embedded provenance validation and separate storage checksum. `test_parquet.py` covers managed round-trip, external import and schema/null/order rejection. Fresh CI pending.

## M1 acceptance controls

CI workflow now requires at least 85% package line coverage via pytest-cov; failure blocks acceptance. Previous lineage CI 49628768042 passed; revised gate requires fresh CI.

## M2 initial replay (CI pending)

`src/quant_backtest/replay.py`: immutable decision/fill records, validated ordered bars, prefix-only strategy callback, next-bar open price and expiry. `tests/unit/test_replay.py`: deterministic replay, future perturbation, invalid input and immutability. No ledger or cost model. M1 accepted by main CI 49664783391.


## M2 explicit-time feed (submitted)

| File | Responsibility | Failure |
|---|---|---|
| [event_feed.py](../src/quant_backtest/event_feed.py) | Validate caller-supplied opening intervals, sort immutable market events, replay causal decisions and fills | Invalid UTC, overlap, quantity |
| [test_event_feed.py](../tests/unit/test_event_feed.py) | Tie order, gap, expiry, rejection and seeded prefix invariants | CI failure |

Existing replay API retains observation timestamps. No portfolio mutation. New CI pending.
