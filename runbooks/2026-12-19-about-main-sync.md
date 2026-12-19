# About branch main sync

## Objective and initial state

Merge the latest `origin/main` into `willjasen-about-hover-button` for PR #166. The worktree was clean at `a638a20`, matched its remote branch, and was missing three base commits ending at `b110924`.

Consulted the [previous main-sync procedure](2026-12-19-map-error-main-sync.md) and incoming [explicit save controls](2026-12-19-f16-explicit-save-controls.md) runbook.

## Actions and resolutions

- Fetched `origin` and confirmed the remote feature branch had no additional commits.
- Ran `git merge --no-commit origin/main`.
- Resolved the only conflict in `runbooks/README.md` by retaining both the About popup and explicit-save entries.
- Reviewed the automatic merges: retained the About/Attribution controls, shared popup behavior and narrow-screen styling alongside the incoming save/load/reset controls, dialog and tests.
- Preserved both README updates; no gameplay logic was changed beyond the incoming base changes.

## Verification and final state

All 37 Chromium solo browser tests passed, covering About/Attribution behavior and layout, explicit save/load/reset, save preservation, map errors, movement, encounters and progression:

```sh
/tmp/quest-forum-link-venv/bin/python -m unittest -v \
  web.tests.test_movement_playwright.SoloMovementTests
```

The resolved staged diff passed `git diff --cached --check`. The merge retains the incoming base changes and the About feature, with no remaining conflicts. Commit and push the merge normally to the existing feature remote; leave PR #166 open for review. Other browser engines were not run.
