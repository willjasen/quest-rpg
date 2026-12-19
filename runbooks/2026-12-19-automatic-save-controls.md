# Automatic solo save controls

## Objective

Remove the manual save action while preserving browser-local autosave and the load/reset controls for issue #178.

## Initial state

The solo world exposed Save now, Load saved game and Reset saved game. Movement and other game-state transitions already called the existing `saveSolo()` function.

## Actions

- Removed the Save now button from the solo world.
- Removed the Save now click listener and kept the existing automatic `saveSolo()` calls.
- Kept Load saved game and Reset saved game available.
- Updated Playwright coverage to verify the manual button is absent and an automatic move save is restorable.

## Verification

- The focused automatic-save/load Playwright test passes.
- The full 40-test solo movement suite has one reproducible unrelated asset-status failure: `test_missing_enemy_portrait_is_reported_without_disabling_battle` cannot find `#encounter-status`.
- The remaining 39 solo movement tests pass.

## Final state

The manual save button and listener are removed. Automatic movement saves remain and load/reset controls remain available.

## Remaining work

- Commit and push the task-owned changes, then open the pull request.
