# Reload controls main sync

## Objective and initial state

Merge `origin/main` into the reload controls branch for PR #198. The clean
branch matched its remote at `b0e7c49`; the fetched base was `e3c9c06`.
Consulted the [previous stats sync](2026-12-19-character-stats-autosave-main-sync.md)
and [reload controls fix](2026-12-19-reload-controls-flash.md).

## Actions

- Previewed the merge with `git merge-tree --write-tree HEAD origin/main`.
- Merged `origin/main` without committing and retained all entries in the
  conflicting runbook index. The incoming compact stats and reset-control
  layout coexist with the reload visibility fix.

## Verification and final state

Seven focused Chromium Playwright cases passed: delayed reload, failed restore,
corrupt save, homepage links and popup interaction, reset-control alignment,
and responsive character stats. Both working-tree and staged diffs passed
`git diff --check`. The merge retains both branches' changes.
