# F13: Spells and MP-backed actions

**Status:** MP display exists; spell gameplay absent. [Roadmap](../README.md).

## Existing behavior and evidence

The [current solo subset](../../runbooks/2026-12-19-solo-recovered-rules.md) excludes spells. The native spell module and intelligence-related candidates are leads, not a complete spell specification. Witch appearance selection is not evidence for selling spells.

## Objective and scope

Implement only recovered spell definitions, availability, costs, targets and outcomes, including their turn and effect lifecycle.

## Dependencies and unresolved decisions

- Requires F03 MP/INT/character data, F05 scheduling and F04 arithmetic; status-bearing spells also require F14's effect contract.
- Recover spell IDs, acquisition/eligibility, MP costs, formulas, failure behavior and any consumable/server dependencies.

## Implementation plan

1. Trace the native spell module, action selectors and target/outcome callbacks; catalog evidence per spell rather than extrapolating from names.
2. Add supported spell records and explicit target/cost validation, leaving unresolved spells disabled.
3. Implement cast/resolve transitions and MP/item updates at the documented boundary; use F14 for named effects rather than duplicate counters.
4. Integrate feedback, turn ownership and saves for acquired spell state. Mark approved offline substitutions separately from recovered rules.

## Acceptance criteria

- An unavailable spell or invalid target cannot spend MP or silently resolve.
- Successful and failed casts follow documented cost, turn and RNG behavior.
- Damage/healing/effects derive from verified rules, not generic RPG assumptions.
- Casting cannot bypass pending turns, defeat or resource validation.
