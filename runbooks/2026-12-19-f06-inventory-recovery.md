# F06 inventory and equipment recovery

## Objective and initial state

Sync with main and recover client inventory and equipment behavior for issue #24 before implementing it. The earlier browser foundation was reverted because its equipment semantics were not supported by client evidence.

## Analysis

Merged `origin/main` into the task branch after it advanced through the NSIS extraction fix, Intel macOS Ghidra setup guidance and updated solo-web instructions. Read the updated `AGENTS.md`, the [decompilation guide](../docs/quest-decompilation-guide.md), the [issue #100 extraction runbook](2026-12-19-issue-100-nsis-client-extraction.md), and the [Intel macOS Ghidra runbook](2026-12-19-ghidra-macos-intel.md). The extractor now decodes all 48 payloads from the archived installer. The `client.exe` payload is 4,521,984 bytes, SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`; this byte-identifies it with the previously analyzed installed client. Historical observations therefore have verified source identity, but the updated guide says not to substitute prior output for a fresh trace in this task.

Analysis is read-only; the client is not executed and no account, game data, or protocol is accessed.

The historical Ghidra 12.2/OpenJDK 26 import used `QuestDecompile.java`; all 84 candidates completed. A separate bounded private Ghidra script decompiled nine selected inventory, item-detail and chest-related routines against that project using `-process client.exe -noanalysis -readOnly`. All nine completed, and the backpack loader and aggregate helpers were cross-checked against bounded x86 disassembly. These are historical results, not a fresh trace for the current continuation. The updated Intel macOS preflight reports `x86_64`; `brew info ghidra` reports Ghidra 12.2 not installed and its required dependency `openjdk@25`. System `java -version` selects Java 8, while x86_64 OpenJDK 26 exists at `/usr/local/opt/openjdk/libexec/openjdk.jdk/Contents/Home`. The existing `F06` project has a lock file and remains untouched. Follow the setup runbook: obtain user authorization before installing Ghidra, then use a new project rather than reusing the locked one.

## Findings and implementation boundary

- Installed-client `0x485BB0` reads five 36-byte backpack records, including three strings and eight 16-bit values; `0x4863E0` renders five positions. The renderer and loader do not establish a universal inventory capacity, stacking semantics, or the names of individual fields.
- `0x45F180` is called by the chest equip event and checks selected-item presence and existing weapon, armor or potion state before a request. It does not establish a complete local equip transaction. `0x45EEB0` checks for a free backpack entry before a chest-take request; server outcomes remain unknown.
- Installed-client `0x480380` and `0x480360` combine equipment values. Their individual meanings, conversions and overflow behavior are not established by these aggregates. No item catalog, price, stable ID or effect was inferred.
- Added an informational browser view with five unavailable positions. It explicitly states these are observations from the installed client, not verified archived-installer behavior or a capacity claim. It provides no item actions, snapshot contract or equipped stats; Unarmed behavior is unchanged.

## Verification and remaining work

After the final main sync, the NSIS extractor successfully wrote all 48 listed files to a new directory under `/private/tmp`; `client.exe` hash and byte count matched the documented values. Three targeted Playwright cases had passed for the view, starter fixture and solo rewards; two more passed for the merged Armory and chest behavior. `git diff --check` passed before this sync. Ghidra was not rerun: the documented preflight found no installed Ghidra, and its installation awaits authorization. The expanded general exporter was interrupted while pausing and is not included in this change. Generated decompilation reports remain private.

Follow-ups: [#100](https://github.com/willjasen/quest-rpg/issues/100) tracks extraction and source correlation, [#108](https://github.com/willjasen/quest-rpg/issues/108) backpack record identity/capacity, [#110](https://github.com/willjasen/quest-rpg/issues/110) equipment semantics, and [#109](https://github.com/willjasen/quest-rpg/issues/109) the resulting validated snapshot and atomic operations. Existing [#84](https://github.com/willjasen/quest-rpg/issues/84), [#85](https://github.com/willjasen/quest-rpg/issues/85), and [#97](https://github.com/willjasen/quest-rpg/issues/97) track catalog, transaction reconciliation and chest behavior. No feature-completion claim is made for #24.
