# Homepage About popup

## Objective and initial state

Implement [issue #165](https://github.com/willjasen/quest-rpg/issues/165): add a uniquely colored About button immediately left of Forum Archive, with a hover popup like Attribution. The task started in a clean isolated worktree.

Consulted the [Attribution popup](2026-12-19-attribution-popup.md) and [narrow alignment](2026-12-19-attribution-narrow-alignment.md) runbooks. This is homepage UI, not native gameplay research; no decompilation is required.

## Actions and decisions

- Added a teal About button and a named, scrollable floating region summarizing documented solo capabilities, browser-local saves, asset requirements and incomplete features.
- Reused Attribution's interactions through a shared initializer and shared panel styles: mouse hover, click/tap/Enter/Space pinning, Close, Escape, outside click and focus return.
- Anchored About's panel at the left edge and preserved Attribution's right anchor. Allowed Forum Archive to shrink on narrow screens while keeping top alignment.
- Updated the README and added focused browser coverage. Public metadata, routes, packaging and gameplay remain unchanged.

## Verification and final state

The default Python lacked Playwright; reused the existing `/tmp/quest-forum-link-venv` environment documented in the narrow alignment runbook.

All eight focused Chromium tests passed:

```sh
/tmp/quest-forum-link-venv/bin/python -m unittest -v \
  web.tests.test_movement_playwright.SoloMovementTests.test_homepage_links_to_forum_archive \
  web.tests.test_movement_playwright.SoloMovementTests.test_about_hover_overview_and_dismissal \
  web.tests.test_movement_playwright.SoloMovementTests.test_about_keyboard_close_and_popup_switching \
  web.tests.test_movement_playwright.SoloMovementTests.test_about_touch_and_narrow_layout \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_hover_credits_and_dismissal \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_keyboard_close_and_outside_click \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_touch_and_narrow_layout \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_narrow_layout_with_wrapped_forum_label
```

Coverage confirms button order/alignment and four distinct colors, overview text, hover persistence, pin/toggle, keyboard focus retention/return, dismissals, popup switching, touch and panel/control containment at 320px. No browser JavaScript errors were observed. `git diff --check` passed. Other engines and the full gameplay suite were not run.

The feature is complete and ready for an open review PR linked to the issue. Existing deployment/asset requirements and incomplete gameplay remain unchanged.
