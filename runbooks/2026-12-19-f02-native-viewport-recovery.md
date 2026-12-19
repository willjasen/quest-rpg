# F02 native viewport recovery

## Objective and initial state

Continue Issue #22's native entrance/exit recovery after syncing `origin/main`. Re-read `AGENTS.md` and the issue itself rather than treating the roadmap implementation plan as sufficient: web behavior must be based on decompiled client routines, and unsupported behavior stays provisional. Issue #22 requires documented destinations and return rules, guards transitions, and distinguishes recovered native return positions from browser placeholders.

The latest `main` contains the [F01 coordinate contract](2026-12-19-issue-80-coordinate-contract.md), including a symbolic native probe formula. Before this follow-up, the formula's PictureBox dimensions and their runtime values were still listed as unknown. The working branch had no local edits before the requested sync.

## Investigation

The main form's OptionalObjectInfo at `0x40B244` points to 224 `ControlInfo` records beginning at `0x40B28C`. Record index `0x81` is named `pbDoubleBuffer`; its form-control getter slot is `0x2F8 + 4 * 0x81 = 0x4FC`. The form itself has a ControlInfo record with index `0xFFFF`; event sink slot 10 points through thunk `0x413614` to native callback `0x4B1F00`. These mappings were read from the exact-hash Beta 4.4.1 client. No event name is inferred for sink slot 10.

Decompiled `0x4B1F00` retrieves `pbDoubleBuffer`, writes `539` to its Width setter (`+0x84`) and `854` to its Height setter (`+0x8C`), then reads its Width and Height and compares them with `pbScreen` values to populate form fields. Bounded disassembly confirms the immediates and calls at `0x4B1F66`–`0x4B1F84` and `0x4B1FB1`–`0x4B1FC9`. The values are single-precision `539.0` and `854.0`. This is direct evidence of assignments in that callback, not proof that the callback has run before every movement probe, that the getters retain those values at probe time, or that no other code path overrides them.

F01's `0x4B6FB0` probe reads the same control's Width and Height getters (`+0x80`, `+0x88`), applies signed `__vbaFpI2` conversions around the center offsets, and divides by tile dimensions before indexing the row-major map. The control dimensions are therefore relevant to map-to-world positioning. The callback's assignments narrow one part of the uncertainty but do not complete native-to-browser conversion: callback timing, later writes/scaling, conversion boundaries, map origin and browser index alignment are not all established. Do not apply a calculated browser exit tile from these values alone.

Seven form-event candidates were added to `scripts/ghidra/QuestDecompile.java` under their sink-slot numbers, with the slot-10 handler included. The final exact-SHA read-only export emitted 84 pseudocode files; all 84 rows in `summary.tsv` completed and none failed. The exporter validates the executable SHA-256 against `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. A separate experimental scan that grouped code by adjacent method-table addresses falsely associated a display-info method with width setters; decompilation showed it only updates unrelated controls. That method was excluded from the exporter. This is why the retained evidence uses decoded form metadata, bounded routine decompilation and assembly rather than assuming an address range is a function.

Reproduce the exact-hash export with a new private output directory using the command in [map transition recovery](2026-12-19-f02-map-transition-recovery.md). Keep generated reports outside Git and the client read-only. The installed client hash must remain `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`.

## Verification and remaining work

The branch includes the latest fetched `origin/main` at `5a70b51`; its `docs/README.md` conflict was resolved by retaining the updated combat-scheduler status and the current 84-candidate count. The final read-only export after that merge completed all 84 candidates with no failures, and exporter validation confirmed the documented executable SHA-256. Bounded `objdump` output confirmed the two dimension assignments. No Quest app was run. No browser movement or transition behavior was changed because the conversion evidence remains incomplete.

Trace every effective `pbDoubleBuffer` dimension/scale write and the form-event dispatch lifecycle, then verify conversion rounding, map origin and one-based native indexing against the browser's zero-based map. Keep recovered native raw exit coordinates separate until these conditions support a reproducible mapping. Chest storage and destination semantics remain out of scope until their native data flow is recovered.
