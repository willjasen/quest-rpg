# F14: Named status effects and counter lifecycle

**Status:** Counter lifecycle model added for solo; named effects and action sources remain absent. [Roadmap](../README.md).

## Existing behavior and evidence

[Enemy-turn recovery](../../runbooks/2026-12-19-quest-enemy-turn-recovery.md) shows counters `0x4EF836` and `0x4EF838` suppress enemy-gauge increments after readiness checks. This ordering is established. [F14 decompilation](../../runbooks/2026-12-19-f14-status-effect-trace.md) identifies a signed-word attack-record writer, encounter reset, and a client-local attack catalog. The browser has shared counter replacement/tick/cleanup helpers, but no supported solo action applies an effect yet. A bounded RetDec/assembly trace maps 17 nonzero client-local attack records to counter values; these are attack names, not effect names. Native effect names and complete application/expiration behavior remain unresolved.

## Objective and scope

Implement supported effects with explicit application, ticking, expiration and cleanup, keeping their native identity separate from guessed RPG labels.

## Dependencies and unresolved decisions

- Requires F05's scheduling/tick contract and F04 counter widths.
- Recover names, sources, durations, stacking/reapplication, immunities and resets; see follow-ups [#238](https://github.com/willjasen/quest-rpg/issues/238) and [#239](https://github.com/willjasen/quest-rpg/issues/239). F13 consumes the effect model but is not a prerequisite to recover it.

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
