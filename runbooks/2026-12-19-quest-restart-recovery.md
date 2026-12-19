# Quest restart and allocation lifecycle recovery

## Objective and initial state

Continue [progression recovery](2026-12-19-quest-progression-recovery.md) by tracing restart HP restoration and allocation resets for the eventual solo-mode update. The saved exporter covers 45 candidates. Browser gameplay remains provisional, Rust/WASM is paused, and unrelated worktree changes must be preserved.

## Actions

Followed direct HP/MP writes, the allocation descriptor as well as its data pointer, and the state/report helpers called after defeat and allocation. Expanded the exporter to 50 candidates with location/report helpers, battle-exit restoration, its choice-handler caller and the alternate allocation-erase path. Added HP/MP, descriptor and restart-state reference addresses.

Used the existing Ghidra project, a compatible JDK, and a new private output directory:

```sh
"$GHIDRA_HOME/support/analyzeHeadless" \
  "$PWD/dist/quest-decompilation/projects" QuestClient \
  -process client.exe -noanalysis -readOnly \
  -scriptPath "$PWD/scripts/ghidra" \
  -postScript QuestDecompile.java "$OUTPUT"
```

With `CLIENT` and `DLL` pointing to the installed Beta 4.4.1 client and VB runtime:

```sh
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4dc4c0 --stop-address=0x4dc6b0 "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4cd91c --stop-address=0x4cd963 "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4d9420 --stop-address=0x4d94b5 "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4d5a75 --stop-address=0x4d5aa6 "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4e6660 --stop-address=0x4e667c "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4dcfb5 --stop-address=0x4dcfe8 "$CLIENT"
objdump -d --x86-asm-syntax=intel --disassemble-symbols=__vbaErase "$DLL"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x73501e9a --stop-address=0x73501ef4 "$DLL"
```

Decoded only referenced UTF-16 literals and PE import/export metadata with Python's standard library. An `objdump -s` attempt ignored the requested COFF address bounds and produced an overbroad private dump; used section-mapped byte reads instead. No binary or pseudocode was uploaded.

## Defeat exit and HP/MP restoration

| Evidence | Recovered behavior |
| --- | --- |
| Defeat `0x4D9420`-`0x4D94B5` | Sets raw restart coordinates as previously recovered, copies `RestartNearTown` into the Variant at `0x4EF0E8`, sets byte `0x4EF7B7` to 2 and byte `0x4EF7B6` to 1, then calls a form method at vtable offset `0x7DC`. The form method's complete behavior remains unresolved. |
| Choice handler `0x4CD180`, call at `0x4CD959` | Its `0x4EF8A4 == 0` branch reads the selected list item and compares it with `Leave Area` at `0x42D738`. A match calls `0x4DC4C0`. This identifies a choice-driven exit path, not an immediate heal in the damage handler. |
| Exit `0x4DC520`-`0x4DC566` | When `0x4EF7B7 == 2`, copies maximum HP `0x4EF31E` into current HP `0x4EF31C`, and maximum MP `0x4EF322` into current MP `0x4EF320`. Copies `RestartNearTown` into `0x4EF0E8` and clears word `0x4EF0FC`. |
| Exit `0x4DC568`-`0x4DC5B6` | When the same byte is 6, selects `OnMap`, clears `0x4EF0FC`, and invokes the location helper if `0x4EF1AE` is nonzero; this branch does not perform the HP/MP copies. |
| Exit `0x4DC5B8`-`0x4DC5BC` | A zero byte invokes the native VB end routine. A browser port must not confuse this with the defeat-heal branch. |
| Exit continuation | Calls form methods and battle UI cleanup. Complete method mapping, when the Leave Area option appears, subsequent map completion and elapsed timing are not yet verified. |

The HP/MP copies are client-local and precede later form calls; no incoming server stats are needed to calculate them. This does not establish end-to-end server-free restart compatibility or durable saving. The existing character-record parser at `0x483BB0` also writes current HP when `0x4EF0FC == 0`, so later incoming data can replace the locally restored value.

## Allocation reset lifecycle

The SafeArray descriptor starts at `0x4EF848`; its data-pointer field is `0x4EF854`. Reporting only direct references to the latter missed descriptor-based erasure.

| Evidence | Recovered behavior |
| --- | --- |
| Setup `0x4D5A84`-`0x4D5AA0` | Assigns five available points and calls `__vbaErase(0, &descriptor_pointer)` with the local descriptor pointer set to `0x4EF848`. This occurs before the existing encounter/battle setup continues, not inside allocation application. |
| Alternate path `0x4E6663`-`0x4E6676` | Also assigns five and erases the same descriptor. It is reached from `0x46C3C0`; the complete alternate-mode protocol is not recovered. The candidate is not labeled startup initialization. |
| Victory `0x4DCFB5`-`0x4DCFDA` | Sums six word-sized allocations at two-byte offsets. When the sum is five, clears available points to zero. This clears the pool, not the allocation entries. |
| Allocation apply and UI cleanup | The previously recovered stat writes do not directly erase the descriptor; cleanup is not an allocation-array reset. Later setup calls provide explicit erasure sites. |

Inspected `__vbaErase` and its internal helper in the installed runtime. It checks array locking, invokes the imported array-data destroy routine, and preserves or destroys the descriptor depending on feature bits. The installed OLE library exports confirm ordinals 39/38 are `SafeArrayDestroyData`/`SafeArrayDestroyDescriptor`. Exact buffer behavior for all descriptor flags, error paths and indirect writes remains outside this bounded recovery; do not replace the call with an unverified pointer-free operation.

## Reports and persistence limits

Victory/allocation/defeat reports share helper `0x478FA0`, which transforms text and invokes a late-bound COM method. Its exported body is not a local durable-save implementation. Full wire encoding, transport acknowledgments, server-side acceptance, and reconstruction of saved characters remain unresolved. Location helper `0x467E70` includes `OnMap` and named-location branches guarded by `0x4EF1AE`; these are not proof of an offline save or completed map transition.

## Findings and verification

The final saved exporter compiled and ran read-only with all 50 candidates completed and all three TSV reports emitted. Native instructions independently confirm the defeat byte, HP/MP copies, Leave Area call, descriptor erasure and pool clearing. Referenced literals and installed OLE export identities were checked locally. The original client's SHA-256 remains unchanged and Git whitespace checks passed.

No tests or game playthrough were run. No original executable was executed or patched, no character data/configuration/credentials were accessed, and no environments were started/stopped. Browser gameplay remains unchanged and Rust/WASM is still paused. Private outputs and intermediate research remain outside Git.

## Remaining work

Recover remaining form callbacks and map completion timing, complete allocation-reset/error semantics, report confirmation and saving. Named statuses, gauge thresholds, equipment meanings, starter values, complete ranged/spell actions and numeric compatibility remain prerequisites for a faithful solo update. Keep native exit behavior distinct from browser lifecycle decisions.
