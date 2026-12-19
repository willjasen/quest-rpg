# Quest decompilation guide

## Objective and initial state

Document a detailed, reproducible static-analysis procedure without resuming gameplay, original-client execution, Ghidra, servers or Rust/WASM. The task started on a clean isolated branch based on `main`. Existing decompilation, combat, numeric, world and F07 records are historical and remain unchanged.

## Actions

Read `AGENTS.md`, the current exporter source and relevant historical runbooks, including the F07 installer-provenance recheck. Created [the canonical guide](../docs/quest-decompilation-guide.md), with explicit source identity, preparation and project lifecycle, current exporter contracts, validation boundaries, VB6/COM and numerical analysis, bounded examples, troubleshooting and a handoff template. Linked it from `AGENTS.md`, the root README, the documentation roadmap and script index. The earlier 69-target export and current 86-candidate source are distinguished.

## Verification and final state

Documentation-only review checks relative links and anchors, current exporter contracts and `git diff --check`. No tests, Ghidra, original client or installer execution, extraction, network probes, gameplay or raw decompilation were performed. Historical installed-client evidence remains distinct from the archive: executable extraction and equivalence remain unresolved. Commit only task-owned documentation and leave historical records untouched.
