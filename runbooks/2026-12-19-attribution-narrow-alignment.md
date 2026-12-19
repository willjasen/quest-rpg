# Narrow attribution alignment

## Objective and initial state

Fix [issue #156](https://github.com/willjasen/quest-rpg/issues/156), where the Ubuntu Playwright run failed the narrow-screen attribution alignment assertion. The [original attribution runbook](2026-12-19-attribution-popup.md) records the popup behavior. This is homepage layout work, not a native-game fidelity claim.

## Diagnosis and change

At 320px, increasing the Forum Archive label's letter spacing reproduces wrapping and an 18px height difference between the buttons. The original flex row centered the different-height items, placing Attribution 9px lower even though both controls and the popup fit. The failing CI log does not include geometry or font details, so the exact Ubuntu trigger remains unconfirmed.

Align the flex items at their top edges rather than their centers. The existing button margins then align the button tops, including when the forum label wraps. The popup and its interactions are unchanged.

## Verification

The new focused Playwright regression reproduces the failure before the CSS change, checks the different heights and aligned top edges, and checks both buttons, the opened panel, and document overflow at a 320px touch viewport.

After the fix, the following five Chromium tests passed on macOS, including hover, keyboard, touch and desktop placement:

```sh
/tmp/quest-forum-link-venv/bin/python -m unittest -v \
  web.tests.test_movement_playwright.SoloMovementTests.test_homepage_links_to_forum_archive \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_hover_credits_and_dismissal \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_keyboard_close_and_outside_click \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_touch_and_narrow_layout \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_narrow_layout_with_wrapped_forum_label
```

The Ubuntu CI environment and full suite were not rerun locally. The new regression exercises the demonstrated layout mechanism independently of platform fonts.
