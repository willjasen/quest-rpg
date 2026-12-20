# Game page fixed viewport

## Objective and initial state

Keep the browser game page from being scrollable while preserving normal forum-page scrolling. The first implementation hid overflow globally, including forum routes, and did not account for the solo layout extending below short mobile viewports.

## Actions

- Added `class="game-page"` to the game document body.
- Scoped root and body overflow rules to `body.game-page`; forum pages do not receive the game-page class.
- Kept the game main at `100dvh`, hid overflow, and resized the solo map to remain within the viewport.
- Compacted resource, attribute and skill cards for viewports at 480px and below.
- Updated Playwright coverage to verify desktop, mobile and short viewports and removed the obsolete scroll-dependent popup scenario.
- Investigated PR #276's failed Playwright check: the narrowed map was centered inside the world panel while its save controls remained aligned to the wider panel. Wrapped the map and controls in a shrink-to-fit board so their edges stay aligned at responsive map sizes.

## Verification

- Reproduced the failing `test_reset_saved_game_control_is_below_and_right_of_map` locally before the fix.
- Passed `test_reset_saved_game_control_is_below_and_right_of_map`, `test_game_page_is_not_scrollable`, `test_header_popups_stay_in_viewport_during_solo_play` and `test_pinned_popup_repositions_on_resize`.

All four focused Playwright tests passed after the fix; forum routes retain their separate styles and scrolling behavior.

## Final state

The game page no longer creates browser page scrolling and the solo map remains visible at representative desktop and mobile sizes. Forum scrolling is unchanged.
