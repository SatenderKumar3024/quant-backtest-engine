# Documentation center

[Repository home](../README.md)

Choose a reading path; each page separates confirmed implementation from future design.

| Reading order | Topic | What you learn |
|---|---|---|
| 01 | [Architecture](architecture.md) | Context, components, trust boundaries |
| 02 | [Data pipeline](data-pipeline.md) | Observation schema, chronology, provenance |
| 03 | [Runtime execution](runtime-execution.md) | Actual CLI trace and proposed bar-by-bar simulation |
| 03a | [Detailed engine runtime design](engine-runtime-design.md) | Four proposed workflows, interface contracts, failure paths and acceptance gates |
| 04 | [Decision logic](decision-logic.md) | Strategy signals, order states, feedback |
| 05 | [Mathematical foundation](mathematical_foundation.md) | Prices, cash, equity, exposure and units |
| 06 | [Operations](operations.md) | CI, errors, troubleshooting and security |
| 07 | [Component inventory](file_inventory.md) | Source-file traceability and failure risks |
| 08 | [Quality audit](quality-audit.md) | Confirmed evidence and open acceptance gates |
| 09 | [Roadmap](../ROADMAP.md) | Research milestones and releases |

## Diagram index

| Diagram | Location | Evidence status |
|---|---|---|
| System context and high-level system | [Architecture](architecture.md) | Current and proposed separately |
| Internal module relationships | [Architecture](architecture.md) | Confirmed |
| End-to-end data pipeline and storage | [Data pipeline](data-pipeline.md) | Proposed |
| Runtime flow and sequence | [Runtime execution](runtime-execution.md) | Current and proposed separately |
| Decision logic, state transitions, feedback | [Decision logic](decision-logic.md) | Proposed |
| Failure and recovery, CI pipeline | [Operations](operations.md) | Current and proposed separately |

All diagrams are editable Mermaid source stored in these Markdown pages. Blue = input; cyan = ingestion; teal = processing; purple = algorithms; amber = checks; green = output; red = failure; gray = infrastructure. Text labels also convey meaning. GitHub rendering has not been independently previewed for this documentation update.
