# F03 Playwright coverage

## Objective

Add focused browser and server tests for Issue #25's character fixtures, encounter selection, unsupported-data handling and selected-enemy rewards.

## Initial state

The PR branch was clean but two commits behind `origin/main`. The merged `AGENTS.md` requires Playwright tests for web features and documents Python 3.13 setup. Existing browser checks covered movement/terrain only. One server persistence assertion still expected pre-F03 default attributes of 3.

## Actions

- Merged `origin/main` into the feature branch without rewriting its published history.
- Added Playwright coverage for starter HP/MP/stats, Slime HP/power, rewards computed from a changed selected record, and a missing enemy record that must not fall back to Slime.
- Added server tests for the starter fixture values and supported encounter input validation; updated stale post-allocation expectations to the F03 starting stats.
- Installed the ignored `.venv` dependencies and Chromium headless shell per `scripts/tests/README.md`.

## Verification

From the project root:

```sh
.venv/bin/python -m unittest discover -s web/tests -v
.venv/bin/python -m unittest discover -s scripts/tests -v
```

Both passed: 6 Playwright browser tests and 12 local server tests. The browser suite uses synthetic assets and an ephemeral loopback-only static server; no Quest installation or server is required.

## Final state

The tests exercise the supported fixture boundary and ensure unsupported solo enemy data is visible rather than silently replaced. Native starter defaults and a complete enemy catalog remain unresolved.
