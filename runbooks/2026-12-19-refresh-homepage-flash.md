# Saved-game refresh homepage flash

## Objective and initial state

Fix [issue #175](https://github.com/willjasen/quest-rpg/issues/175): the solo
homepage was visible in the initial HTML while the deferred script read the
save and loaded the map and sprites. See
[browser solo autosave](2026-12-19-browser-autosave.md) for save behavior.

## Actions

- Initially hide the solo entry and show a startup status. Reveal the entry
  only if no game is restored, including save and map errors.
- Keep the existing save validation and error handling; this is a browser UI
  startup change, not a change to native Quest mechanics.
- Cover slow script and map loading, and failed saved-game restoration, in
  the Playwright solo suite.

## Verification and final state

- The documented `.venv` was absent in this worktree. Installed the pinned
  Playwright dependency into a session-only virtual environment and used the
  already-cached Chromium browser.
- Six focused Playwright cases passed: slow restoration without a homepage
  frame, failed saved-game map loading, corrupt save, initial map failure and
  retry, save reset, and the normal homepage.
- The game resumes without displaying the solo entry first. Missing or invalid
  saves and map-loading failures still return to the existing recovery UI.
