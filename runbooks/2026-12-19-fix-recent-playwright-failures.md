# Fix recent Playwright failures

## Objective and initial state

Resolve the repeated Playwright failures tracked by [issue #179](https://github.com/willjasen/quest-rpg/issues/179). Runs 50549307567 and 50549133346 failed because browser tests asserted status copy removed by recent UI simplification commits.

## Actions

- Keep the simplified UI unchanged; do not restore success or portrait-status copy.
- Assert the explicit save writes the expected position to the browser-local save, then verify loading restores it.
- Assert a missing enemy portrait stays hidden while Attack and Flee remain enabled.

## Verification

Run the browser suite from the repository root with the documented Playwright environment and DocFind 0.5.1 on `PATH`:

```sh
PATH="$HOME/.local/bin:$PATH" .venv/bin/python -m unittest discover -s web/tests -v
```

## Final state

All 43 browser tests passed locally on Python 3.13 with Playwright 1.56.0 and Chromium's headless shell. `git diff --check` passed. The recent failures were stale UI assertions; the app UI and autosave behavior were left unchanged.
