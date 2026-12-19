# Condensed game header main sync

## Objective and initial state

Merge the latest `origin/main` into `willjasen-condense-game-header`. The worktree was clean; the feature branch was one commit ahead and `origin/main` was two commits ahead.

## Actions

- Fetched `origin` and merged `origin/main`.
- Resolved the `runbooks/README.md` conflict by keeping both the compact-stats entry and the incoming saved-game-load entry.
- Preserved the incoming Playwright wait for the movement animation before checking its autosaved position.

## Verification and final state

The responsive-layout, automatic-save and reset-save Playwright tests passed:

```sh
/tmp/quest-rpg-playwright-venv/bin/python -m unittest \
  web.tests.test_movement_playwright.SoloMovementTests.test_character_stats_groups_use_available_width_compactly \
  web.tests.test_movement_playwright.SoloMovementTests.test_automatic_save_restores_the_saved_position_after_reload \
  web.tests.test_movement_playwright.SoloMovementTests.test_reset_save_requires_confirmation_and_returns_to_landing
```

The full 41-test movement module ran but still reported 9 failures and 2 errors in encounter/combat-related cases. Those failures were not resolved as part of this branch sync. `git diff --check` passed.

## Remaining work

None.
