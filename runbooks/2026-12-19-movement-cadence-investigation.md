# Movement cadence investigation for issue #79

## Objective and initial state

Trace native movement timing, movement-count lifetime and encounter-probe order without running the client. The browser currently animates one tile over 180 ms and rolls for an encounter after a completed, eligible step. Read the earlier [collision recovery](2026-12-19-world-collision-recovery.md), [F01 recovery](2026-12-19-f01-world-movement-recovery.md) and [service-slot recovery](2026-12-19-building-services-recovery.md).

## Evidence and limits

The earlier exact-SHA decompilation identifies native position update `0x4B6DC0`, movement probe `0x4B6FB0`, blocking predicate `0x4CBEC0` and encounter membership `0x4CBF40`. The position update calls the probe before changing raw coordinates and stops when blocked. The probe derives a destination record and uses separate blocking and encounter membership checks. Issue #79 reports a 20 ms serialized design-time interval for `Timer3` and a movement loop initialized for four one-unit probes; these details were not independently rechecked here. These are code and form-design observations, not observed callbacks per second or distance per keypress. The issue also reports separate key polls in the callback and movement routine, and a random draw after an unblocked probe but before encounter terrain; the normal and bolas divisors are 90 and 45. It does not establish the native random algorithm or a browser-equivalent draw sequence.

The checked-in exporter includes `world_position_update` and `world_movement_probe`. Its private Ghidra project, pseudocode and extracted executable were unavailable in this worktree, although the archived installer is present, so a fresh decompilation and a full cross-reference sweep for timer enablement, interval writes and movement-count resets could not be completed. No native client was run. In particular, a design-time interval cannot establish actual timer delivery, and the four-probe initialization cannot establish whether all four run on every callback, keypress, held key or uninterrupted movement sequence. Blocking's effect on the loop counter and all reset paths remain unresolved. Network packet cadence is not a substitute for callback or probe cadence.

## Conditional cadence specification

| Boundary | Supported ordering | Unknown |
| --- | --- | --- |
| Timer | `Timer3` has a serialized 20 ms design-time interval. | Enabled state in play, runtime interval changes, callback delivery and scheduling drift. |
| Input | Callback and movement routine each poll keys. | Whether one input event causes one or several movement attempts. |
| Movement | A four one-unit probe loop is initialized; position update checks the destination before mutation. | Counter lifecycle, raw coordinate units, bounds, conversion and blocked-attempt counter behavior. |
| Encounter | Blocking suppresses the encounter path. An unblocked probe consumes a draw before encounter-terrain membership; normal/bolas divisors are 90/45. | Whether every loop iteration reaches this path, bolas activation lifecycle and exact RNG stream. |

Thus elapsed time cannot yet be converted into a proven count of movement attempts or encounter draws. The browser's one chance per completed tile is a documented adaptation, not a native cadence claim. The native draw-before-terrain order also cannot safely replace the browser's current terrain-before-draw order without resolving its probe/coordinate contract and RNG model.

## Actions, verification and final state

Inspected issue #79 and #21, the current F01 docs, previous runbooks, exporter candidate list and `web/app.js` movement path. Confirmed the browser rejects blocked destinations before animation, then tests terrain and draws after completing an eligible step. Updated the F01 plan and README to distinguish this from native probe ordering. No code, native binary, server, client process or paused migration was changed. Verification is limited to source and documentation review plus `git diff --check`; no gameplay or automated tests were run because no web behavior changed.

Remaining work: recover the private analysis artifacts or reimport the exact client for a complete timer/counter call and write-reference trace, cross-check the relevant assembly, then validate the raw-to-tile contract before any browser RNG-order or cadence change. Runtime delivery would require separate authorization to run the native client.

## Continued exact-client trace

After PR #89 merged, continued issue #79 from current `main` in a new clean worktree. Read the [canonical decompilation guide](../docs/quest-decompilation-guide.md), [Intel Ghidra setup](2026-12-19-ghidra-intel-verified-install.md) and newer F01 timer, input, buffer and coordinate runbooks. The committed NSIS installer has SHA-256 `423f7e3875b9777244c7c69bce54a82b7b6fe866dc31a4cd059b548c78d92a6c`. The existing extractor produced a PE32 x86 `client.exe` in private temporary storage with SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`; its hash was unchanged after analysis. RetDec 5.0 selectively decompiled `0x4C1740` and `0x4B6DC0`–`0x4B7490`. A fresh Ghidra 12.2 project used x86_64 OpenJDK 26 and the previously built Intel native decompiler; the checked-in exporter completed the movement entries. One unrelated candidate timed out. Source, project, generated C and logs remain outside Git under `/private/tmp/quest-issue79-*`.

Bounded assembly at `0x4B6ECF`–`0x4B6F71` confirms Ghidra's interpretation: `0x4B6DC0` copies the movement-count word `0x4EF6FE`, calls probe slot `0x934`, then either updates the raw coordinates and decrements the local count or sets a local stop flag and decrements after a blocked result. The loop checks that flag before another probe. RetDec exposes the loop and count but incorrectly places the coordinate updates ahead of the probe in its emitted C; the instruction order resolves that disagreement. A direct-reference search of the client `.text` found a write of four at `0x4B3447` and the read at `0x4B6E0A`; indirect writes remain possible. Assembly at `0x4B7302`–`0x4B73D5` confirms a blocked probe skips the random draw, while an unblocked probe calls the random helper before the encounter-tile predicate. This ordering is static evidence, not a measured draw rate.

The newer [timer runtime trace](2026-12-19-f01-timer-runtime.md) identifies direct enable/disable access but not actual delivery or indirect interval changes. The [coordinate contract](2026-12-19-issue-80-coordinate-contract.md) still lacks runtime buffer dimensions and raw-to-browser tile conversion. Thus no elapsed-time-to-probe formula or justified browser RNG-order change follows from the fresh decompilation. No native client, original server, gameplay, or web behavior was run or changed. RetDec's selected functions and the relevant Ghidra export/assembly were reviewed; no browser test applies to this documentation-only update.

Tracked follow-ups: [#230](https://github.com/willjasen/quest-rpg/issues/230) for actual timer delivery and [#231](https://github.com/willjasen/quest-rpg/issues/231) for count writes/lifecycle. Existing [#80](https://github.com/willjasen/quest-rpg/issues/80) covers coordinate mapping, [#29](https://github.com/willjasen/quest-rpg/issues/29) covers native RNG compatibility, and [#21](https://github.com/willjasen/quest-rpg/issues/21) covers bolas and remaining map rules. Issue #79 retains the cadence and browser-order integration decision after those contracts are supported.
