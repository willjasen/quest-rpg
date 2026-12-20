# Compact the solo status section vertically

## Objective and initial state

Issue #187 reports that the status cards above the Llirrem map remained too
tall after the groups were arranged in columns. The existing synthetic
Playwright fixture measured `#stats` at 276.53px high at 1280x900. The
engineering validation target is at most 207.39px, a 25% reduction, without
hiding any values or progress indicators. See the earlier
[compact stats runbook](2026-12-19-compact-character-stats.md).

## Actions

- Allocate desktop width according to the number and width of cards, and
  compact the spacing and progress bars. Reflow groups and cards as width
  decreases. The skill grid uses a wider minimum to keep labels readable.
- Preserve the existing status markup, game mechanics, and save behavior.

## Verification and final state

The focused layout test passed at 1280, 1024, 960, 959, 768, 375 and 320px.
At 1280x900 the status section measured 106.75px, down from 276.53px
(approximately 61%). All cards fit on one row per group at 1280px and
1024px; values and progress indicators remained visible without horizontal
overflow at every tested width.

```sh
PYTHONDONTWRITEBYTECODE=1 /tmp/quest-rpg-playwright-venv/bin/python -m unittest -v \
  web.tests.test_movement_playwright.SoloMovementTests.test_character_stats_groups_use_available_width_compactly
git diff --check
```

An additional existing starter/combat test passed its status assertions but
failed while waiting for the encounter dialog. The same failure occurred when
serving the original `HEAD` stylesheet. It remains outside this presentation
change; no game or test behavior was changed to conceal it.
