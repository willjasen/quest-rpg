# F02 native exit decompilation

## Objective and initial state

Recover the native location-exit behavior for [F02](../docs/features/02-location-transitions.md) before changing or describing browser behavior as native parity. The browser panels from PR #42 return to the entrance tile. F01's raw-to-browser coordinate contract and verified interior-map assets remain unavailable.

The task branch was clean and two commits behind `origin/main`; it was fast-forwarded with `git fetch origin` and `git merge --no-edit origin/main` before documentation changes.

## Method

- Verified the installed Beta 4.4.1 client SHA-256 is `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`.
- Used the existing local Ghidra 12.2 installation and `scripts/ghidra/QuestDecompile.java` against that exact client. The read-only export covered all 69 configured candidates; generated pseudocode and the Ghidra project remain outside Git.
- Cross-checked the native exit branch and coordinate setter calls with bounded `objdump` output. The values below are raw native world positions, not browser tile coordinates.
- Inspected PE strings by mapping virtual addresses across all sections. An initial `.data`/`.rdata`-only scan missed the location strings because these literals are in `.text`.
- Did not launch the Quest app, patch the client, transmit client traffic, or inspect character data.

The initial Ghidra build selected a Java 8 Applet Plugin runtime, which Gradle rejected; using Homebrew OpenJDK 26 resolved that. A subsequent Gradle invocation from the repository root failed because it was not the Ghidra Gradle project; rerunning from Ghidra's `support/gradle` directory succeeded. Ghidra reported `MSVBVM60.DLL` missing from the project, so pseudocode remains tentative; the exit constants and setter arguments were checked against assembly.

## Recovered native behavior

The location-exit routine at `0x4B31E0` compares the current location string and calls the raw-position setters with these values:

| Location string | Raw X | Raw Y |
| --- | ---: | ---: |
| `Witch's Hovel` | -60 | -325 |
| `Llirrem Cottages` | -1335 | -295 |
| `Lakeside Suites` | -1470 | -642 |
| `The Mines` | -426 | -1447 |
| `Piggy's Pub` | -690 | -295 |
| `The Docks` | 0 | -805 |
| `The Arena` | -1276 | -395 |

The separate `RestartNearTown` branch writes `(-2890, -3036)` and sets the location name to `OnMap`. Do not treat this restart path as the normal return for every interior. `world_tile_triggers` at `0x4B7480` confirms tile 249 dispatches to Mining; the other location strings above are not proven destinations for Llirrem tiles 23/33. Those entrance destinations remain unresolved.

The location-state routine at `0x4C1740` uses map-specific distance anchors and includes an Armory movement guard. The movement probe at `0x4B6FB0` calculates a map-record index using viewport and tile dimensions. Neither establishes a general raw-coordinate-to-browser-tile conversion. The local installation's `maps` directory contains `PKmap.qmp`, `Rothar.qmp`, `dungeon.qmp`, `llirrem.qmp`, `noslin.qmp` and `velgrad.qmp`; no separate interior `.qmp` maps were present.

## Verification and final state

- All 69 exporter candidates completed; `MSVBVM60.DLL` was missing, and pseudocode was treated as tentative.
- The location strings and raw coordinate arguments were confirmed in the native exit branches and setter calls.
- The client hash remained unchanged. No Quest app was run.
- No browser behavior changed, so no additional Playwright tests were run. Existing F02 browser transition tests cover the placeholder return behavior.
- `git diff --check` passed for the documentation changes.

F02 documentation now distinguishes recovered native raw exit targets from the browser's entry-tile return. Applying native targets still depends on F01 coordinate conversion and verified destination assets; no coordinate values are applied to the browser.
