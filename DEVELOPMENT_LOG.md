# Development log

## Phase 01 — Foundation

2026-12-13: local foundation built and installed offline on Python 3.13.5. Six tests passed (92% foundation coverage) in the previous local verification, not a remote CI result. Local commit 916888b4c67a222407d074b0c5ff195a3d052603. Python 3.12, Ruff, mypy and actual uv lock were unavailable locally; index requests timed out. No fabricated lockfile.

2026-12-13: browser automation created private repository SatenderKumar3024/quant-backtest-engine, initialized main. Connector independently confirmed push permission. Initial remote baseline prepared from the local package; README and documentation updated for remote publication. CI now attempts real bootstrap resolution and uploads the generated lock as an artifact, then checks code and tests. This bootstrap is a deliberate deviation from the final locked CI requirement. M0 remains open until real lock committed, target runtime and quality checks verified. No release, live trading or third-party data.

Next: inspect actual CI, correct failures, commit genuine uv.lock and use locked-only CI. Continue M1 only after M0 passes.

## Visual architecture and documentation upgrade — 2026-12-13

Inspected baseline e6069c4ac6baa780d55370315f98fbbb66be05d7, its actual Python source, configuration, tests and repository tree. First remote CI run 49104325628 succeeded on Python 3.12.16; 25 packages resolved, Ruff and mypy passed, six tests passed in 0.96 s, 92% line coverage. Resolver artifact 16672336253 exists, but no tracked lockfile at baseline. M0 remains open.

Documentation-only update: reorganized README, architecture and component inventory; added documentation center, data/storage pipeline, actual CLI and proposed market runtime, decision/state/feedback, CI/troubleshooting, quality audit and persistent AGENTS.md visual standard. No financial code, dependencies or CI configuration changed. Mermaid rendering not independently verified. Current and proposed functions explicitly separated. The updated documentation's own CI status must be checked separately.

## M0 locked environment update — 2026-12-13

Recovered exact resolver output from successful branch CI run 49110343283, job 151068403932, using its base64 handoff. Decoded 60,950 bytes without regenerating dependencies. Commit uv.lock and replace bootstrap with uv lock --check and uv sync --locked. Acceptance requires new CI success and merge. No financial modules changed.

## M1a — synthetic bar contracts

[Main CI 49122500130](https://github.com/SatenderKumar3024/quant-backtest-engine/actions/runs/49122500130) passed all locked-environment, lint, format, type, test and doctor steps on b8be1bd. M0 accepted.

Added immutable completed bars, UTC and OHLC validation, deterministic seeded generation, provenance fields and invariant tests across 20 seeds. Standard library only; no dependency changes. Branch CI pending. CSV/Parquet, dataset hashes and event feed remain open. Simulated review: architecture isolates data API; data checks chronology; runtime defines completion time; DevOps preserves lock; risk review distinguishes fictional prices from actual markets. Manager gate: CI before merge, M1 remains open.

## M1a CI correction — 2026-12-13

PR #4 CI run 49128665726 failed only at the Ruff format gate in tests/unit/test_data.py; locked dependency verification and lint passed, while mypy, pytest and doctor were skipped. Applied the exact formatter diff reported by the job. No test assertions, financial logic, dependencies or CI gates changed. Replacement CI required before merge. Main b8be1bd remains green (run 49128654074).

## M1b CSV ingestion — 2026-12-14

Main cc116009 passed CI 49140841274; no open PRs at inspection. Added strict CSV adapter and tests, source-byte SHA-256 and explicit caller provenance. Architecture: separate adapter; data: reject malformed/unsorted bars; runtime: completed UTC timestamps; DevOps: no dependency changes; risk: declarations do not prove rights. Manager: CI before merge; Parquet remains open. No local execution claimed.

## M1c Parquet adapter — 2026-12-14

Main ee4a578 CI 49154253978 completed successfully; no open PRs. Added DuckDB typed Parquet read/write and round-trip tests. Architecture isolates adapter; data review checks schema and ordering; runtime review preserves UTC completion; DevOps uses temporary branch-only resolver, normal CI unchanged; risk review notes caller-managed original provenance and no external data. Manager gate: recover genuine lock, remove temporary workflow, verify locked CI, expand negative tests and persistent provenance before M1 acceptance. No tests claimed yet.

## M1c lock recovery — 2026-12-14

Main CI 49154253978 remains green. Resolver run 49160732396 job 151228755404 passed resolution, artifact upload, locked sync and lint; format failed and type/tests were skipped. Recovered 65,889 exact bytes from the contiguous base64 handoff and committed the lock (c4aa0beb). Applied reported formatter correction and removed temporary resolver. Replacement locked CI required; persistent provenance and negative tests remain open.

## M1c UTC conversion correction — 2026-12-14

PR CI 49173369063 on 2792e7c passed lock check, locked sync, Ruff lint/format and mypy (6 files). Python 3.12.16 pytest: 27 passed, 1 failed, 90% package coverage; Parquet 71%. DuckDB TIMESTAMPTZ fetch required absent pytz. Corrected SQL projection to UTC wall time and explicitly attached standard-library UTC after null checks; physical schema validation remains unchanged. No new dependency or weakened gate. Replacement CI required. Simulated review: architecture retains adapter boundary; data retains UTC schema; runtime avoids local timezone conversion; DevOps retains lock; risk retains offline-only scope. Manager: no merge until tests and provenance gates pass.

## M1c persistent lineage — 2026-12-16

Inspected main ee4a578 and draft PR #6 at 160ae78. Main CI 49543795635 and feature CI 49179486621 passed. Added versioned Parquet key-value metadata and separate original/storage hashes, managed reload, explicit external import boundary and negative schema/null/chronology tests. No dependency or lock changes. Simulated review: architect selects single-file atomic publication; data engineer preserves declarations; quant engineer retains chronological UTC bars; QA adds rejection cases; DevOps retains locked CI. Manager: fresh CI and review required before merge. Metadata is not authenticated. No new test result claimed at commit time.

## M1c acceptance gate — 2026-12-16

Observed successful CI runs 49628768042 and 49628755909 on 7e4d0a6; job 152843744706 confirms lock freshness, locked sync, lint, format, mypy, pytest and doctor passed. Add explicit pytest-cov 85% package line coverage failure threshold. No dependency, lock or financial code changes. Simulated review: architect retains storage boundary; data engineer retains provenance; quant engineer retains causal timestamps; QA enforces coverage; DevOps preserves locked checks. Manager requires fresh CI and PR merge before M2. Original uploaded specifications unavailable in conversation file search; repository contracts and explicit milestone instructions used. Mermaid rendering not independently verified.

## M2 initial replay — 2026-12-16

Main 4b8e5e0 post-merge CI 49664783391 succeeded; no open PRs at inspection. M1 accepted. Add immutable decisions and hypothetical fills, stable sequence, next-bar open price with completion-time reporting, terminal expiry and prefix-only strategy history. No dependencies changed. Architect: separate replay API; data engineer: completion timestamps only; quant engineer: future perturbation test; QA: deterministic ordering and invalid inputs; DevOps: locked CI unchanged. Manager: CI required, M2 remains open. Uploaded specifications unavailable in file search; repository design and explicit requirements used. No test execution claimed yet.

## M2 CI correction — 2026-12-16

PR #7 run 49674974409, job 153008839101: Python 3.12.16, lock freshness and locked sync passed; Ruff failed B010 and B023 in test_replay.py. Format, mypy, pytest and doctor skipped. Corrected frozen-field assignment test and bound loop quantity in callback (c4501d2). No runtime, dependency or gate changes. Architect/data/quant review: timing and replay contracts unchanged; QA retains assertions; DevOps requires replacement locked CI. Manager: no merge until verified; M2 remains open.

## M2 formatter correction — 2026-12-16

PR run 49684582603 (job 153042464253) and push run 49684574721 failed on b0d524e. PR logs confirm Python 3.12.16, lock freshness, locked sync and Ruff lint passed; Ruff format failed on replay.py, so mypy, pytest, coverage and doctor were skipped. Applied exact reported generator-expression formatting in 6bd36b9. Architect/data/quant: no semantic changes; QA: assertions unchanged; DevOps: locked gates unchanged. Manager: require replacement CI, no merge or M3. Main CI 49664783391 remains successful.

## M2 replay verification — 2026-12-16

Feature a952e9c391a6614708723f83e38ceea3a7589160 passed PR CI 49694350858 and push CI 49694343762. Job 153075733507 confirms Python 3.12.16, lock freshness, locked sync, Ruff lint/format, mypy (7 source files), 35 tests passed in 1.67 s, 95.12% package coverage (85% gate), replay.py 100% line coverage, and doctor success. Main 4b8e5e0 CI 49664783391 remains green. Architect: replay foundation verified; data engineer: explicit opening timestamps remain open; quant engineer: next-bar price semantics retained; QA: coverage is not proof of complete causal correctness; DevOps: locked checks passed. Manager: M2 remains open pending explicit open-time feed and further acceptance; no merge or M3 in this increment. Uploaded specifications unavailable in conversation file search. Documentation-only evidence update; its own CI is not yet verified.


## 2026-12-17 — M2 explicit opening-time feed

Observed push and PR CI 49711456098 / 49711461932 successful for `a699ffa`; main `4b8e5e0` remains accepted M1. Added `event_feed.py` and temporal invariant tests on existing PR #7. Chose conservative strictly later opening eligibility, open-before-close tie ordering, one pending intent (skip callback while pending), and no inferred open times. Legacy replay preserved. Fresh CI pending. No new dependency or lockfile change. Source requirements consulted: master phase 03 and architecture runtime/event lifecycle sections. No live operations.
