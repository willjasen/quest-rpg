# Fix Playwright action failures

## Objective and initial state

Resolve the repeated Playwright failures on `main` tracked by [issue #217](https://github.com/willjasen/quest-rpg/issues/217).
The browser suite passed locally after the fixes below. The workflow also created a separate open issue for every failed run.

## Actions

- Restored the solo-movement test position helper to wait for `mapX`, `mapY`, and a stopped step, then verify encounter or safe terrain.
- Corrected the unavailable-storage test to match the actual lowercase `reset game` control.
- Updated failure reporting to add a comment to the newest open Playwright-failure issue instead of creating duplicate issues.

## Verification

Run from the repository root:

```sh
.venv/bin/python -m unittest discover -s web/tests -v
git diff --check
```

The complete suite passed: 52 tests with no failures or errors.

## Final state

The Playwright test suite validates movement state instead of a no-op. The workflow reports repeated failures into one open issue.
