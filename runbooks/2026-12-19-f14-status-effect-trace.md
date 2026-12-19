# F14 status-effect trace

## Objective and initial state

Investigate [issue #36](https://github.com/willjasen/quest-rpg/issues/36) before implementing named status effects. The browser still uses provisional alternating turns; [enemy-turn recovery](2026-12-19-quest-enemy-turn-recovery.md) establishes two unsigned-looking positive counters in the native scheduler, but neither their writers nor names. [F05](../docs/features/05-combat-scheduling.md) has not established the full scheduling contract.

## Evidence reviewed

- Native scheduler `0x4DD420` checks both gauges for readiness before decrementing `0x4EF836` or `0x4EF838`. Enemy readiness wins a tie. A positive `0x4EF836` suppresses the enemy increment and decreases every local iteration; a positive `0x4EF838` does so on every third local iteration. These are scheduler counter behaviors, not established status identities.
- The escape path also tests whether `0x4EF836` is positive, providing another reader with a different consequence. The direct-reference report described in the earlier runbook is explicitly incomplete for indirect or overlapping writes.
- The current web app has no shared effect state or recovered gauge scheduler. The existing effect names, sources, applications, durations, reapplication rules, immunity rules, and cleanup boundaries cannot be inferred from these reads.

## Actions and verification

Inspected the feature plan, related recovery runbooks, current browser code and local checkout. The earlier Ghidra project, reference TSV, and extracted `client.exe` were not present in the repository or its ignored `dist` directory. A targeted search of local CrossOver bottles found no Quest `client.exe`. The archived installer remains tracked, but its extractor documents that it cannot decode this executable. No Quest app was started, no browser mechanics were changed, and no tests were run for this documentation-only investigation.

## Final state and remaining work

F14 remains blocked on native write/source/expiration evidence and F05 scheduling. When the Beta 4.4.1 executable and analyzed project are available, regenerate the reference report in a private directory, inspect all direct and indirect writers/readers for both counters, and cross-check pseudocode with native assembly. Record source actions, tick boundaries, counter widths, reapplication, battle exit and restart reset paths before adding shared effect state. Keep unknown counters internally identified by address rather than advertising stun, sleep or poison. No gameplay fidelity claim or effect implementation is made here.
