# Data pipeline and storage design

[Documentation home](index.md) · [Repository README](../README.md)

Inspected baseline: [`e6069c4`](https://github.com/SatenderKumar3024/quant-backtest-engine/commit/e6069c4ac6baa780d55370315f98fbbb66be05d7). **Confirmed** = source or observed CI; **Proposed** = design, not implemented; **Unknown** = not independently verified.

**M1a:** synthetic generator and immutable completed bars added in this increment. No market-data loader, database or persistent market store yet. The following end-to-end design remains proposed.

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

## 5. M1a Python API (added; CI pending)

```mermaid
flowchart LR
  A[Seed and UTC start] --> B[generate_bars]
  B --> C{Bar validation}
  C -->|Valid| D[SyntheticDataset]
  C -->|Invalid| E[ValueError]
  classDef ok fill:#ccfbf1,stroke:#0d9488,color:#134e4a
  classDef err fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
  class B,D ok
  class E err
```

`generate_bars` returns a tuple of immutable bars with completion timestamps, seed, synthetic source label, symbol and units. Prices use a fictional bounded multiplicative random walk starting at 2000; not calibrated to gold or trading sessions. Reproducibility is scoped to the same generator version and runtime. CSV/Parquet, quote schema and dataset checksums remain pending.

## 6. M1b CSV adapter — verified main

```mermaid
flowchart TD
 A[Local UTF-8 CSV bytes] --> B[Strict header and row parser]
 B --> C{UTC OHLC and chronology valid?}
 C -->|No| X[Reject input]
 C -->|Yes| D[Immutable ImportedDataset]
 A --> H[SHA-256 exact bytes]
 H --> D
 P[Caller source and rights declaration] --> D
```

Exact header: timestamp,open,high,low,close. Timestamps denote completion; UTC offset zero required. Input order is preserved, not silently sorted. Caller must explicitly declare source, rights and synthetic status; declarations are not license verification. SHA-256 identifies original bytes, not canonical observations. Parquet branch pending acceptance.

## 7. M1c Parquet adapter (branch, unverified)

```mermaid
flowchart TD
 A[Local Parquet bytes] --> B[Snapshot and SHA-256]
 B --> C{DuckDB schema and Bar validation}
 C -->|Invalid| X[Reject]
 C -->|Valid| D[ImportedDataset]
 D --> E[Temporary Parquet output]
 E --> F[Publish without overwrite]
```

Exact columns: UTC-aware timestamp and four DOUBLE prices. Source and rights are caller declarations; the new file hash is distinct from the original. Original provenance persistence is not implemented yet. Local filesystem must support hard links. No broker connection.

## 8. Managed Parquet lineage (submitted, CI pending)

```mermaid
flowchart TD
 A[ImportedDataset] --> V{Validate lineage and chronology}
 V -->|Invalid| X[Reject]
 V -->|Valid| T[Temporary Parquet with versioned metadata]
 T --> P[Atomic non-overwriting publication]
 P --> R[load_stored_parquet]
 R --> C{Schema and metadata valid?}
 C -->|No| X
 C -->|Yes| D[Original dataset and separate storage SHA-256]
```

Original source-byte identity, source, rights, synthetic flag, symbol and units are embedded in the same file. The storage hash identifies the bytes read; neither hash authenticates provider declarations. External files without managed metadata use load_parquet with explicit declarations. Managed files cannot be silently relabeled by that API.
