# Issue #99 tile 23/33 region branch

## Objective and initial state

Finish the bounded native dispatch question for issue #99: determine the behavior of tiles 23 and 33 in and outside region 4, and avoid presenting an Llirrem browser action as a recovered destination.

The exact-hash Beta 4.4.1 `client.exe` was already preserved outside Git. Ghidra 12.2 and x86_64 OpenJDK 26.0.2.1 were available locally. The worktree started with the task branch and no owned source edits; existing runbooks already established the chest controls and outside-region refresh path.

## Investigation and actions

1. Verified `client.exe` SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`.
2. Imported the exact client into a private Ghidra project and ran the checked-in SHA-guarded `QuestDecompile.java` exporter in read-only mode.
3. Reviewed the completed `world_tile_triggers` function at `0x4B7480`. For tile 23 (`0x17`) or tile 33 (`0x21`), the region-4 branch disables `pbChest` getters by setting both control properties false. Outside region 4, the branch obtains `pbChest`, `lstChest` and `lblChestGold`, refreshes the chest list and gold label through `0x486770`, sets form state 5 and calls the skill-menu callback at `0x49AA00`.
4. Cross-checked the existing bounded assembly and control metadata: the outside-region path does not prove an interior destination, chest persistence, storage rules or the region 4 alternative as a map load.

## Implementation

Removed tiles 23 and 33 from the browser's solo location map, since the browser uses Llirrem's native region 4. The browser now leaves tile actions hidden on those cells instead of displaying a provisional chest notice or implying an unresolved destination.

Updated the F02 feature document and homepage status text to distinguish the region-4 disable branch from the outside-region chest-panel branch. No gold, inventory or character state is changed.

## Verification

- Exact client hash matched before analysis.
- Ghidra 12.2 private project imported and analyzed the PE32 client.
- `QuestDecompile.java` completed in read-only mode and exported `world_tile_triggers.c`.
- A focused Playwright test was updated to verify tiles 23 and 33 hide the location action in the synthetic Llirrem region-4 view.
- The full 30-test `SoloMovementTests` browser class passed.

## Final state and remaining work

Issue #99's native region behavior and browser boundary are now explicit. Chest operations, outside-region storage semantics, a destination map/return rule and native region-to-browser coordinate mapping remain unresolved. The browser intentionally does not implement a chest interior or charge state.
