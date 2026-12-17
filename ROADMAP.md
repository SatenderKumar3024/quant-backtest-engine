# Roadmap

Release gates, not calendar promises.

| Milestone | Deliverable and gate |
|---|---|
| M0 | Charter, package, actual lock, Python 3.12 checks and remote CI (accepted: main CI 49122500130) |
| M1 | Deterministic synthetic bars, CSV/Parquet, UTC validation, provenance and storage (accepted: main CI 49664783391) |
| M2 | Initial immutable decision/fill replay submitted; explicit open-time feed and further acceptance remain open |
| M3 | Orders, spread/slippage/commission, signed accounting and collateral tests |
| M4 | Buy-and-hold, moving average, Donchian and mean reversion |
| M5 | Chronological validation, walk-forward, interval purging, CPCV, CSCV/PBO, bootstrap, DSR |
| M6 | Metrics, experiment manifests, real charts and HTML reports |
| M7 | Property/regression tests, performance profiling, license and release review |

v0.1.0: verified single-instrument simulation, benchmark and strategy, metrics, chronological validation and demo. v0.2.0: research edition with walk-forward and reports. v0.3.0: advanced validation. v0.4.0: performance and extensions. v1.0.0: stable research-grade release.

Never tag or publish a release without acceptance evidence. Private development until explicit public authorization.

M1a main CI 49140841274 passed. M1b CSV ingestion and byte provenance submitted; Parquet and storage acceptance remain open.

M1b main CI 49154253978 passed. M1c branch introduces Parquet read/write; genuine lock and prior adapter CI passed; embedded provenance and negative tests submitted for fresh CI. M2 remains gated.

2026-12-16: lineage CI 49628768042 and 49628755909 succeeded. Enforce 85% package line coverage in locked CI before M1 merge. M2 remains gated.

2026-12-16: M1 merged at 4b8e5e0; post-merge CI 49664783391 succeeded. M2 initial replay submitted; no M3 acceptance.


## M2 explicit-time increment — submitted, verification pending

M1 was merged at `4b8e5e0` and post-merge CI 49664783391 passed. M2 adds a validated single-instrument event feed, explicit UTC opening times, open-before-close ties and strictly later opening eligibility. Legacy completed-bar replay remains available. Acceptance requires exact-head locked CI, review of causal invariants and remaining shared event contracts; M3 remains gated.
