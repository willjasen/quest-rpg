# Map error branch main sync

## Objective and initial state

Merge `origin/main` into the map error pop-up branch for PR #145. The worktree
was clean and matched its remote at `91ad766`; the fetched base was `1e4e66d`.
See [browser solo autosave](2026-12-19-browser-autosave.md) for the incoming
save behavior and [the map error change](2026-12-19-map-error-popup.md).

## Actions

- Previewed the merge with `git merge-tree --write-tree HEAD origin/main`,
  then merged without committing to resolve the two reported conflicts.
- Kept both runbook index entries and combined the dialog with saved-game
  startup. On a saved-game map failure, keep Play disabled to protect the
  existing save and focus the name field after the dialog closes.
- Adjusted the browser tests for autosave and the pop-up.

## Verification and final state

All 24 solo browser tests passed, including map-error dismissal and retry,
saved-game map failure, save preservation, and autosave restoration:

```sh
.venv/bin/python -m unittest web.tests.test_movement_playwright.SoloMovementTests -v
```

## Remaining work

The deployment still requires authorized game assets.
