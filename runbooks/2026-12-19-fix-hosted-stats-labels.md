# Fix hosted 1024px stats labels

## Objective and initial state

Fix [issue #222](https://github.com/willjasen/quest-rpg/issues/222). The merge-triggered Playwright run passed 51 tests but failed because one character-stat label wrapped at a 1024px hosted Chromium viewport.

## Actions

- Keep stat-card labels on one line with `white-space: nowrap`.
- Preserve the existing compact label styling and horizontal overflow checks.

## Verification

Run the focused character-stats test and the complete browser suite:

```sh
.venv/bin/python -m unittest web.tests.test_movement_playwright.SoloMovementTests.test_character_stats_groups_use_available_width_compactly -v
.venv/bin/python -m unittest discover -s web/tests -v
```

Both the focused 1024px test and the complete 52-test suite passed locally.
