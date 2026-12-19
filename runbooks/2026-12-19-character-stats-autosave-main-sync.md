# Character stats autosave main sync

## Objective and initial state

Merge the latest `origin/main` into PR #183. The worktree was clean at `6182e17` and matched its remote. Main advanced to `a769f2b`, bringing [automatic solo save controls](2026-12-19-automatic-save-controls.md) after the [previous character-stats sync](2026-12-19-character-stats-main-sync.md).

## Actions

- Fetched both branches and previewed the merge with `git merge-tree --write-tree HEAD origin/main`.
- Merged with `git merge --no-ff --no-commit origin/main`. Preserved both branches' entries in the conflicting runbook index.
- Retained the stats cards and incoming autosave, load and reset behavior.

## Verification and final state

All 39 `SoloMovementTests` passed in Chromium, covering stats, autosave/load, encounters, and progression:

```sh
/tmp/quest-rpg-playwright-venv/bin/python -m unittest -v web.tests.test_movement_playwright.SoloMovementTests
```

The resolved diff passed `git diff --check`. Commit and push the merge to the existing PR branch; keep the PR open.

## Remaining work

None.
