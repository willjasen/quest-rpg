# F14 status-effect trace

## Objective and initial state

Investigate [issue #36](https://github.com/willjasen/quest-rpg/issues/36) before implementing named status effects. The browser still uses provisional alternating turns; [enemy-turn recovery](2026-12-19-quest-enemy-turn-recovery.md) establishes two unsigned-looking positive counters in the native scheduler, but neither their writers nor names. [F05](../docs/features/05-combat-scheduling.md) has not established the full scheduling contract.

## Evidence reviewed

- Native scheduler `0x4DD420` checks both gauges for readiness before decrementing `0x4EF836` or `0x4EF838`. Enemy readiness wins a tie. A positive `0x4EF836` suppresses the enemy increment and decreases every local iteration; a positive `0x4EF838` does so on every third local iteration. These are scheduler counter behaviors, not established status identities.
- The escape path also tests whether `0x4EF836` is positive, providing another reader with a different consequence. The direct-reference report described in the earlier runbook is explicitly incomplete for indirect or overlapping writes.
- Follow-up inspection of the installed client (SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`) found direct word writes: `0x4D75C6` clears `0x4EF836`, `0x4D75CC` clears `0x4EF838`, and `0x4DA597` assigns a nonzero word from a record at offset `+0x42` to `0x4EF836`. The latter follows a record flag check at `+0x44`; the record's identity and action source need decompilation before naming the effect. The direct instruction search found no nonzero write to `0x4EF838`; indirect or overlapping writes remain possible.
- The current web app has no shared effect state or recovered gauge scheduler. The existing effect names, sources, applications, durations, reapplication rules, immunity rules, and cleanup boundaries cannot be inferred from these reads.

## Actions and verification

Inspected the feature plan, related recovery runbooks, current browser code and local checkout. The earlier Ghidra project and reference TSV were not present in the repository or its ignored `dist` directory. The tracked installer contains `client.exe`, but the repository extractor cannot decompress its payload. After initially missing the bound CrossOver storage path, found the installed executable at the location in [the CrossOver runbook](2026-11-13-run-quest-client-in-crossover.md) and verified its hash against the earlier decompilation. Used bounded `objdump` ranges and a direct operand search; these establish the instructions above but do not establish all callers or indirect writes. No Quest app was started, no browser mechanics were changed, and no tests were run for this documentation-only investigation.

## Final state and remaining work

F14 remains blocked on complete native source/expiration evidence and F05 scheduling. With the now-located Beta 4.4.1 executable, regenerate the reference report in a private directory, inspect all direct and indirect writers/readers for both counters, and cross-check pseudocode with native assembly. Record source actions, tick boundaries, reapplication, battle exit and restart reset paths before adding shared effect state. The observed counter accesses are 16-bit words. Keep unknown counters internally identified by address rather than advertising stun, sleep or poison. No gameplay fidelity claim or effect implementation is made here.
