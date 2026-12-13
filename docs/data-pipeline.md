# Data pipeline and storage design

[Documentation home](index.md) · [Repository README](../README.md)

Inspected baseline: [`e6069c4`](https://github.com/SatenderKumar3024/quant-backtest-engine/commit/e6069c4ac6baa780d55370315f98fbbb66be05d7). **Confirmed** = source or observed CI; **Proposed** = design, not implemented; **Unknown** = not independently verified.

**Proposed, M1 onward.** No market-data loader, database, synthetic generator or persistent market store exists in the current implementation.

## 1. End-to-end pipeline

```mermaid
flowchart TD
  S["Seeded synthetic generator"] -->|Synthetic OHLC| N["Normalize schema and UTC"]
  F["User CSV or Parquet"] -->|Provider fields| N
  N --> V{"Validate observations"}
  V -->|Invalid| X["Reject with diagnostics"]
  V -->|Valid| P["Attach provenance and rights"]
  P -->|Permitted data| D["Parquet research storage"]
  D -->|Chronological query| E["Market event feed"]
  class S,F input
  class N,P ingest
  class V control
  class X error
  class D infra
  class E output
  classDef input fill:#dbeafe,stroke:#2563eb,color:#172554
  classDef ingest fill:#cffafe,stroke:#0891b2,color:#164e63
  classDef process fill:#ccfbf1,stroke:#0d9488,color:#134e4a
  classDef logic fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
  classDef control fill:#fef3c7,stroke:#d97706,color:#451a03
  classDef output fill:#dcfce7,stroke:#16a34a,color:#14532d
  classDef error fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
  classDef infra fill:#f1f5f9,stroke:#64748b,color:#1e293b
```

Reject malformed data; do not silently forward-fill across invalid gaps. Only licensed provider sources may be added.

## 2. Proposed data dictionary

| Field | Units or type | Rule |
|---|---|---|
| timestamp | UTC-aware instant | Strictly ordered per symbol for bar feed |
| symbol | Instrument ID | Explicit identity |
| open, high, low, close | USD/oz for XAUUSD style | Finite positive; high/low bracket open and close |
| bid, ask | USD/oz | Optional quote fields; bid ≤ ask |
| volume | Provider-defined | Optional; tick volume is not centralized exchange volume |
| source, seed, schema version | Metadata | Record provenance and synthetic label |

Define separate bar and quote contracts, and explicitly state whether bar timestamps refer to open or completion. Store permitted checksums and data-use restrictions.

## 3. Proposed logical storage relationships

```mermaid
erDiagram
  DATASET ||--o{ OBSERVATION : contains
  DATASET ||--o{ EXPERIMENT : supplies
  EXPERIMENT ||--o{ EQUITY_SNAPSHOT : produces
  EXPERIMENT ||--o{ ORDER_RECORD : produces
  ORDER_RECORD ||--o{ FILL_RECORD : receives
  EXPERIMENT ||--o{ REPORT_ARTIFACT : references
  DATASET {
    string dataset_id
    string source
    string schema_version
    string permitted_hash
  }
  EXPERIMENT {
    string experiment_id
    string commit_sha
    string config_hash
    int random_seed
  }
```

This is a logical model, not a deployed relational database. Planned storage: permitted Parquet files and analytical queries via DuckDB, plus JSON/JSONL experiment manifests. Raw restricted data stays out of Git. Retention and provider access policies are not yet established.

## 4. Example observation (synthetic illustration only)

A completed XAUUSD-style bar has open 2000, high 2003, low 1999, close 2002 USD/oz and a timezone-aware UTC completion timestamp. It passes the OHLC relationship check; a high of 1998 would fail. No execution or profitability claim follows from the sample.
