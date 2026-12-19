# F06: Inventory and equipment

**Status:** No usable inventory/equipment implementation. [Roadmap](../README.md).

## Existing behavior and evidence

[Attack recovery](../../runbooks/2026-12-19-quest-attack-recovery.md) identifies equipment attack aggregation and weapon power. [Enemy-turn recovery](../../runbooks/2026-12-19-quest-enemy-turn-recovery.md) identifies armor/equipment mitigation. Individual equipment-field meanings remain incomplete; solo contributes zero equipment power.

## Objective and scope

Implement item definitions, carried quantities, equipment slots and their stat effects as a foundation for trading, mining and weapon combat.

## Dependencies and unresolved decisions

- Requires F03's character schema and F04's numeric/money contracts.
- Recover item IDs/classes, slot compatibility, capacity/stacking, equip/unequip restrictions and stat-field meanings. Do not assign meanings from aggregate offsets alone.

## Implementation plan

1. Trace item/equipment record parsing and handlers, and identify authorized data sources for definitions.
2. Define stable item IDs, explicit quantities/slots and validated inventory operations; do not use display strings as item identity.
3. Implement atomic add/remove/equip/unequip transitions and derived combat stats in the browser, preserving current Unarmed behavior with no gear.
4. Expose an inventory view and snapshot contract for F07/F08/F12/F16. Keep unsupported items or effects visible and non-actionable.

## Acceptance criteria

- Quantities cannot become negative or duplicate through repeated actions.
- Equipment restrictions and stat contributions have documented provenance.
- Equipping/unequipping recomputes stats without cumulatively applying the same bonus.
- Unknown items never receive guessed prices, slots or combat effects.
