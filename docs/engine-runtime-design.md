# Detailed engine runtime design

[README diagrams](../README.md#how-the-proposed-engine-works) · [Architecture](architecture.md) · [Current CLI trace](runtime-execution.md#1-actual-cli-journey--confirmed) · [Mathematics](mathematical_foundation.md)

**Status: proposed M1–M6 design.** Reviewed main baseline d213ae8f3fb224689c887fc072bdb4ddc953812a. Only the CLI foundation is implemented. The four sequence diagrams in the README specify a candidate offline engine, not a trace of a running financial simulator. No broker connection, empirical results or actual orders exist.

## 1. Data preparation and chronological event clock

**Input:** seeded synthetic observations or authorized local OHLC/quote data and provenance. **Output:** validated immutable events with an explicit availability time.

| Component | Contract | Failure path |
|---|---|---|
| Loader | Parse data and provenance; normalize price units and timezone | Reject unlicensed or malformed input; never fetch from a broker implicitly |
| Validator | Finite positive OHLC; high/low bracket open/close; bid <= ask; unique ordered timestamps | Reject invalid or ambiguous records before replay |
| Event feed | Expose an open event before its corresponding completed-bar event | Never reveal the bar's close, high or low at its open |
| Clock | Advance monotonically; deterministic tie handling with sequence IDs | Stop on clock regression or ambiguous event ordering |

Candidate event identity: instrument, event type, availability timestamp, deterministic sequence ID, source-record ID. A bar's open can be used at its open only if the input contract supplies that price at that time. A completed-bar event contains the full bar only at completion. At a shared boundary, a new order must have a later eligible sequence as well as satisfy the declared timing policy; do not assume a same-timestamp fill is possible without establishing availability.

Acceptance: repeat a seed and configuration; compare event histories; perturb future prices and prove earlier events and decisions do not change; reject duplicates, bad OHLC, time regression and unknown units.

## 2. Signal generation and risk approval

**Input:** completed-bar history, immutable portfolio snapshot and outstanding-order status. **Output:** no order, an auditable rejection or an approved pending order.

| Step | Candidate contract |
|---|---|
| Strategy warm-up | Wait until enough valid prior observations exist; never backfill a signal |
| Signal | Compute a candidate indicator using data available at decision time |
| Target | Map a signal to a signed target quantity in troy ounces; this is not a fill |
| Order manager | With one outstanding order per instrument, suppress duplicate submission; otherwise compute target minus current position |
| Risk | Check finite quantities, projected notional, cash/collateral, quantity increments and policy constraints; reject when required inputs are missing |
| Queue | Record decision time, order ID, eligibility rule, direction, quantity and reason; no portfolio mutation |

Candidate exposure cap: absolute projected position times mark must not exceed permitted fraction of positive equity. Exact leverage, collateral, quantity increments, sizing, cancellation and tie-breaking remain open policy decisions. Do not silently treat short proceeds as unrestricted buying power.

Acceptance: no warm-up trade; no duplicate pending order; no zero-quantity submission; rejected orders cannot change cash or quantity; no future-data access; deterministic order IDs.

## 3. Delayed execution, ledger and feedback

**Input:** pending order, subsequent eligible open or quote, prior portfolio state. **Output:** fill or rejection, ledger state, marked equity and audit history.

At execution, recheck freshness, eligibility and risk using prices now available. For buys, fill price is ask plus adverse slippage; for sells, bid minus adverse slippage. A bar-only model requires a separate documented open-price spread/slippage approximation; do not fabricate bid/ask observations. Charge commission once, and do not deduct spread again when it is embedded in fill prices. An invalid or insufficiently funded order is rejected before applying a fill.

For signed quantity change dq, fill price p, fee f, previous cash C and previous position q:

- Cash after fill = C - dq*p - f.
- Quantity after fill = q + dq.
- Equity at mark m = updated cash + updated quantity*m.

Apply each fill exactly once, keyed by fill ID. On invariant failure stop the experiment and retain diagnostics; never proceed with an inconsistent ledger. Mark on subsequent completed observations, record gross exposure and drawdown, and return a read-only snapshot to the strategy. Short collateral, cost-basis rules for partial closes/reversals, partial fills, forced liquidation and stale-order timeout require separate design decisions and tests. At end-of-data, record unresolved orders; a proposed initial policy expires pending orders and marks open positions without inventing a closing fill.

### Worked trace (illustrative)

| Event | Quantity | Cash (USD) | Equity (USD) |
|---|---:|---:|---:|
| Initial | 0 | 10,000 | 10,000 |
| Buy 2 oz at 2,001; fee 1; mark 2,000 | 2 | 5,997 | 9,997 |
| Mark 2,005 | 2 | 5,997 | 10,007 |
| Sell 2 oz at 2,004; fee 1 | 0 | 10,004 | 10,004 |

Net PnL = 2*(2004-2001)-1-1 = 4 USD; total return 0.04%; maximum drawdown 0.03%. These are hand-calculated reference values, not engine output or real-market performance.

Acceptance: reconcile cash and equity; test both directions, fees, rejected orders, duplicate fill IDs, gap-induced rejection, end-of-data policy and no same-bar lookahead.

## 4. Statistical validation and reproducible reporting

**Input:** immutable dataset, candidate strategy definitions, execution policy and preregistered chronological split. **Output:** recorded experiment results or an explicit failure/unavailable status.

| Stage | Contract |
|---|---|
| Split | Separate earlier training, later validation and final holdout before parameter selection |
| Development | Fit candidates only on allowed training data; evaluate on later validation data; record every attempt |
| Freeze | Freeze chosen configuration and evaluation protocol before inspecting final holdout; any refit uses only pre-holdout data |
| Evaluate | Run final holdout using fresh simulator state and the frozen policy; no return to selection based on holdout results |
| Analyze | Reconcile cost-adjusted equity, returns, drawdown and uncertainty; report undefined metrics as unavailable |
| Publish | Link figures to experiment data, source commit, input/config hashes, seed, versions and split definitions; retain failures |

Walk-forward folds, information-interval purging/embargo, CPCV, CSCV/PBO and Deflated Sharpe Ratio remain planned; the latter require suitable trial inputs and independently checked statistical assumptions. The advanced methods are not interchangeable. No annualization without a defined return frequency and risk-free convention. No publication of restricted data or credentials.

Acceptance: perturb holdout data and verify selected settings remain identical; reproduce deterministic outputs except explicit runtime metadata; retain all candidates and failed trials; compare metrics against hand-calculated reference cases; no fabricated charts.

## Implementation gates

| Phase | Roadmap | Required evidence |
|---|---|---|
| Data and clock | M1–M2 | Schema and causal replay tests |
| Strategy and risk | M3–M4 | Decision and pending-order invariants |
| Execution and ledger | M2–M3 | Delayed-fill and accounting reference tests |
| Research evaluation | M5–M6 | Holdout isolation, statistical references and artifact traceability |

These are proposed requirements, not new Python APIs. Existing [CLI source](../src/quant_backtest/cli.py) still reports simulation unavailable. See [roadmap](../ROADMAP.md) and [quality audit](quality-audit.md) for implementation gates.

## M2 initial replay API

Submitted implementation, CI pending. Completion timestamps do not establish open timestamps; fills use the next bar open price but are reported at its completion. Strategy receives only an immutable completed-bar prefix. No portfolio state or execution costs yet.

```mermaid
flowchart TD
    A[Ordered completed bars] --> B{Valid chronology}
    B -->|No| X[Reject replay]
    B -->|Yes| C[Next bar]
    C --> D[Record prior pending fill at open price]
    D --> E[Expose completed prefix]
    E --> F[Strategy callback]
    F --> G{Finite nonzero quantity or none}
    G -->|Invalid| X
    G -->|Valid| H[Record decision if present]
    H --> I{More bars}
    I -->|Yes| C
    I -->|No| J[Return immutable events and expired decision]
```

Sequence IDs break equal reporting-time ties: fill before decision. The full open-event feed and accounting remain planned.


## M2 explicit-time feed

Submitted implementation: `TimedBar` carries caller-supplied UTC `opened_at` and completed `Bar`. Reject overlapping or out-of-order intervals before strategy calls. `OpenEvent` exposes timestamp, index and open price; `CloseEvent` exposes timestamp, index and completed bar. Sort by timestamp, open before close, then index. The iteration is the simulation clock. A single pending signed quantity fills at the first opening strictly after its decision; a shared boundary cannot prove a later execution opportunity. Strategy receives completed history only and is skipped while an intent is pending. Final pending intent expires; no closing transaction is invented.

```mermaid
sequenceDiagram
 participant Q as Ordered feed
 participant E as Replay clock
 participant S as Strategy
 Q->>E: OpenEvent (price only)
 opt Pending intent strictly earlier
 E->>E: Record fill at opening time
 end
 Q->>E: CloseEvent (completed OHLC)
 alt Pending intent exists
 E->>E: Append history, skip callback
 else No pending intent
 E->>S: Completed history tuple
 S-->>E: Signed quantity or none
 E->>E: Validate and record decision
 end
 Q-->>E: End of feed
 E->>E: Return immutable results and expiry
```

M2 increment pending CI. This is not a cost or ledger model; the legacy completed-bar API is separate.
