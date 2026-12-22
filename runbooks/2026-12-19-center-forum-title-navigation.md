# Center the forum title in navigation

## Objective and initial state

[Issue #255](https://github.com/willjasen/quest-rpg/issues/255) requests moving the linked “Quest - Free Online RPG” label from the forum index content into the top navigation, centered alongside the forum links and theme control.

## Actions

- Updated `scripts/build_public_forum.py` to render the forum title as plain text in the shared navigation and remove the old linked breadcrumb from the homepage.
- Updated `scripts/forum_preview.css` to center the title between left-side navigation links and the right-side theme control. On narrow screens the title moves to its own centered row to avoid collisions.
- Added `web/tests/test_forum_navigation_playwright.py`, which builds the public forum from a small synthetic fixture and checks title semantics, desktop alignment and narrow-screen overflow.

## Verification and final state

- `.venv/bin/python -m unittest web.tests.test_forum_navigation_playwright -v` passed. Chromium verified centered title alignment at 801px and 1280px, the stacked layout through 800px, non-link semantics, non-overlapping controls, and absence of horizontal overflow.
- `git diff --check` passed.

## Recovery

Revert the task commit to restore the previous title breadcrumb and navigation layout.
