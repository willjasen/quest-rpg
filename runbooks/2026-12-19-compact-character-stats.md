# Compact character stats above the game

## Objective and initial state

Reduce the vertical space occupied by the solo character stats above the Llirrem map. The resources, attributes, and skills groups were stacked in one column on every screen size.

## Actions

- Made the stats groups share responsive columns, with a minimum group width that allows the layout to collapse naturally on smaller screens.
- Tightened the gaps and outer margins without hiding any stats or changing game behavior.
- Added Playwright coverage for three-, two-, and one-column viewport layouts.

## Verification and final state

The focused responsive-layout Playwright test passed at 1280px, 768px and 375px widths:

```sh
/tmp/quest-rpg-playwright-venv/bin/python -m unittest \
  web.tests.test_movement_playwright.SoloMovementTests.test_character_stats_groups_use_available_width_compactly
```

`git diff --check` passed. No stats, game rules, save behavior, or project dependencies changed.

## Remaining work

None.
