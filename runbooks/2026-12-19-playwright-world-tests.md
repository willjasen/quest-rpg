# Playwright world movement tests

## Objective and initial state

Add browser coverage for the F01 movement and encounter guards after the user explicitly requested a Playwright test. The earlier [F01 recovery](2026-12-19-f01-world-movement-recovery.md) records the prior static-only work; native client execution remains outside this task.

## Approach

Run Chromium against the actual browser app served by an ephemeral loopback-only HTTP server. Intercept asset requests with a synthetic Standard2 map and generated images; original Quest assets, services and credentials are not used. Control `Math.random` to check encounter draws deterministically. Cover keyboard and button collision, blocked tiles also listed as encounter terrain, safe paving and town grass, eligible terrain, manual encounters and automatic encounters.

Install the test-only Python dependency and browser as described in the [test index](../scripts/tests/README.md). Run `python -m unittest discover -s web/tests -v`. The 1-in-90 browser boundary is checked immediately below and exactly at the threshold.

## Verification and remaining work

Installed the pinned Playwright dependency and Chromium headless shell into this session's private storage, leaving the shared browser cache and project environment unchanged. The three browser tests passed locally on Python 3.13; no OrbStack container, Quest app, Quest server, real assets or native execution were needed. The synthetic map and deterministic RNG validate the current browser adaptation, not native coordinate conversion, cadence, bolas semantics or other maps.
