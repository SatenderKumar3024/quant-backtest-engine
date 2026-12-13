# Quantitative Backtesting & Statistical Validation Engine

**XAUUSD research · Event-driven simulation design · Reproducible quantitative experiments**

[Start here](docs/index.md) · [Architecture](docs/architecture.md) · [Runtime walkthrough](docs/runtime-execution.md) · [Roadmap](ROADMAP.md) · [CI results](https://github.com/SatenderKumar3024/quant-backtest-engine/actions)

> [!IMPORTANT]
> Current status: **M0 — research foundation**, version `0.1.0.dev0`. The CLI and diagnostics work. Market data, strategy simulation, execution, portfolio accounting and statistical validation remain planned. This is not a live trading bot or a released backtesting engine.


## Visual navigation — click to explore

[Mathematical models](#mathematical-models--proposed) · [Worked example](#worked-example) · [Statistical validation](#statistical-validation--proposed) · [Quickstart](#quickstart)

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
| M0 | CLI, packaging, diagnostics, CI | Implemented; lockfile gate open |
| M1 | Data schemas, synthetic data, ingestion | Planned |
| M2 | Event engine and causal timing | Planned |
| M3 | Execution, accounting and risk | Planned |
| M4 | Benchmark and trading strategies | Planned |
| M5 | Walk-forward, purging, CPCV, DSR, PBO | Planned |
| M6 | Analytics, experiments and reports | Planned |
| M7 | Benchmarks, integration and release | Planned |

The [first observed CI run](https://github.com/SatenderKumar3024/quant-backtest-engine/actions/runs/49104325628) completed successfully: Python 3.12.16, six tests passed, 92% foundation line coverage, Ruff and mypy passed. The resolver generated a lock artifact, but it is not yet tracked on main. These results apply to the inspected baseline, not future code. See [all Actions runs](https://github.com/SatenderKumar3024/quant-backtest-engine/actions).


## How the proposed engine works

The market feed exposes observations in chronological order. At each event, previously queued eligible orders are processed, the portfolio is marked, and the strategy receives only available market history and current state. New orders are checked for risk and queued for a later eligible event.

~~~mermaid
sequenceDiagram
    participant D as Market data
    participant E as Event engine
    participant X as Execution
    participant P as Portfolio
    participant S as Strategy
    participant R as Risk
    loop Chronological observations
        D->>E: Next observation
        E->>X: Previously queued eligible orders
        X->>P: Fill and fee or rejection
        E->>P: Mark completed observation
        E->>S: Available history and state
        S->>R: Target position
        alt Approved
            R->>E: Queue future eligible order
        else Rejected
            R->>E: Record reason
        end
    end
~~~

This is the [planned runtime contract](docs/runtime-execution.md). The current executable only provides the CLI foundation; the financial modules shown above do not exist yet.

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
| Sell and close | 5,997 + 2 × 2,004 − 1 | USD 10,005 | 0 oz | USD 10,005 |

$$
\operatorname{PnL}_{\mathrm{net}}=2(2004-2001)-1-1=5\ \mathrm{USD}
$$

$$
R_{\mathrm{total}}=\frac{10005}{10000}-1=0.05\%
$$

[![Illustrative equity: 10000, 9997, 10007 and 10005 USD; not backtested results](docs/assets/illustrative-equity.svg)](docs/mathematical_foundation.md)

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
| CI and resolver | Implemented, bootstrap mode | [CI configuration](.github/workflows/ci.yml), [operations](docs/operations.md) |
| Data, strategies, execution and accounting | Proposed | [Architecture](docs/architecture.md) |
| Financial and statistical models | Proposed | [Mathematical foundation](docs/mathematical_foundation.md), [roadmap](ROADMAP.md) |

Inspected baseline: [4034ae4](https://github.com/SatenderKumar3024/quant-backtest-engine/commit/4034ae4e9809d75c34371dd2ae59a842c62b690e). Its [CI run](https://github.com/SatenderKumar3024/quant-backtest-engine/actions/runs/49104817223) succeeded. The CLI still reports simulation_available=false and live_trading=false; the dependency lock is not tracked and no financial research release exists.

## Quickstart

Requires uv and Python 3.12; initial dependency resolution needs package-index access. Once the lockfile is committed, use locked synchronization without regenerating it.

```sh
uv python install 3.12
uv lock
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
