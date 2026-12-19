# Quest ranged-attack recovery

## Objective and initial state

Continue the [attack recovery](2026-12-19-quest-attack-recovery.md) by tracing the separate ranged handler. The Ghidra export at the time covered 69 candidate routines for the hash-verified Quest Beta 4.4.1 client. Starter values, server-selected enemy data and browser combat remain provisional. The worktree was fast-forwarded to current `origin/main` before this investigation.

## Actions and reproducible commands

Compared private pseudocode for `0x4DB100` with bounded x86 disassembly from the installed client. Re-ran the 69-candidate exporter against the existing Ghidra project in read-only mode to check the handler and related action-control routines. Decoded only the referenced constants used by its technique-control checks. The analyzed executable SHA-256 remains `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. No client was executed or patched; no protocol traffic was sent.

With `CLIENT` set to the installed Beta 4.4.1 executable:

```sh
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4db100 --stop-address=0x4db3fe "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4db3e2 --stop-address=0x4db678 "$CLIENT"
```

Keep the executable, project, pseudocode, disassembly and logs outside Git.

## Recovered path and limits

The `0x4DB100` candidate is called at `0x4B2C81` and `0x4CD619` from two UI-handler paths. It stops battle timers, caps current HP to maximum HP, and gets a technique multiplier from `0x4DD8D0`. Its attack calculation uses the player's STR, weapon value at `0x4EF488`, the equipment-attack aggregate from `0x480380`, and the current/max HP ratio. The code floors an intermediate through `__vbaFPInt`, multiplies by the technique multiplier, then converts to a signed word through `__vbaR8IntI2`. Preserve the native widths and conversion order; equipment-field meanings remain unresolved.

For weapon type `throw` (`0x42C190`) or `bow` (`0x42C184`), the handler compares player level with three times the respective Throw (`0x4EF620`) or Bowshot (`0x4EF630`) skill. If level is greater, it draws from 1 through the VB integer conversion of `0.75 * level` (the referenced values are `3.0` and `0.75`). A roll greater than three times the relevant skill zeroes an intermediate damage local.

There is a control-flow anomaly: after this check, the handler disables a battle control and unconditionally calculates damage again. Instructions `0x4DB3C9`-`0x4DB3DF` overwrite the same local, replace a zero result with one, and `0x4DB3E2`-`0x4DB3F8` subtract that value from enemy HP. The native path therefore does not preserve the control-miss zero through HP subtraction. Runtime behavior was not observed, and the disabled control's side effects were not independently tested; do not assume the same behavior in the browser without resolving those limits.

The fresh export also shows that the later `"You missed"` text branch tests the recomputed damage local, after the zero-to-one adjustment. This makes that branch appear unreachable on the ordinary path; this branch condition has not been independently checked against native instructions. The control setter obtains a main-form control through vtable getter offset `0x5EC` and calls its property setter at `0x8C` with false. Routine `0x4D87A0` obtains the same control and a neighboring control at `0x5F0`, then calls the same setter with true for both. This supports a UI action-disable/re-enable interpretation, but the control identity and property name are unconfirmed, and the sequence does not establish any effect on damage.

The handler sets byte `0x4EF861` at `0x4DB3CB`. The enemy damage handler `0x4D8A60` reads and clears this flag to select its alternate 1..6 draw instead of 1..9. The player attack then updates battle text and enters the common victory/report handler.

## Verification and remaining work

The fresh read-only export completed all 69 candidates. Its ranged and turn-action pseudocode agree on the shared control getter and false/true property-setter sequence; the ranged pseudocode also exposes the post-damage text condition. Native instruction ranges independently confirm the attack inputs, technique checks, flag write and final HP subtraction. The referenced constants were decoded from the verified executable. `git diff --check` passed. This was static analysis only: no tests, client playthrough, or live protocol probe was run. No gameplay or fixture code changed.

Clarify the disabled control's purpose and any runtime side effects. Equipment slots, spell actions, gauge-control values, named statuses and server-side encounter selection also remain unresolved.
