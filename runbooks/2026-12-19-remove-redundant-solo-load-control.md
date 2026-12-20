# Remove redundant solo load control

## Objective

Remove the always-visible Load saved game button because the browser-local save is already restored automatically at startup.

## Initial state

The button only validated the stored save and reloaded the page. The startup path already restores valid saved state, and the world retained a separate confirmed-reset control.

## Actions

- Removed the load button and its reload click handler.
- Kept automatic saving, startup restoration and confirmed reset unchanged.
- Updated the Playwright case to verify the load button is absent and a reload restores the automatically saved position.
- Updated the root README and F16 feature status.

## Verification

- `/tmp/quest-rpg-playwright-venv/bin/python -m unittest web.tests.test_movement_playwright.SoloMovementTests.test_automatic_save_restores_the_saved_position_after_reload -v` — passed.
- `git diff --check` — passed.

## Final state

Solo progress continues to autosave and resume automatically. The redundant load control is removed; reset remains available.
