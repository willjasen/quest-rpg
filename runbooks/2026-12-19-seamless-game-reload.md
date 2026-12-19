# Seamless saved-game reload

## Objective and initial state

Address [issue #204](https://github.com/willjasen/quest-rpg/issues/204):
the [earlier controls fix](2026-12-19-reload-controls-flash.md) still showed
the header and startup message while the deferred script and assets loaded.
This changes browser presentation, not native game mechanics.

## Actions

- Detect the presence of the local save before rendering and hide the header
  and startup status until startup resolves. First visits and inaccessible
  storage retain the existing startup display.
- Reveal the header for the restored game or recovery; release the visibility
  gate with an error message if the app script fails to load.

## Verification and remaining work

Nine focused Chromium Playwright cases passed using
`/tmp/quest-rpg-playwright-venv/bin/python -m unittest -v`, covering delayed
script and map loading, first visit, map failure, corrupt and out-of-bounds
saves, unavailable storage, failed script loading, saved position and battle
restoration. The battle test initially raced movement; it now waits for the
step to finish before starting the encounter. The user's deployed browser tab
is unshared, so direct verification there is unavailable.
