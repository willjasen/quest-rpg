# Expand the solo game viewport

## Objective and initial state

Follow up on [#277](https://github.com/willjasen/quest-rpg/issues/277) and the
[fixed-viewport layout](2026-12-19-game-page-fixed-viewport.md). PR #276 prevented
page scrolling but capped the map at its intrinsic 544 by 384 pixels and the
centered main at 1120 pixels. Large desktop viewports consequently wasted space.
This task changes browser layout only, not native mechanics or fidelity.

## Actions

- Expand active solo play to the viewport, preserving the narrow landing form.
- Reserve actual space for stats, status messages, navigation and controls, then
  resize the complete map proportionally with a ResizeObserver.
- Keep reset aligned to the map's right edge; stack it below movement controls
  when the map is too narrow to accommodate both without overlap.
- Use a stats sidebar on wide and short landscape viewports, with internal stats scrolling
  if necessary. Game-page scrolling stays disabled; forum styles are unchanged.

## Verification and final state

Run with the existing environment:

```sh
/tmp/quest-rpg-playwright-venv/bin/python -m unittest -q \
  web.tests.test_movement_playwright web.tests.test_static_forum_playwright
git diff --check
```

All 56 browser cases passed. Forum packaging initially failed because `pefile`
was absent from that environment; installing the existing `requirements-web.txt`
resolved the dependency failure without repository dependency changes.

The new interaction matrix verifies proportional, maximally fitted map bounds,
visible statistics, hit-tested controls, movement by button and keyboard, reset
cancellation, About, saved-game reload and ineffective page-scroll attempts.
Bundled-asset coverage checks all four canvas corners and its center are painted.
The packaged forum case exercises actual wheel scrolling on a long topic.
Existing popup, battle, location, recovery and homepage cases also pass.

| Viewport | Map (CSS pixels, rounded) |
| --- | --- |
| 1920 x 1080 | 1234 x 872 |
| 1280 x 720 | 724 x 512 |
| 1024 x 768 | 722 x 510 |
| 375 x 720 | 341 x 241 |
| 320 x 480 | 257 x 182 |
| 667 x 375 | 282 x 200 |
| 844 x 390 | 303 x 214 |

A separate bundled-asset comparison against the merged base measured 546 x 386
before versus 1234 x 872 after at 1920 x 1080, and 387 x 274 before versus 724 x
512 after at 1280 x 720. The desktop map uses about five times the previous area
at 1920 x 1080. Before/after desktop and mobile screenshots were inspected and
kept in session artifacts, not Git.

## CI follow-up

The initial PR check ([run 50572298271](https://github.com/willjasen/quest-rpg/actions/runs/50572298271))
failed only at 320 x 480: Ubuntu Chromium measured a 104 x 74 map against the
140 px minimum, while the other 60 tests and all setup steps passed. The layout
left the three skill progress fields stacked at this narrow, short size, making
the result sensitive to platform font metrics. Compact short-portrait stats now
place each skill's value, bar and progress text on one line; the test also checks
that every stat card remains unclipped at 320 x 480. Both targeted viewport and
stats tests pass locally, measuring 257 x 182 at that size.

The rerun ([run 50572772447](https://github.com/willjasen/quest-rpg/actions/runs/50572772447))
passes all 61 Playwright tests on Ubuntu Chromium; the 320 x 480 map measures
211 x 150. Setup, dependency installation, forum build and the test step all
passed.

The game has no page scrolling; the complete map, controls and statistics remain
accessible at the tested sizes. Aspect-ratio preservation leaves some lateral
space on wide monitors. Very short portrait screens still require a small map to
retain all statistics and controls; increasing it further would require a
different interaction design. Verification used Chromium, not physical mobile
devices or other browser engines. The 320 x 480 map measures 257 x 182 on local
macOS Chromium and 211 x 150 in Linux CI. No native-game fidelity claim is made.
