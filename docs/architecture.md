# Architecture

## Implemented runtime

```mermaid
flowchart TD
  U[Researcher] -->|CLI invocation| C[cli.main / Typer]
  C --> V[version]
  C --> D[doctor]
  V --> M[Package metadata]
  D --> P[Python runtime check]
  M --> O[Terminal output]
  P --> O
```

The implemented program is offline and terminates after one CLI command. No live market connection, persistence, or trading exists.

## Proposed event lifecycle

```mermaid
sequenceDiagram
  participant Feed
  participant Engine
  participant Execution
  participant Portfolio
  participant Strategy
  participant Risk
  Feed->>Engine: Validated observation
  Engine->>Execution: Previously eligible orders
  Execution->>Portfolio: Fill and fee
  Engine->>Portfolio: Mark equity
  Engine->>Strategy: Completed bar and state
  Strategy->>Risk: Target position
  alt Approved
    Risk->>Engine: Queue for later execution
  else Rejected
    Risk->>Engine: Audit rejection
  end
```

| Proposed subsystem | Input | Output | Failure mode |
|---|---|---|---|
| Data | Bars, quotes | UTC observations | Invalid OHLC, duplicate timestamps |
| Engine | Events | Ordered history | Look-ahead |
| Strategy | Causal history | Target | Warm-up, leakage |
| Risk | Target, equity | Decision | Insufficient collateral |
| Execution | Eligible order | Fill/rejection | Double spread |
| Accounting | Fill, mark | Cash, position, equity | Reconciliation error |
| Validation | Returns, intervals | OOS diagnostics | Selection bias |
| Reports | Manifest | Metrics, figures | Untraceable claims |

Reject invalid data and orders. Stop on invariant failure; retain experiment evidence. Planned behavior, not verified runtime. No broker recovery or live order submission.
