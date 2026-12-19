# F12: Weapon techniques and ranged combat

**Status:** Unarmed subset exists; weapon/ranged behavior unimplemented. [Roadmap](../README.md).

## Existing behavior and evidence

[Attack recovery](../../runbooks/2026-12-19-quest-attack-recovery.md) establishes distinct Unarmed/weapon formulas, two floor stages, sequential 1.5x/2x skill checks and the observed Throw/Slash control-check discrepancy. A separate ranged handler and one-shot defensive flag remain incomplete.

## Objective and scope

Implement supported equipment-backed techniques and ranged actions without changing the recovered Unarmed path or inventing ammunition/control rules.

## Dependencies and unresolved decisions

- Requires F06 equipment, F11 skill callbacks, F05 turn ownership and F04 numeric/RNG contracts.
- Recover weapon classification, ranged eligibility/cost/ammunition, the separate handler and one-shot flag lifecycle.

## Implementation plan

1. Trace technique selection and ranged/control handlers through inventory and battle state; document supported classes and unavailable actions.
2. Add technique dispatch using the documented power, HP scaling, floor/minimum/control-check order.
3. Apply sequential critical rolls and immediate skill callbacks; preserve the observed Throw/Slash discrepancy unless a separately approved compatibility change is requested.
4. Integrate ranged consumption and one-shot defense behavior with atomic inventory/action updates and visible misses/rejections.

## Acceptance criteria

- No-equipment Unarmed results retain the existing supported behavior.
- Weapon damage uses verified item stats and native calculation order.
- Critical multipliers override rather than incorrectly stack; misses and skill awards consume RNG in documented order.
- Ranged resource use and one-shot flags occur/reset exactly once and cannot leak into unrelated battles.
