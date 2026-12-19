# Distinct attribution button color

## Objective and initial state

For [issue #160](https://github.com/willjasen/quest-rpg/issues/160), distinguish the homepage Attribution button from Play solo and Forum Archive without changing layout or popup behavior. Attribution inherited the Forum Archive blue from `.forum-link button`. See the [attribution popup](2026-12-19-attribution-popup.md) and [narrow alignment](2026-12-19-attribution-narrow-alignment.md) runbooks.

## Change and verification

Set only `#attribution` to muted lavender `#b8a4cf`, retaining its dark text. The homepage placement test now requires three distinct computed background colors; it failed before the change because Attribution and Forum Archive were both `rgb(135, 167, 201)`.

The existing foreground `#171a16` has a calculated 7.73:1 contrast ratio against the new background. Five focused Chromium tests passed on macOS:

```sh
/tmp/quest-forum-link-venv/bin/python -m unittest -v \
  web.tests.test_movement_playwright.SoloMovementTests.test_homepage_links_to_forum_archive \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_hover_credits_and_dismissal \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_keyboard_close_and_outside_click \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_touch_and_narrow_layout \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_narrow_layout_with_wrapped_forum_label
```

The other button styles, popup behavior and narrow alignment remain unchanged. Other browser engines and the full suite were not run.
