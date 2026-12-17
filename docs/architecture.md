# System architecture

[Documentation home](index.md) · [Repository README](../README.md)

Inspected baseline: [`e6069c4`](https://github.com/SatenderKumar3024/quant-backtest-engine/commit/e6069c4ac6baa780d55370315f98fbbb66be05d7). **Confirmed** = source or observed CI; **Proposed** = design, not implemented; **Unknown** = not independently verified.

## 1. Context map — implemented scope

```mermaid
flowchart LR
  U["Researcher"] -->|CLI invocation| P["Local Python package"]
  P -->|Text or JSON| U
  S["GitHub source repository"] -->|Push or PR| CI["GitHub Actions"]
  CI -->|Quality results and lock artifact| U
  class U input
  class P process
  class S,CI infra
  classDef input fill:#dbeafe,stroke:#2563eb,color:#172554
  classDef ingest fill:#cffafe,stroke:#0891b2,color:#164e63
  classDef process fill:#ccfbf1,stroke:#0d9488,color:#134e4a
  classDef logic fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
  classDef control fill:#fef3c7,stroke:#d97706,color:#451a03
  classDef output fill:#dcfce7,stroke:#16a34a,color:#14532d
  classDef error fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
  classDef infra fill:#f1f5f9,stroke:#64748b,color:#1e293b
```

No database, market connection, server, web API, WebSocket or broker integration exists in the inspected source tree.

## 2. Internal component architecture — confirmed

```mermaid
flowchart TD
  A["pyproject.toml entry point"] --> C["cli.main()"]
  B["__main__.py"] --> C
  C --> T["Typer app"]
  T --> V["version()"]
  T --> D["doctor()"]
  V --> I["__init__.py version metadata"]
  D --> I
  D --> P["sys / platform / json"]
  Q["test_cli.py"] -.->|Exercises commands| T
  class A,B,I,P,Q infra
  class C,T process
  class V,D logic
  classDef input fill:#dbeafe,stroke:#2563eb,color:#172554
  classDef ingest fill:#cffafe,stroke:#0891b2,color:#164e63
  classDef process fill:#ccfbf1,stroke:#0d9488,color:#134e4a
  classDef logic fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
  classDef control fill:#fef3c7,stroke:#d97706,color:#451a03
  classDef output fill:#dcfce7,stroke:#16a34a,color:#14532d
  classDef error fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
  classDef infra fill:#f1f5f9,stroke:#64748b,color:#1e293b
```

Actual execution entry points and imports are traceable in [cli.py](../src/quant_backtest/cli.py), [__main__.py](../src/quant_backtest/__main__.py), [__init__.py](../src/quant_backtest/__init__.py) and [pyproject.toml](../pyproject.toml).

## 3. High-level target architecture — proposed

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

The simulation loop and offline research analysis are separate responsibilities. The strategy receives causal market history and state, not the ledger's mutation interface. Portfolio updates occur through fills and marks. For timing, see [runtime execution](runtime-execution.md).

| Layer | Inputs | Processing | Outputs |
|---|---|---|---|
| Data and ingestion | Synthetic seed, CSV/Parquet | Schema and UTC checks | Valid observations, provenance |
| Core engine | Observations, pending orders | Deterministic clock/order | Event history |
| Strategy | Available history, state | Causal indicators | Target position |
| Risk | Target, price, equity | Exposure and collateral checks | Approved order or rejection |
| Execution | Previously eligible order, quote | Spread, slippage, commission | Fill or rejection |
| Portfolio | Fill, fee, marking price | Cash and position reconciliation | Equity and exposure |
| Validation | Returns, sample intervals, trials | Chronological and statistical tests | OOS evidence |
| Reporting | Experiment and metrics | Traceable figures | HTML/Markdown report |

These layer names are target module responsibilities, not existing Python imports. See [component inventory](file_inventory.md) for actual source files.

## 4. Five specialist viewpoints

| Perspective (simulated, not human review) | Primary review |
|---|---|
| Systems architecture | Causal module boundaries |
| Financial data engineering | UTC, provenance and rights |
| Quantitative runtime | Signal versus fill and units |
| DevOps and reliability | Reproducibility, CI and error handling |
| Risk, quality and documentation | Leakage, accounting and evidence traceability |

The development manager gates milestones and release claims. No external specialist sign-off is implied.

## 5. M1a data component (added; CI pending)

The standalone [data API](../src/quant_backtest/data.py) generates immutable completed bars and validates chronology. It is not yet connected to the CLI or an event engine. See [data pipeline](data-pipeline.md#5-m1a-python-api-added-ci-pending).

## M1b adapter (branch, CI pending)

```mermaid
flowchart LR
 F[Local CSV] --> I[ingestion.load_csv]
 I --> B[data.Bar validation]
 B --> D[ImportedDataset]
 I --> H[SHA-256]
 H --> D
```

Offline Python API only; no provider connection or simulation.

## M1c branch increment (pending CI)

`src/quant_backtest/parquet.py` uses DuckDB for strict typed local Parquet input and non-overwriting output. `tests/unit/test_parquet.py` adds round-trip and rejection tests. CSV main CI 49154253978 passed. Parquet tests and provenance persistence remain open.

## M2 initial implementation boundary

The submitted `replay.py` API consumes validated completed bars and emits immutable hypothetical decision/fill records. See [actual submitted flow](engine-runtime-design.md#m2-initial-replay-api). Explicit open timestamps, risk, accounting and statistical validation remain planned. CI pending.


## M2 explicit-time component (submitted)

```mermaid
flowchart LR
 A[TimedBar inputs] --> V{Validate intervals}
 V -->|Invalid| X[Reject before callback]
 V -->|Valid| Q[Ordered market events]
 Q --> E[Timed replay clock]
 E -->|Completed prefix| S[Strategy]
 S --> P[Pending decision]
 P -->|Strictly later open| F[Hypothetical fill]
 E --> R[Immutable result and expiry]
```

See [timed runtime](engine-runtime-design.md#m2-explicit-time-feed). Risk, accounting, signal/target separation and portfolio events remain planned.
