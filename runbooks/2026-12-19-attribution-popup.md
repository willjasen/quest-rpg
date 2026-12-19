# Homepage attribution popup

## Objective and initial state

Implement [issue #154](https://github.com/willjasen/quest-rpg/issues/154): place Attribution immediately to the right of Forum Archive, with floating credits and a statement that the maintainer does not own the original rights. The homepage had only Forum Archive; the root README already documented the rights boundary.

See the [Forum Archive homepage link](2026-12-19-forum-archive-home-link.md) and [forum gateway](2026-12-19-forum-on-web-gateway.md) runbooks for existing navigation. This is independent homepage UI, not a claim of native gameplay fidelity; no decompilation is required.

## Actions and decisions

- Added an inline button and an anchored, scrollable, non-modal credits panel.
- Mouse hover opens the panel; leaving dismisses it unless pinned or keyboard focus is inside. Click, tap, Enter or Space pins/toggles it. Close credits, Escape and outside click dismiss it; closing from inside returns focus to Attribution.
- Credited original Quest creators and asset contributors, forum authors and Internet Archive preservation. Individual creator identities are not established in the tracked evidence, so no names or ownership assignments were invented.
- Preserved the README's disclaimer: the maintainer does not own original rights; attribution does not authorize redistribution. Added unofficial/non-affiliated wording.
- Updated the README and focused Playwright coverage without changing gameplay, public metadata, routes or packaging.

## Verification and final state

Playwright was missing from the default Python environment, so dependencies were installed in a task-local virtual environment outside Git. The first run passed placement and narrow touch layout; two dismissal checks targeted header text covered by the floating panel and timed out. Those checks now use an actual outside viewport point rather than covered content.

All four focused Chromium tests passed using that environment's Python:

```sh
python -m unittest \
  web.tests.test_movement_playwright.SoloMovementTests.test_homepage_links_to_forum_archive \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_hover_credits_and_dismissal \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_keyboard_close_and_outside_click \
  web.tests.test_movement_playwright.SoloMovementTests.test_attribution_touch_and_narrow_layout
```

Coverage confirms adjacent desktop placement, credit/disclaimer text, hover persistence, pin/toggle behavior, focus retention and return, dismissal, and a scrollable panel contained within a 320px touch viewport. No browser JavaScript errors were observed. `git diff --check` passed. Other browser engines and the full gameplay suite were not run.

The feature is ready for review; original-rights authorization and the incomplete game/deployment capabilities remain unchanged.
