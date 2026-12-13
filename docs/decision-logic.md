# Decision-making, order states and feedback

[Documentation home](index.md) · [Repository README](../README.md)

Inspected baseline: [`e6069c4`](https://github.com/SatenderKumar3024/quant-backtest-engine/commit/e6069c4ac6baa780d55370315f98fbbb66be05d7). **Confirmed** = source or observed CI; **Proposed** = design, not implemented; **Unknown** = not independently verified.

All financial workflows below are **proposed**, not runnable features.

## 1. Signal to order decision

```mermaid
flowchart TD
  A["Completed bar and state"] --> W{"Warm-up satisfied?"}
  W -->|No| N["No new order"]
  W -->|Yes| S["Calculate causal strategy signal"]
  S --> T["Target signed quantity"]
  T --> Q["Order delta = target - position"]
  Q --> Z{"Nonzero delta?"}
  Z -->|No| N
  Z -->|Yes| R{"Risk and collateral permit?"}
  R -->|No| X["Reject and audit"]
  R -->|Yes| O["Queue approved order"]
  O -->|Next eligible event| E{"Execution constraints valid?"}
  E -->|No| X
  E -->|Yes| F["Simulated fill"]
  class A input
  class W,Z,R,E control
  class S,T logic
  class Q,O process
  class N,F output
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

Target quantity is not an order, and an order is not a fill. For an MVP with one outstanding order per symbol, the order manager must prevent duplicate orders; the target-delta formula alone is insufficient when pending orders exist.

## 2. Proposed order state machine

```mermaid
stateDiagram-v2
  [*] --> Proposed
  Proposed --> Rejected: Validation or risk fails
  Proposed --> Pending: Approved and submitted
  Pending --> Pending: Not yet eligible
  Pending --> Filled: Eligible and accepted
  Pending --> Rejected: Execution check fails
  Pending --> Expired: End-of-data policy
  Filled --> [*]
  Rejected --> [*]
  Expired --> [*]
```

Partial fills, live cancellation and broker reconciliation are deferred.

## 3. Portfolio feedback (fixed rules, not adaptive learning)

```mermaid
flowchart LR
  M["Next observation"] --> S["Strategy"]
  S --> R["Risk"]
  R --> E["Simulated execution"]
  E --> P["Ledger and equity"]
  P -.->|Current state| S
  P -.->|Exposure and collateral| R
  class M input
  class S logic
  class R control
  class E,P process
  classDef input fill:#dbeafe,stroke:#2563eb,color:#172554
  classDef ingest fill:#cffafe,stroke:#0891b2,color:#164e63
  classDef process fill:#ccfbf1,stroke:#0d9488,color:#134e4a
  classDef logic fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
  classDef control fill:#fef3c7,stroke:#d97706,color:#451a03
  classDef output fill:#dcfce7,stroke:#16a34a,color:#14532d
  classDef error fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
  classDef infra fill:#f1f5f9,stroke:#64748b,color:#1e293b
```

Only information available at decision time flows back. Statistical validation uses recorded results outside the order loop; final holdout data must not tune parameters.

## 4. Research strategy and validation boundaries

Planned benchmarks: buy-and-hold, moving average, Donchian and mean reversion. Planned research tools: chronological splits, walk-forward, information-interval purging and embargo, CPCV, CSCV/PBO, DSR and dependence-aware bootstrap. CPCV and CSCV are distinct methods; insufficient trial inputs must be reported as unavailable.
