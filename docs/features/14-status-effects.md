# F14: Named status effects and counter lifecycle

**Status:** Counter behavior partly recovered; named effects absent. [Roadmap](../README.md).

## Existing behavior and evidence

[Enemy-turn recovery](../../runbooks/2026-12-19-quest-enemy-turn-recovery.md) shows counters `0x4EF836` and `0x4EF838` suppress enemy-gauge increments after readiness checks. This ordering is established, but the effect names and complete application/expiration behavior are not.

## Objective and scope

Implement supported effects with explicit application, ticking, expiration and cleanup, keeping their native identity separate from guessed RPG labels.

## Dependencies and unresolved decisions

- Requires F05's scheduling/tick contract and F04 counter widths.
- Recover names, sources, durations, stacking/reapplication, immunities and resets. F13 consumes the effect model but is not a prerequisite to recover it.

## Implementation plan

1. Trace every writer and reader of the known counters/flags, connecting each to an actual named effect or retaining a clearly internal unknown identifier.
2. Specify whether each effect changes readiness, gauge increments, damage or action eligibility, and at which boundary it ticks.
3. Implement a shared supported-effect state and expose hooks to spells, weapons and enemy actions.
4. Add truthful effect feedback and clear state at the recovered expiration/battle/restart boundaries; avoid leaking a prior effect into another encounter.

## Acceptance criteria

- Effects tick at the documented boundary and preserve readiness-before-suppression ordering.
- Reapplication and expiration cannot duplicate or permanently retain a counter.
- Unknown counters are not advertised as a named stun/sleep/poison effect.
- F13 and other callers use one effect lifecycle rather than incompatible copies.
