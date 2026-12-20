# Move homepage buttons below the arrows

## Objective

Place About, Assets, Attribution and Forum Archive at the very bottom of the page, below the solo movement arrows.

## Initial state

The shared navigation block appeared between the solo start panel and the world view, so it remained above the map and movement arrows during play.

## Actions

- Moved the existing navigation block after the world section, retaining its homepage visibility, order and behavior.
- Extended the homepage Playwright test to check that the navigation remains below the start panel and appears below both the world and arrow controls during solo play.
- Restored the local test environment because this worktree did not have a `.venv` or the Playwright package.

## Verification

Passed the focused Chromium placement test and six related popup-interaction tests:

```sh
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -r requirements-playwright.txt -r requirements-web.txt
.venv/bin/python -m unittest web.tests.test_movement_playwright.SoloMovementTests.test_homepage_links_to_forum_archive
.venv/bin/python -m unittest -v web.tests.test_movement_playwright.SoloMovementTests.test_about_hover_overview_and_dismissal web.tests.test_movement_playwright.SoloMovementTests.test_about_keyboard_close_and_popup_switching web.tests.test_movement_playwright.SoloMovementTests.test_about_touch_and_narrow_layout web.tests.test_movement_playwright.SoloMovementTests.test_assets_popup_contains_artwork_galleries web.tests.test_movement_playwright.SoloMovementTests.test_assets_touch_and_narrow_layout web.tests.test_movement_playwright.SoloMovementTests.test_attribution_popup_mouse_keyboard_and_touch
```

## Final state

The four buttons remain available on the start screen and appear beneath the movement arrows during solo play.
