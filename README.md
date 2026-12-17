# Quantitative Backtesting & Statistical Validation Engine

**XAUUSD research · Event-driven simulation design · Reproducible quantitative experiments**

[Start here](docs/index.md) · [Architecture](docs/architecture.md) · [Runtime walkthrough](docs/runtime-execution.md) · [Roadmap](ROADMAP.md) · [CI results](https://github.com/SatenderKumar3024/quant-backtest-engine/actions)

> [!IMPORTANT]
> Current status: **M1 accepted; M2 causal replay in development**, version `0.1.0.dev0`. The CLI and diagnostics work. Synthetic bar generation is available as a Python API in this increment. CSV ingestion is implemented; Managed Parquet persistence is accepted. A causal replay API with caller-supplied opening timestamps is submitted for verification. Cost-aware execution, portfolio accounting and statistical validation remain planned. This is not a live trading bot or a released backtesting engine.


## Visual navigation — click to explore

[Four runtime views](#how-the-proposed-engine-works) · [Mathematical models](#mathematical-models--proposed) · [Worked example](#worked-example) · [Statistical validation](#statistical-validation--proposed) · [Quickstart](#quickstart)

[![Confirmed runtime: terminal, Typer CLI, version and doctor, terminal output](docs/assets/current-runtime.svg)](docs/runtime-execution.md#1-actual-cli-journey--confirmed)

**Implemented:** click the diagram to follow the actual command and source-file trace.

[![Proposed event-driven pipeline: data, strategy, risk, queued orders, fills, accounting and reports](docs/assets/target-event-pipeline.svg)](docs/architecture.md#3-high-level-target-architecture--proposed)

**Planned:** click the diagram to explore the full architecture specification. This is not a running financial backtest. [Documentation index](docs/index.md).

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
| M0 | CLI, packaging, diagnostics, CI | Accepted |
| M1 | Data schemas, synthetic data, ingestion | Accepted; main CI 49664783391 passed |
| M2 | Event engine and causal timing | Explicit timed replay submitted; CI pending |
| M3 | Execution, accounting and risk | Planned |
| M4 | Benchmark and trading strategies | Planned |
| M5 | Walk-forward, purging, CPCV, DSR, PBO | Planned |
| M6 | Analytics, experiments and reports | Planned |
| M7 | Benchmarks, integration and release | Planned |

The [first observed CI run](https://github.com/SatenderKumar3024/quant-backtest-engine/actions/runs/49104325628) completed successfully: Python 3.12.16, six tests passed, 92% foundation line coverage, Ruff and mypy passed. The resolver-generated lock is included in the M0 lock update; locked-only main CI passed. These results apply to the inspected baseline, not future code. See [all Actions runs](https://github.com/SatenderKumar3024/quant-backtest-engine/actions).


## How the proposed engine works

The original single sequence diagram is expanded into four focused views, from loading market observations to reproducible research evidence. **All four describe the proposed M1–M6 financial engine, not the current executable CLI.**

| View | Main question | Detailed specification |
|---|---|---|
| 01 · Data and clock | When does information become available? | [Data preparation](docs/engine-runtime-design.md#1-data-preparation-and-chronological-event-clock) |
| 02 · Decision and risk | How does a signal become a pending order? | [Signal and risk](docs/engine-runtime-design.md#2-signal-generation-and-risk-approval) |
| 03 · Execution and ledger | How do fills change equity and feed the next decision? | [Execution and accounting](docs/engine-runtime-design.md#3-delayed-execution-ledger-and-feedback) |
| 04 · Research validation | How are parameters and results evaluated without leakage? | [Validation and reporting](docs/engine-runtime-design.md#4-statistical-validation-and-reproducible-reporting) |

### 01 — Data preparation and event clock

**Input:** synthetic or permitted local data. **Output:** chronological events with explicit availability times.

~~~mermaid
sequenceDiagram
    autonumber
    participant U as Researcher
    participant D as Data loader
    participant V as Validator
    participant F as Event feed
    participant E as Event engine
    U->>D: Dataset, units, timezone and provenance
    D->>V: Normalized OHLC or quote records
    alt Invalid schema, duplicate or ambiguous time
        V-->>U: Reject dataset with reason
    else Valid records
        V->>F: Validated records and availability times
        F->>E: Initialize ordered event stream
        loop Each eligible observation
            F->>E: Open event - open price only
            Note over F,E: High, low and close remain unavailable
            F->>E: Completed-bar event - full OHLC now available
            E->>E: Advance clock and record sequence ID
        end
        F-->>E: End-of-data event
    end
~~~

The engine may internally store the full dataset, but the strategy must receive only the history available at the current decision timestamp. Equal-timestamp ordering and bar availability must be defined explicitly. [Explore data contracts and failure paths](docs/engine-runtime-design.md#1-data-preparation-and-chronological-event-clock).

### 02 — Strategy signal, sizing and risk approval

**Input:** completed observation and current portfolio snapshot. **Output:** approved pending order or a recorded no-action/rejection.

~~~mermaid
sequenceDiagram
    autonumber
    participant E as Event engine
    participant S as Strategy
    participant O as Order manager
    participant R as Risk
    participant Q as Pending queue
    E->>S: Available history and immutable portfolio state
    S->>S: Check warm-up and calculate indicator
    alt Insufficient history or no valid signal
        S-->>E: No new order
    else Valid signal
        S->>O: Desired signed target in ounces
        O->>O: Check outstanding order and target minus position
        alt Existing pending order or zero quantity
            O-->>E: Suppress duplicate or no-op
        else Nonzero candidate order
            O->>R: Candidate quantity and current state
            R->>R: Check exposure, cash and collateral policy
            alt Risk approves
                R-->>O: Approved order constraints
                O->>Q: Store order ID and future eligibility rule
                Q-->>E: Pending status - no ledger change
            else Risk rejects
                R-->>E: Audit rejection reason - no fill
            end
        end
    end
~~~

A signal is not an order, and an order is not a fill. Approval must be evaluated again against the later execution price. [Explore decision rules, quantity units and acceptance tests](docs/engine-runtime-design.md#2-signal-generation-and-risk-approval).

### 03 — Delayed execution, accounting and feedback

**Input:** previously approved order and later eligible open or quote. **Output:** fill/rejection and reconciled portfolio state.

~~~mermaid
sequenceDiagram
    autonumber
    participant F as Event feed
    participant E as Event engine
    participant Q as Pending queue
    participant X as Execution
    participant R as Risk
    participant P as Portfolio
    F->>E: Later open or quote event
    E->>Q: Retrieve eligible pending order
    opt Eligible pending order exists
        Q-->>E: Order ID, quantity and eligibility
        E->>X: Order and currently available execution price
        X->>R: Recheck risk using current price and state
        alt Ineligible or risk rejected
            R-->>X: Reject or defer under declared policy
            X-->>E: Audit status - no ledger mutation
            E->>Q: Record rejection or retain deferred order
        else Accepted
            R-->>X: Execution permitted
            X->>X: Calculate adverse fill price and commission
            X->>P: Apply unique fill ID, signed quantity, price, fee
            P->>P: Update cash and quantity once
            P-->>E: Fill receipt and ledger state
            E->>Q: Mark order filled
        end
    end
    F->>E: Completed observation and marking price
    E->>P: Mark positions at available price
    P->>P: Reconcile equity, exposure and drawdown
    alt Ledger invariant fails
        P-->>E: Stop experiment and retain diagnostics
    else Accounting reconciles
        P-->>E: Read-only snapshot for next strategy decision
    end
~~~

When data ends, unresolved orders must be recorded, not silently filled. The proposed initial policy expires pending orders and marks remaining positions. Quote-based execution embeds spread in the fill price; a bar-only spread model requires a separate declared approximation. [Explore the ledger equations, worked trace and failure recovery](docs/engine-runtime-design.md#3-delayed-execution-ledger-and-feedback).

### 04 — Statistical validation and reproducible reports

**Input:** immutable data, candidate strategies, cost policy and chronological research protocol. **Output:** traceable out-of-sample metrics and experiment artifacts.

~~~mermaid
sequenceDiagram
    autonumber
    participant U as Researcher
    participant D as Dataset and splits
    participant M as Model selection
    participant E as Offline simulator
    participant A as Analytics
    participant R as Reports
    U->>D: Define dataset, costs, seed and split protocol
    D-->>M: Training and development data only
    loop Each candidate or development fold
        M->>M: Fit using permitted training interval
        M->>E: Candidate and subsequent validation interval
        E-->>M: Cost-adjusted results or failure record
    end
    M->>M: Freeze selected policy and evaluation protocol
    M->>D: Request final holdout after freeze
    D-->>E: Untouched later holdout data
    M->>E: Frozen policy and fresh simulation state
    E->>A: Order log, fills, costs and equity history
    alt Valid and sufficient metric inputs
        A->>R: Returns, drawdown and uncertainty
    else Failed or undefined metrics
        A->>R: Explicit unavailable or failed status
    end
    R-->>U: Report, hashes, configuration and trial history
    Note over M,R: No holdout-driven parameter retuning
~~~

Walk-forward, purging/embargo, CPCV, CSCV/PBO and Deflated Sharpe Ratio are further research gates; their implementations and statistical references remain outstanding. [Explore validation safeguards and reproducibility criteria](docs/engine-runtime-design.md#4-statistical-validation-and-reproducible-reporting).

**Implementation boundary (CLI):** [Current CLI trace](docs/runtime-execution.md#1-actual-cli-journey--confirmed) describes the CLI runtime; the synthetic data API is separate. The four diagrams above are proposed architecture; their detailed contracts and acceptance criteria are in [engine-runtime-design.md](docs/engine-runtime-design.md). No real backtest results or broker execution are implied.

## Mathematical models — proposed

The following equations expand the existing [mathematical foundation](docs/mathematical_foundation.md) and roadmap. They are proposed contracts and candidate research rules, not implemented or tested financial algorithms. XAUUSD-style prices are expressed in USD per troy ounce and quantities are signed ounces, not broker lots.

### 1. Data validity and returns

For a completed OHLC bar with open $O_t$, high $H_t$, low $L_t$ and close $P_t$:

$$
0<L_t\leq\min(O_t,P_t)\leq\max(O_t,P_t)\leq H_t
$$

Reject nonfinite prices, unordered or duplicate timestamps, and quotes whose bid exceeds ask. Specify the observation's availability time before using its price in a signal.

$$
r_t=\frac{P_t}{P_{t-1}}-1,\qquad \ell_t=\ln\left(\frac{P_t}{P_{t-1}}\right)
$$

These are simple and log instrument returns, respectively. Portfolio returns additionally depend on exposure, execution and costs. [Data pipeline](docs/data-pipeline.md).

### 2. Candidate strategy formulas

| Strategy | Mechanism |
|---|---|
| Buy and hold | Fixed positive position as a reference benchmark |
| Moving-average comparison | Compare fast and slow trailing price averages |
| Donchian breakout | Compare the completed price against earlier high/low boundaries |
| Mean reversion | Standardize deviation from an earlier price window |

<details>
<summary><strong>Expand the strategy equations</strong></summary>

A trailing simple moving average:

$$
\operatorname{SMA}_w(t)=\frac{1}{w}\sum_{j=0}^{w-1}P_{t-j}
$$

For fast and slow windows with $w_f<w_s$, a candidate trend score is:

$$
a_t=\operatorname{SMA}_{w_f}(t)-\operatorname{SMA}_{w_s}(t)
$$

A prior-window Donchian comparison excludes the current bar from its reference bounds:

$$
U_t=\max_{1\leq j\leq w}H_{t-j},\qquad D_t=\min_{1\leq j\leq w}L_{t-j}
$$

A candidate mean-reversion signal compares a completed price with its earlier mean and standard deviation:

$$
z_t=\frac{P_t-\mu_{t-1,w}}{\sigma_{t-1,w}}
$$

Insufficient history or zero standard deviation makes the score unavailable. Exact windows, thresholds, sizing and entry/exit policies are open implementation decisions. No profitability is implied.

</details>

### 3. Target quantity and exposure

With no outstanding order, subtract the current signed position from the desired target:

$$
\Delta q_t=q_t^\star-q_t
$$

Moving from +2 oz to -1 oz would require -3 oz of signed change. Pending orders must also be considered to avoid duplicate exposure.

For a mark $m_t$ and positive equity $E_t$, the gross notional and a candidate exposure limit are:

$$
N_t=|q_t m_t|,\qquad N_t\leq\lambda E_t
$$

For example, an illustrative 50% limit on USD 10,000 equity at a USD 2,000/oz mark permits USD 5,000 gross notional, or 2.5 oz before rounding and other constraints. The actual limits, collateral and lot conventions remain unresolved.

~~~mermaid
flowchart LR
    A["Target position"] --> B["Compute signed change"]
    B --> C{"Risk and order checks"}
    C -->|Approved| D["Queue order"]
    C -->|Rejected| F["Audit rejection"]
    D --> E["Recheck at later eligible event"]
    classDef control fill:#fef3c7,stroke:#d97706,color:#451a03
    classDef ok fill:#ccfbf1,stroke:#0d9488,color:#134e4a
    classDef err fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    class C control
    class D,E ok
    class F err
~~~

[Decision logic](docs/decision-logic.md).

### 4. Fill prices and transaction costs

For ask $a_t$, bid $b_t$ and nonnegative adverse slippage $s_t$ in USD/oz:

$$
p_{\mathrm{buy}}=a_t+s_t,\qquad p_{\mathrm{sell}}=b_t-s_t
$$

A signed fill changes cash by the trade notional and a separate nonnegative fee. Spread is already incorporated into the fill price; do not deduct it twice. A signal generated using a completed bar cannot execute at that bar's already-observed open.

### 5. Cash, positions and marked equity

For signed fill quantity $\Delta q$, execution price $p_f$ and fee $f$:

$$
C_{t+}=C_{t-}-\Delta q\,p_f-f
$$

$$
q_{t+}=q_{t-}+\Delta q,\qquad E_t=C_t+q_t m_t
$$

For a fully closed long position of $Q$ ounces:

$$
\operatorname{PnL}_{\mathrm{net}}=Q(p_{\mathrm{out}}-p_{\mathrm{in}})-f_{\mathrm{in}}-f_{\mathrm{out}}
$$

Partial closes, reversals, short collateral and cost-basis accounting still need implemented policies and tests.

### Worked example

**Hand-calculated illustration, not a real trade or backtest.**

Start with USD 10,000 and no position. A hypothetical approved order buys 2 oz at a later eligible event: ask USD 2,000.80 plus USD 0.20 slippage and a USD 1 commission. Mark at USD 2,000/oz. A subsequent mark is USD 2,005; the later sale fills at bid USD 2,004.20 minus USD 0.20 slippage with another USD 1 commission.

| Event | Calculation | Cash | Position | Equity |
|---|---|---:|---:|---:|
| Initial | No position | USD 10,000 | 0 oz | USD 10,000 |
| Buy and mark | 10,000 − 2 × 2,001 − 1 | USD 5,997 | +2 oz | USD 9,997 |
| Later mark | 5,997 + 2 × 2,005 | USD 5,997 | +2 oz | USD 10,007 |
| Sell and close | 5,997 + 2 × 2,004 − 1 | USD 10,004 | 0 oz | USD 10,004 |

$$
\operatorname{PnL}_{\mathrm{net}}=2(2004-2001)-1-1=4\ \mathrm{USD}
$$

$$
R_{\mathrm{total}}=\frac{10004}{10000}-1=0.04\%
$$

[![Illustrative equity: 10000, 9997, 10007 and 10004 USD; not backtested results](docs/assets/illustrative-equity.svg)](docs/mathematical_foundation.md)

Click the chart for the mathematical contract, or [open the full-size SVG](docs/assets/illustrative-equity.svg). Its vertical axis is truncated to make the small changes visible.

## Statistical validation — proposed

### Performance metrics

With no external cash flows and positive prior equity:

$$
R_t=\frac{E_t}{E_{t-1}}-1,\qquad R_{\mathrm{total}}=\frac{E_T}{E_0}-1
$$

Peak equity, signed drawdown and positive maximum drawdown magnitude:

$$
M_t=\max_{0\leq j\leq t}E_j,\qquad d_t=\frac{E_t}{M_t}-1,\qquad \operatorname{MDD}=-\min_t d_t
$$

The illustrative example has 0.03% maximum drawdown immediately after entry. For aligned excess returns $u_t=R_t-r_{f,t}$, candidate sample volatility and unannualized Sharpe ratio are:

$$
s_u=\sqrt{\frac{\sum_{t=1}^{n}(u_t-\bar{u})^2}{n-1}},\qquad \operatorname{SR}_{\mathrm{period}}=\frac{\bar{u}}{s_u}
$$

Define the observation frequency, risk-free-rate convention, sample requirements and zero-variance handling before calculating or annualizing these metrics. No empirical Sharpe ratio has been calculated by this repository.

### Out-of-sample research protocol

~~~mermaid
flowchart LR
    A["Earlier training data"] --> B["Fit candidate parameters"]
    B --> C["Later validation data"]
    C --> D["Freeze selection"]
    D --> E["Untouched final holdout"]
    E --> F["Cost-adjusted evaluation"]
    classDef train fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef control fill:#fef3c7,stroke:#d97706,color:#451a03
    classDef hold fill:#dcfce7,stroke:#16a34a,color:#14532d
    class A,B train
    class C,D control
    class E,F hold
~~~

| Planned method | Purpose |
|---|---|
| Walk-forward | Fit on earlier data and evaluate subsequent windows |
| Purging and embargo | Control overlapping information intervals and boundary leakage |
| CPCV | Evaluate multiple purged train/test combinations |
| CSCV / PBO | Assess strategy-selection overfitting using appropriate trial matrices |
| Deflated Sharpe Ratio | Account for selection effects and non-normal returns when required inputs exist |
| Dependence-aware bootstrap | Assess uncertainty while respecting temporal dependence |

Exact splits, trial definitions, reference cases and advanced statistical algorithms remain unimplemented. [Roadmap](ROADMAP.md).

## Source-code traceability

| Component | Current status | Inspect |
|---|---|---|
| CLI commands | Implemented | [cli.py](src/quant_backtest/cli.py) |
| Entry point and package metadata | Implemented | [__main__.py](src/quant_backtest/__main__.py), [__init__.py](src/quant_backtest/__init__.py), [pyproject.toml](pyproject.toml) |
| Foundation tests | Implemented | [test_cli.py](tests/unit/test_cli.py) |
| CI and resolver | Implemented, locked-only | [CI configuration](.github/workflows/ci.yml), [operations](docs/operations.md) |
| Data, strategies, execution and accounting | Proposed | [Architecture](docs/architecture.md) |
| Financial and statistical models | Proposed | [Mathematical foundation](docs/mathematical_foundation.md), [roadmap](ROADMAP.md) |

Inspected baseline: [4034ae4](https://github.com/SatenderKumar3024/quant-backtest-engine/commit/4034ae4e9809d75c34371dd2ae59a842c62b690e). Its [CI run](https://github.com/SatenderKumar3024/quant-backtest-engine/actions/runs/49104817223) succeeded. The CLI still reports simulation_available=false and live_trading=false; the dependency lock is now tracked and no financial research release exists.

## Quickstart

Requires uv and Python 3.12; dependency installation may need package-index access. Use locked synchronization without regenerating the lock.

```sh
uv python install 3.12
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

## M1 synthetic data API

[Main CI 49122500130](https://github.com/SatenderKumar3024/quant-backtest-engine/actions/runs/49122500130) passed all locked-environment, lint, format, type, test and doctor steps on b8be1bd. M0 accepted.

See [data pipeline](docs/data-pipeline.md) for the new immutable bar and generator API. No storage adapter or financial simulation yet.

## M1b — CSV ingestion

Main includes strict local UTF-8 CSV ingestion with SHA-256 source-byte identity and explicit caller-declared rights and synthetic status. See [data pipeline](docs/data-pipeline.md). Main CI 49154253978 passed. Parquet branch pending.

## M1c — Parquet storage (accepted)

DuckDB-backed local Parquet read/write, strict typed schema and source-byte identity. Managed Parquet embeds versioned original source, rights, synthetic flag and source SHA-256; reload returns a separate storage-byte hash. External imports require explicit declarations. Locked CI 49628768042 passed for the lineage implementation. The 85% package coverage gate passed and PR #6 merged. Main CI 49664783391 passed.

## M2 initial causal replay

See [replay contract](docs/engine-runtime-design.md#m2-initial-replay-api) for the submitted offline API. No accounting, costs or live execution. CI pending.


## Explicit-time replay (M2 increment)

`event_feed.TimedBar` requires a supplied UTC open time and a completed `Bar`. `market_events` orders opens before closes at equal timestamps; `replay_timed` fills only at a strictly later open. The original `replay` API remains a completion-time observation model. See [timed runtime](docs/engine-runtime-design.md#m2-explicit-time-feed). New CI pending.
