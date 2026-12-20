# Keep header pop-ups in the viewport

## Objective and initial state

Fix [issue #251](https://github.com/willjasen/quest-rpg/issues/251): About, Assets
and Attribution opened above their buttons, clipping their contents when the solo
game placed the navigation near the top of the viewport. The
[navigation runbook](2026-12-19-restore-attribution-navigation.md) describes the
existing interactions. This is browser UI work, not native-game research.

## Changes and verification

Position each panel on the side of its button with more viewport space, constrain
its height and horizontal position, and update it on page scroll and resize.
Preserve hover, pinning, touch, keyboard dismissal and scrollable gallery content.

Run the focused Chromium Playwright cases with the existing Playwright environment:

```sh
/tmp/quest-forum-link-venv/bin/python -m unittest -v \
  web.tests.test_movement_playwright.SoloMovementTests.test_header_popups_stay_in_viewport_during_solo_play \
  web.tests.test_movement_playwright.SoloMovementTests.test_pinned_popup_repositions_on_scroll_and_resize \
  web.tests.test_movement_playwright.SoloMovementTests.test_about_hover_overview_and_dismissal \
  web.tests.test_movement_playwright.SoloMovementTests.test_about_keyboard_close_and_popup_switching \
  web.tests.test_movement_playwright.SoloMovementTests.test_about_touch_and_narrow_layout \
  web.tests.test_movement_playwright.SoloMovementTests.test_assets_popup_contains_artwork_galleries \
  web.tests.test_movement_playwright.SoloMovementTests.test_assets_touch_and_narrow_layout \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_popup_mouse_keyboard_and_touch
```

All eight targeted cases passed in Chromium on macOS. The new cases check all
three panels during solo play at desktop and 320px widths, pointer travel into
the panels, repositioning after scroll and resize, and scrolling expanded gallery
content. Existing cases cover mouse, keyboard and touch interactions. Other
browser engines and the full gameplay suite were not run.

The panels now remain visible and usable in the exercised layouts. No gameplay,
routes or asset packaging changed.
