# Repository development and visual documentation rules

Scope: this repository. Preserve existing work and keep all development offline research only. Do not connect brokers, submit real orders, commit credentials, redistribute restricted market data, force-push, change visibility or publish unverified releases.

Before each change, inspect the current main tree, open PRs, CI, ROADMAP.md and DEVELOPMENT_LOG.md. Use coherent feature branches and conventional commits for development changes; do not bypass protected branches. Verify actual tests and CI before merging code. Do not fabricate lockfiles or evidence.

## Visual intelligence standard

Update README and docs alongside each material code change, following docs/index.md as the navigation hub. Detect, investigate, trace, visualize, document, verify. Provide confirmed/inferred/proposed/unknown labels. Each diagram must have a title, labeled data flows, entry and exit, readable layout and a caption. Prefer Mermaid; keep overview diagrams short and detailed diagrams on topic pages. Use blue for inputs, cyan ingestion, teal processing, purple logic, amber controls, green outputs, red errors, gray infrastructure. Include text labels independent of color. Validate rendered diagrams when tooling is available; disclose when not.

Trace actual source functions, inputs, processing, outputs, dependencies and failure modes in docs/file_inventory.md. Update applicable context, high-level architecture, module structure, data pipeline, execution sequence, decision/state/feedback, failure handling, CI and storage diagrams as features become real. Never imply a broker or live operation exists. Use concrete synthetic examples clearly labeled. Do not add irrelevant diagrams for nonexistent systems.

Use the five simulated specialist perspectives plus program manager. Record evidence, open acceptance gates, limitations, actual commit and CI details. Keep README beginner-readable, with detailed technical pages linked rather than a single wall of text.
