# Refine forum theme control

## Objective and initial state

Track [issue #77](https://github.com/willjasen/quest-rpg/issues/77): move the saved forum theme control to the top right, remove the corrupted separator glyphs, and use only Light/Dark button states while choosing the initial theme from system appearance. The existing navigation cycled System/Light/Dark and inserted middle-dot separators into archived and generated forum pages. The project already had a local stylesheet and Playwright coverage in `web/tests/test_forum_search.py`.

## Actions

- Replaced the three-state cycle with a Light/Dark toggle. On a fresh visit, `prefers-color-scheme` chooses the initial mode; explicit choices remain in `localStorage` across forum pages and reloads.
- Used flex layout and spacing for navigation, with the toggle pushed to the right, and removed separator glyphs from the shared navigation markup.
- Updated the forum Playwright test, script index and README description.

## Verification

Run the focused browser test with the project's Playwright environment:

```sh
.venv/bin/python -m unittest web.tests.test_forum_search -v
```

The first direct run with `python3` could not import Playwright. Following `scripts/tests/README.md`, created the ignored `.venv` with Python 3.13, installed `requirements-playwright.txt`, and installed headless Chromium. The focused test then passed. It checks the system-derived initial mode, two-state toggle, saved override across navigation and reload, top-right alignment, absence of separator glyphs, and continued search/image handling. `git diff --check` passed.

## Final state

The shared forum renderer now emits a top-right Light/Dark toggle without separators. Fresh visits follow the system color preference, and explicit choices persist. The focused forum Playwright test passed.
