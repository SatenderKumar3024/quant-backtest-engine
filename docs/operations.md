# Operations, CI and troubleshooting

[Documentation home](index.md) · [Repository README](../README.md)

Inspected baseline: [`e6069c4`](https://github.com/SatenderKumar3024/quant-backtest-engine/commit/e6069c4ac6baa780d55370315f98fbbb66be05d7). **Confirmed** = source or observed CI; **Proposed** = design, not implemented; **Unknown** = not independently verified.

## 1. Implemented CI configuration

```mermaid
flowchart TD
  G["GitHub push or pull request"] --> C["Checkout"]
  C --> P["Setup Python 3.12 and uv"]
  P --> L["uv lock --check"]
  L --> S["uv sync --locked"]
  L -->|Failure| X
  S --> A["Upload lock artifact"]
  A --> Q["Ruff and mypy"]
  Q --> T["pytest with 85% coverage gate"]
  T -->|Success| D["CLI doctor"]
  D -->|Success| O["CI pass"]
  D -->|Failure| X
  T -->|Failure| X["CI failure"]
  Q -->|Failure| X
  S -->|Failure| X
  class G input
  class C,P,A infra
  class L control
  class S,Q,T,D process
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

[CI workflow](../.github/workflows/ci.yml) uses read-only contents permissions. The M0 update requires a committed lock and checks freshness before synchronization. M0 locked CI accepted; M1 lineage CI 49628768042 passed. Revised coverage gate awaits fresh CI. First [CI run](https://github.com/SatenderKumar3024/quant-backtest-engine/actions/runs/49104325628) confirmed resolution of 25 packages, lock artifact ID 16672336253, Ruff, mypy, six passing tests and 92% coverage. No deployment is configured.

## 2. Current command failures and recovery

```mermaid
flowchart TD
  A["CLI invocation"] --> B{"Command recognized?"}
  B -->|No| X["Typer error and nonzero exit"]
  B -->|Yes| C{"doctor command?"}
  C -->|No| V["Version or help output"]
  C -->|Yes| D{"Runtime supported?"}
  D -->|Yes| O["JSON and normal exit"]
  D -->|No| F["JSON and exit code 1"]
  X -.->|Correct command and rerun| A
  F -.->|Use supported interpreter and rerun| A
  class A input
  class B,C,D control
  class V,O output
  class X,F error
  classDef input fill:#dbeafe,stroke:#2563eb,color:#172554
  classDef ingest fill:#cffafe,stroke:#0891b2,color:#164e63
  classDef process fill:#ccfbf1,stroke:#0d9488,color:#134e4a
  classDef logic fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
  classDef control fill:#fef3c7,stroke:#d97706,color:#451a03
  classDef output fill:#dcfce7,stroke:#16a34a,color:#14532d
  classDef error fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
  classDef infra fill:#f1f5f9,stroke:#64748b,color:#1e293b
```

Correction and rerun are operator actions, not implemented automatic recovery.

| Symptom | Cause / diagnostic | Remedy |
|---|---|---|
| CLI missing | Package not installed in selected environment | Use uv sync and uv run |
| doctor exits 1 | Unsupported interpreter | Use target Python 3.12 |
| Dependency resolution fails | Index or version constraint | Inspect resolver log; never invent lock |
| CI fails | Quality/test step failure | Read actual job log; fix and retest |
| No simulated trades | Foundation stage only | Implement financial modules through milestone gates |

## 3. Proposed market simulation failures

Invalid OHLC → reject dataset; unavailable causal history → no signal; rejected risk decision → audit and no order; accounting invariant failure → stop experiment and preserve evidence. These are design requirements, not current behavior.

## 4. Security and operations boundaries

No API keys or external accounts are required for current CLI operation. The Git ignore configuration excludes environment secrets, selected key types, raw/processed data and generated experiment manifests; it is not a comprehensive secret scanner. Keep the repository private unless explicitly authorized. No live trading, deployed service, database backups or broker recovery are implemented. Before market-data adapters, verify provider rights and avoid committing credentials or restricted datasets.

## M1c acceptance gate

The temporary resolver was removed after genuine lock recovery. Locked CI now fails if package line coverage is below 85%; no dependency changes. Fresh verification required.
