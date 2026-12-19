# F02: Playwright coverage

## Objective

Add browser tests for Issue #22's named and unresolved entrance panels, transition guards and return behavior using the existing synthetic-asset Playwright harness.

## Initial state and sync

The feature branch was clean and based on an older `main`. Fetched and merged the six newer commits from `origin/main` across two syncs, including one commit that arrived during the task; both merges completed without conflicts. Re-read `AGENTS.md` after the initial sync. It requires Playwright tests for web features.

## Actions

- Extended the synthetic Standard2 map with a reachable Mining trigger (tile 249) and unresolved entrance action (tile 23).
- Added browser coverage for automatic Mining entry, destination and return-context text, encounter disablement, no extra encounter draw during entry/open state, keyboard and duplicate-entry guards, button return, and resumed movement.
- Added coverage that tile 23 does not automatically open, requires its manual action, reports the unresolved destination, and can return with Escape and resume movement.
- Updated the Playwright test index to describe the added coverage.

## Verification

Installed the declared Playwright dependency and Chromium headless shell into private session storage, keeping the repository and shared browser cache unchanged. Ran `python -m unittest discover -s web/tests -v`: all five browser tests passed, including both new location-transition cases.

The suite uses an ephemeral loopback-only server and synthetic assets; it does not run the Quest client or server and does not establish native transition fidelity.

## Final state

The Issue #22 browser transition behavior has focused Playwright regression coverage. Native interior maps, transactions and raw exit-coordinate conversion remain unverified and out of scope.
