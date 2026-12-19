# F02 map transition recovery

## Objective and initial state

Continue [native exit decompilation](2026-12-19-f02-native-exit-decompilation.md), focusing on the unresolved entrance-action callback and map-coordinate path. The browser's entrance return remains provisional. The task branch was clean; after fetching `origin`, it was one task commit ahead and 22 commits behind `main`. The requested merge of `origin/main` completed without conflicts.

## Investigation

The existing export identifies main-form slot `0x7A4` as public `Load_QMap` at `0x4B4270`, slot `0x8D0` as a private callback at `0x49AA00`, and slot `0xA14` as a private callback at `0x4C11A0`. Added the latter two as research candidates to the exact-SHA exporter. The slot metadata does not recover the private names.

With the previously imported exact-SHA project, a compatible JDK, and a new private output directory, run:

```sh
JAVA_HOME=/path/to/jdk "$GHIDRA_HOME/support/analyzeHeadless" \
  "$PWD/dist/quest-decompilation/projects" QuestF02 \
  -process client.exe -noanalysis -readOnly -scriptPath "$PWD/scripts/ghidra" \
  -postScript QuestDecompile.java /new/private/output
```

Assembly at `0x4B8004`–`0x4B8144` confirms that tile 33 or 23, when region `0x4EF6FA` is not 4, enables a control, sets the form byte at offset `0x72` to 5, and calls slot `0x8D0`. The newly decompiled `0x49AA00` is a skill-menu cycle: its state-5 branch sets that byte to 0 and changes a caption to `Skill Menus`. Bounded assembly at `0x49AA40`–`0x49AA74` confirms the state comparison, write and caption address; a PE-section read decodes the caption. This corrects the older assumption that the callback identifies an entrance. It does not identify what the separately enabled control does or prove that either tile leads to a building.

The existing tile dispatcher and `Load_QMap` decompilation show other map-load branches, subject to region checks. For example, tile 197 in region 1 calls `Load_QMap` for `rothar`, and tile 14 in region 4 calls it for `llirrem`. Bounded assembly confirms the relevant tile/region comparisons and calls through slot `0x7A4`. These observations do not establish all transition semantics or browser-ready spawn positions.

Assembly at `0x4B6EE3`–`0x4B6F6B` confirms that movement passes raw X/Y and directional deltas to slot `0x934`, and, if its result is not true, adds those deltas to raw X/Y. The probe's coordinate computation depends on control dimensions, conversion semantics and per-map fields; do not treat these globals as browser tiles. The newly decompiled `0x4C11A0` draws overlays for entries associated with the current region using raw-position differences and control dimensions; it is not itself a complete map-coordinate conversion.

The browser now calls tiles 23/33 unidentified actions instead of building entrances. Its manual notice is a browser adaptation, not the native skill menu or an implementation of the enabled control. Known destination panels and transition guards remain unchanged.

## Verification and remaining work

The final read-only Ghidra export completed all 71 candidates, including the two new callbacks. The original executable's SHA-256 remained `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`; it was not run or modified. The missing VB6 runtime in the project and uncertain Ghidra signatures limit pseudocode interpretation. Generated output remains private. Two targeted Playwright tests passed, exercising notices for both tiles and the existing Mining transition, including Escape and movement/encounter guards. `git diff --check` passed.

Determine the separately enabled control's action, the coordinate transform and applicable map assets before implementing native map transitions. Do not equate state-5 menu reset with an interior destination or claim native behavior for the browser notice.
