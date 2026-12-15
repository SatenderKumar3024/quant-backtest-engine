# Architecture & connector audit
[Home](README.md)

## Current versus target
```mermaid
flowchart LR
  subgraph CURRENT[Implemented offline browser]
    A[CSV or deterministic demo] --> V[core.js validation]
    V --> I[Indicators]
    V --> C[app.js SVG chart]
    I --> C
    P[Hypothetical risk inputs] --> R[Risk calculations]
    I --> B[Review brief]
    R --> B
    M[Manual evidence] --> B
  end
  subgraph FUTURE[Proposed adapters - not connected]
    T[TradingView quote and candles]
    N[Official sources and calendar]
    S[TradingCursor second opinion]
  end
  T -.-> V
  N -.-> M
  S -.-> B
```
The present dashboard is synchronous and runs entirely in the browser; no account connection is embedded. Dashed lines are proposed integrations. Imported files remain local. No server, database or deployment is configured.

## Proposed provider and tool roles (from supplied audit)
| Priority | Tool | Role | Status in this app |
|---|---|---|---|
| P1 | TradingView | Symbol resolution, timestamped quote, OHLC, technicals | Planned; entitlement untested |
| P1 | Web / official sources | Economic events, fundamentals | Manual verification |
| P1 | Python / Matplotlib | Reproducible research and exact plots | Separate proposed research adapter; app uses JS/SVG |
| P2 | Firecrawl, Liner | Source extraction and independent evidence | Planned |
| P2 | TradingCursor | Optional technical opinion | Planned; quota and consent |
| P3 | TinyFish, Browser Use | Complex-page retrieval | Optional; do not incur costs without authorization |
| P3 | Google Drive | Report storage | Optional |
| Optional | MotherDuck, Syntropic | Governed historical dataset infrastructure | No live feed assumed |
| Optional | Canva, Figma, tldraw | Visual design | Not required |

## Runtime journey
```mermaid
sequenceDiagram
  actor H as Researcher
  participant UI as Dashboard
  participant C as Core
  H->>UI: Select sample or local CSV
  UI->>C: Validate and calculate indicators
  alt Invalid data
    C-->>UI: Reject, keep prior dataset
  else Valid
    C-->>UI: Immutable bar objects and metrics
    UI-->>H: Chart and timestamp warning
    H->>UI: Hypothetical levels and risk inputs
    UI->>C: Calculate cost-adjusted scenario
    C-->>UI: Modeled loss, size and reward/risk or error
    H->>UI: Declare independent evidence checks
    UI-->>H: Copyable AI research brief
  end
```
## Source responsibilities
| File | Inputs | Processing | Output |
|---|---|---|---|
| index.html | User actions | Semantic dashboard structure | Accessible controls |
| style.css | Layout and viewport | Responsive visual design | Panels and chart layout |
| core.js | Bars, scenario inputs | Validation, Wilder indicators, risk arithmetic | Metrics or error |
| app.js | UI and local file | Render SVG, evidence state, build brief | Chart and prompt |
| test-core.js | Fictional fixtures | Determinism and rejection assertions | Pass/fail |

## Operational boundaries
No live trading, auto-entry or confirmed order-book data. Future integration should be a credential-free client talking to an authorized server adapter, with provider licensing, timestamps, explicit read-only permissions, secret management and request audit. No broker order endpoint is in scope. Mermaid source authored but not independently rendered.
