# F11: Skill counters, increases and training

**Status:** Skills fixed in solo; progression callbacks partially recovered. [Roadmap](../README.md).

## Existing behavior and evidence

[Attack recovery](../../runbooks/2026-12-19-quest-attack-recovery.md) identifies skill names, progress `0x487080`, threshold `0x487050` and increase `0x487BB0`. Critical callbacks may change the skill seen by the next roll. [Enemy-turn recovery](../../runbooks/2026-12-19-quest-enemy-turn-recovery.md) identifies Dodge/Parry awards. Complete counter/reset/notification semantics remain open.

## Objective and scope

Add initialized skill values/counters and their evidence-backed updates, including supported training actions only where their actual handlers are recovered.

## Dependencies and unresolved decisions

- Requires F03 starter skills and F04 fractional/integer conversion behavior.
- Recover thresholds, resets, caps, display rounding, action awards and persistence. Do not assume Barracks provides training.

## Implementation plan

1. Specify each supported skill's value/counter representation and every award/increase/reset boundary.
2. Implement a shared skill update operation used by attacks and defenses, preserving callback order and approximately 0.2 increases only with the documented rounding behavior.
3. Connect F12 critical checks and defensive awards; ensure a prior callback can affect a later comparison in the same action.
4. Display skill progress and expose snapshots to F16. Add explicit training controls only after their native action/cost rules are established.

## Acceptance criteria

- Awards update the correct counter exactly once and trigger documented increases/resets.
- Fractional skills retain the intended precision rather than being coerced to whole numbers.
- Two critical checks observe updates in native order, not a frozen skill snapshot.
- No fabricated passive gains, paid training or cap rules are introduced.
