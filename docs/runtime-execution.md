# Runtime execution walkthrough

[Documentation home](index.md) · [Repository README](../README.md)

Inspected baseline: [`e6069c4`](https://github.com/SatenderKumar3024/quant-backtest-engine/commit/e6069c4ac6baa780d55370315f98fbbb66be05d7). **Confirmed** = source or observed CI; **Proposed** = design, not implemented; **Unknown** = not independently verified.

## 1. Actual CLI journey — confirmed

Input: `quant-backtest doctor`. This is an offline command, not a continuous market process.

```mermaid
sequenceDiagram
  actor U as Researcher
  participant E as Console entry point
  participant C as cli.main / Typer
  participant D as doctor()
  participant S as Python runtime / package metadata
  U->>E: quant-backtest doctor
  E->>C: main()
  C->>D: Dispatch command
  D->>S: Read version and platform
  S-->>D: Runtime version and package version
  D-->>U: JSON diagnostics
  alt Supported Python 3.12 or 3.13
    D-->>U: Normal exit
  else Unsupported Python
    D-->>U: Exit code 1
  end
```

| Step | Source | Input | Processing / output | Failure |
|---|---|---|---|---|
| 1 | [pyproject.toml](../pyproject.toml) | CLI command | Entry point to main | Package not installed |
| 2 | [cli.py](../src/quant_backtest/cli.py) | Arguments | Typer dispatch | Unknown command |
| 3 | [cli.py](../src/quant_backtest/cli.py) | Runtime | Check 3.12 ≤ version < 3.14 | Unsupported runtime |
| 4 | [__init__.py](../src/quant_backtest/__init__.py) | Distribution metadata | Installed version or dev fallback | Missing distribution metadata handled |
| 5 | [cli.py](../src/quant_backtest/cli.py) | Diagnostic fields | JSON to terminal | Unsupported runtime exits 1 |

Observed CI output (first run):

```json
{"live_trading": false, "package_version": "0.1.0.dev0", "python": "3.12.16", "simulation_available": false, "supported_python": true, "target_python": "3.12"}
```

## 2. Historical market-event lifecycle — proposed

For the expanded four numbered sequence diagrams, see the [README runtime views](../README.md#how-the-proposed-engine-works) and [detailed engine runtime design](engine-runtime-design.md), which separate event timing, signal/risk approval, delayed fills/ledger and research evaluation.

```mermaid
sequenceDiagram
  participant F as Validated data feed
  participant E as Event engine
  participant X as Execution simulator
  participant P as Portfolio
  participant S as Strategy
  participant R as Risk
  loop Each chronological bar
    F->>E: Next bar
    E->>X: Previously eligible orders at open
    X->>P: Fill and fee or rejection
    E->>P: Mark at bar close
    E->>S: Completed bar and portfolio state
    S->>R: Target quantity
    alt Risk permits order
      R->>E: Queue for future eligible event
    else Risk rejects
      R->>E: Record rejection
    end
  end
  E-->>E: End of data; report pending order status
```

For a completed-bar strategy, the earliest ordinary fill is a subsequent eligible market event, never the already-observed bar's open. Recheck execution constraints when the next price arrives. The exact end-of-data and tie-breaking policies require implementation and tests.

## 3. Representative journey — synthetic, proposed

| Stage | Illustrative input | Processing / result | Planned component |
|---|---|---|---|
| Observe | Close = 2000 USD/oz at time t | Completed bar becomes available | data/ |
| Decide | Causal history, current state | Hypothetical target +2 oz | strategies/ |
| Control | Cash 10000 USD | Evaluate risk and collateral | risk/ |
| Queue | Approved +2 oz | Wait for next eligible observation | engine/, execution/ |
| Fill | Next ask 2000.80 + 0.20 slippage | Fill at 2001 USD/oz; 1 USD fee | execution/ |
| Account | 2 oz fill | Cash = 5997 USD | portfolio/ |
| Mark | 2000 USD/oz | Equity = 9997 USD | portfolio/ |
| Continue | Updated portfolio | State for next decision | engine/ |

All market values are invented for explanation; no actual trade or backtest occurred. A gap at execution could change the approval outcome. The project is offline: broker disconnection, partial broker fills, and live restart recovery are outside current scope.
