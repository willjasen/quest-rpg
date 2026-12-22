# F02: Entrances, interiors and exits

**Status:** Entrance catalog and browser panel transitions implemented. The native exit handler and several raw-coordinate targets are recovered, but native interiors, browser coordinate conversion and end-to-end map transitions remain incomplete. [Roadmap](../README.md).

## Existing behavior and evidence

[Building entry](../../runbooks/2026-12-19-building-entry-recovery.md) identifies Mining 249, Armory 119/120/143, Witch 329 and Barracks 330. [Issue #99's tile-region recovery](../../runbooks/2026-12-19-issue-99-tile-region-branch.md) confirms that tiles 23/33 enable `pbChest` outside region 4 and disable it in region 4. The outside-region branch refreshes `lstChest` and `lblChestGold` and resets a skill menu, but establishes no building destination or complete chest storage semantics. [Service recovery](../../runbooks/2026-12-19-building-services-recovery.md) shows that named buildings open distinct service views; not every building requires an interior map.

The [RetDec cross-check](../../runbooks/2026-12-19-chest-retdec-cross-check.md) produced a tile/region predicate that disagrees with the machine instructions for tile 33. The region boundary above is based on the assembly, not that pseudocode.

The decompiled exit handler at `0x4B31E0` compares the current location name and sets native raw world-position coordinates:

| Location string | X | Y |
| --- | ---: | ---: |
| Witch's Hovel | -60 | -325 |
| Llirrem Cottages | -1335 | -295 |
| Lakeside Suites | -1470 | -642 |
| The Mines | -426 | -1447 |
| Piggy's Pub | -690 | -295 |
| The Docks | 0 | -805 |
| The Arena | -1276 | -395 |

These are native raw-position values, not browser tiles. The separate `RestartNearTown` branch sets `OnMap` and `(-2890, -3036)`; it is not evidence that every building exit returns to that position. The Mines name is consistent with the confirmed Mining handler, but the analysis does not connect the other location strings to tiles 23/33 or other unresolved tile actions. The world/location-state routine at `0x4C1740` uses map-specific distance anchors and an Armory movement guard; it does not establish a general raw-to-browser conversion. F01's symbolic probe formula now has an additional native form-event assignment for the offscreen map control (`pbDoubleBuffer` Width 539, Height 854), but callback timing and later overrides remain unverified. Keep native raw targets separate from browser tiles. See the [decompilation runbook](../../runbooks/2026-12-19-f02-native-exit-decompilation.md) and [viewport recovery](../../runbooks/2026-12-19-f02-native-viewport-recovery.md) for evidence and limitations.

## Objective and scope

Implement the native destination and return lifecycle for each verified entrance. Load an interior only where native behavior and an authorized asset establish one.

The browser currently implements explicit `idle`, `entering`, `open` and `exiting` panel states. Armory, Mining, Witch and Barracks are cataloged by verified native handler. As a provisional solo adaptation, stepping onto the pictured tile 23 at Llirrem (101, 91) opens an informational chest screen; storage is unavailable. This deliberately differs from the native region-4 disable branch and does not apply to other 23/33 tiles. Held/queued movement is cleared before entry, movement and encounter entry are guarded while open, and return preserves the browser entrance position. The recovered raw coordinates are not applied until F01 establishes their mapping to browser coordinates.

The browser now retains the recovered native exit target separately from the
placeholder return position. Mining records `The Mines (-426, -1447)` and
Witch records `Witch's Hovel (-60, -325)`; Armory and Barracks remain explicit
unresolved native-return targets. `RestartNearTown (-2890, -3036)` is a
separate restart value and is not used as an ordinary building exit. No native
raw target is converted or substituted until F01 supplies a verified browser
coordinate contract.

## Dependencies and unresolved decisions

- Requires F01's coordinate/map contract and destination-specific assets from F18 where applicable.
- Tile triggers `0x4B7480`, chest refresh `0x486770`, selected chest event handlers, location state `0x4C1740`, exit handler `0x4B31E0` and menu callback `0x49AA00` have been decompiled. The 23/33 region-4 branch is now explicit: region 4 disables `pbChest`; outside region 4 enables and refreshes it. Chest operations and browser coordinate mapping remain unresolved. Do not assume 23/33 lead to Piggy's Pub.

## Implementation plan

1. Catalog each entrance condition, destination type, map restriction, entry position and exit rule with evidence.
2. Introduce explicit transition states that clear held/queued input and prevent battle or duplicate-entry races; preserve existing modal guards.
3. Load only verified maps/assets and retain the return context. Service views delegate to F07-F10 rather than simulating fictional interiors.
4. Convert native exit coordinates using F01; restore documented world/UI settings on return and keep chest interactions explicitly provisional until their storage semantics are recovered.

## Acceptance criteria

- Every enabled entrance reaches its documented service or interior and returns through a defined path.
- No movement or encounter can run during a pending transition.
- Return coordinates follow recovered behavior; current entrance-position preservation is not mislabeled native parity.
- Unsupported destinations cannot silently succeed, charge gold or alter character state.
