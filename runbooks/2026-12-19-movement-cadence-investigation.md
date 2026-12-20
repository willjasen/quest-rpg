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
