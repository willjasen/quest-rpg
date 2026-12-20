# F11: Skill counters, increases and training

**Status:** Solo Dodge and Parry progression is implemented for recovered defensive awards; weapon critical integration and native skill initialization remain open. [Roadmap](../README.md).

## Existing behavior and evidence

[F11 recovery](../../runbooks/2026-12-19-f11-skill-progression.md) cross-checks the hash-verified Beta 4.4.1 client with RetDec and native instructions. Progress handler `0x487080` adds points to a per-skill counter, compares it with `(skill + 3) ** 2 * (skill + 2)` from `0x487050`, and calls `0x487BB0` once when the counter meets the threshold. The bounded handlers do not reset that counter after an increase; it is cumulative. Increases add 0.2 and are rounded to one decimal. The known solo defensive award paths are a 5-point Dodge and Parry award on the one-shot miss, plus a level-derived award on successful Dodge or Parry. They still run in native order, so an earlier update can affect a later comparison in the same enemy action.

The browser stores and displays the supported Unarmed, Dodge and Parry values/counters. Its existing initial values (Unarmed 1, Dodge 0, Parry 0) remain provisional F03 fixtures, not native starter values. Native skill fields arrive through character data; starter values and complete server persistence are unresolved in [F03](https://github.com/willjasen/quest-rpg/issues/25) and [F16](https://github.com/willjasen/quest-rpg/issues/32). Native Barracks handling opens the clan log, not a verified training service. Do not invent training actions or costs.

## Objective and scope

Apply only recovered skill updates to the supported solo actions and preserve those values/counters in the browser's existing save record.

## Dependencies and unresolved decisions

- Requires F03 character-skill values and F04 numeric/RNG behavior for broader fidelity.
- F12 owns weapon-critical integration and must keep sequential callbacks visible to subsequent comparisons ([#31](https://github.com/willjasen/quest-rpg/issues/31)).
- Native starter values, training handlers/costs, skill caps and the original persistence boundary are not established. F03/F16 already track the relevant data and save work; do not create duplicate rules from the browser fixture.

## Implementation plan

1. Keep the shared update operation bounded to recovered skill IDs and documented award points.
2. Extend the supported skill set only when its input value and action are available from a documented source.
3. Add training only after a real native handler, eligibility, cost and mutation order are recovered.

## Acceptance criteria

- Supported defensive awards update the correct cumulative counter once and increase the skill by 0.2 at each qualifying award.
- Fractional skill values are retained and displayed to one decimal; counters and values survive the current browser save/load path, including legacy v1 saves without counters.
- Defensive progress updates happen before later defensive comparisons in the same action.
- No fabricated passive gains, paid training, native starter values or cap rules are introduced.
