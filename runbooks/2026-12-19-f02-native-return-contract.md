# F02 native return contract

## Objective

Preserve decompiled native exit targets separately from browser return
placeholders for Issue #98, without claiming a conversion that Issue #80 has
not established.

## Initial state

Issue #98 depends on the F01 coordinate contract in Issue #80. The browser
return lifecycle kept only the entrance tile and position. This could obscure
the native target or make it tempting to substitute `RestartNearTown`.

## Actions

- Added an explicit native exit metadata table for Mining (`The Mines`,
  `(-426, -1447)`) and Witch (`Witch's Hovel`, `(-60, -325)`).
- Kept Armory and Barracks native exit targets unresolved.
- Added a separate `RestartNearTown (-2890, -3036)` state that ordinary
  building exits do not read.
- Included native-target or unresolved-target text in location panels and exit
  transition text.
- Retained browser entrance-position placeholders and existing movement,
  encounter and modal guards.
- Updated Playwright expectations to distinguish native targets from browser
  placeholders.

## Verification

Run the focused location test and the complete movement suite:

```sh
python3 -m unittest \
  web.tests.test_movement_playwright.SoloMovementTests.test_verified_entrance_pauses_play_and_returns_to_entrance \
  web.tests.test_movement_playwright.SoloMovementTests.test_armory_categories_keep_unrecovered_trading_unavailable
python3 -m unittest web.tests.test_movement_playwright.SoloMovementTests
```

## Remaining work

Issue #80 must establish runtime buffer values, conversion rounding, origin,
and map-index semantics. Then Issue #98 can map supported native targets to
verified browser tiles. Other location strings and building associations
remain undocumented. No ordinary exit may use `RestartNearTown` unless native
evidence establishes that behavior.
