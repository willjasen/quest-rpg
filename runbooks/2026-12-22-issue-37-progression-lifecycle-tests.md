# Issue 37 progression lifecycle tests

## Objective
Add focused browser state-machine tests for solo rewards, defeat and Leave Area restoration, as part of [issue 37](https://github.com/willjasen/quest-rpg/issues/37). Server-dependent `g73 == 2` behavior stays out of scope.

## Initial state
- `main` at `6f65e0e`. Solo reward, allocation, defeat and Leave Area behavior already exists in `web/app.js`.
- The F15 design doc says the normal-value subset is implemented and the full lifecycle is incomplete.

## Actions
- RetDec cross-check of exit routine `0x4DC4C0` and helpers `0x4DDD40`/`0x4DE100` (private outputs outside Git). The helpers build a request string and call a shared helper, so they were treated as server-dependent and skipped.
- Added `web/tests/test_progression_lifecycle_playwright.py`: victory rewards apply once across a repeated callback, defeat clears gold once, and Leave Area restores HP/MP and the provisional starting tile.
- Ran with a private Python venv outside the repo: `python web/tests/test_progression_lifecycle_playwright.py`.

## Problems and resolutions
- The first run failed because the battle dialog was closed, so Leave Area was not visible. The test now opens the dialog before the battle.

## Verification
- 2 tests, both pass.

## Final state and remaining work
- No gameplay code changed. The browser restart still uses the provisional starting tile. The native restart coordinates depend on the F01/F02 mapping (issues 228 and 98).
- Remaining: the `g73 == 2` server branch, native restart coordinates, and the stale-turn cancellation for restarts.
