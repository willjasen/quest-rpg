# Remaining-feature planning

## Objective and initial state

Create one document listing outstanding work and a separate implementation plan for each feature. The browser has a working solo subset and informational building panels; native service recovery covers 69 candidates. Rust/WASM remains paused. Read the current README and the solo, world, building-service, attack, enemy-turn, progression, restart and packaging runbooks; preserve all older runbooks and unrelated edits.

## Actions and useful procedure

Create [the roadmap](../docs/README.md) and 19 plans in `docs/features/`. Separate completed behavior from gaps, research from implementation, and confirmed native behavior from proposed browser adaptations. Each plan includes evidence, dependencies/decisions, bounded steps and acceptance criteria.

Catalog world/data/numeric foundations, building services, inventory, skills/combat, restart, saving, UI/assets/audio, the paused Rust migration and optional connected compatibility. Barracks is a conditional clan-log feature, not assumed training. Keep cross-feature dependencies at the contract/milestone level so partial recovery can proceed without waiting for the whole port.

Link the roadmap from the root README and this runbook from the runbook index. Future maintenance: update both the catalog and the relevant feature plan when a slice lands; add its dated runbook without editing historical findings.

## Verification and final state

Documentation-only work: no gameplay, native execution, tests, dependency installation, service changes or paused-tool invocation. Confirmed one overview and 19 distinct plans, each with the required structure, and checked that all relative document links resolve. Git whitespace checks passed. Stage only this task's documentation and review `git diff --cached --check` before committing.

The plans describe future acceptance, not validation already performed. No implementation is authorized by creating them. Remaining decisions and recovery gates are recorded in the plans; priorities are suggestions rather than estimates or promises.
