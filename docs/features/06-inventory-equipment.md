# F06: Inventory and equipment

**Status:** Informational backpack view only; no usable inventory/equipment model. [Roadmap](../README.md).

## Existing behavior and evidence

[Attack recovery](../../runbooks/2026-12-19-quest-attack-recovery.md) identifies equipment attack aggregation and weapon power. [Enemy-turn recovery](../../runbooks/2026-12-19-quest-enemy-turn-recovery.md) identifies armor/equipment mitigation. Individual equipment-field meanings remain incomplete; solo contributes zero equipment power.

[Issue #110's client recovery](../../runbooks/2026-12-19-issue-110-equipment-recovery.md) traces seven equip-slot checks, chest occupancy checks, attack/defense aggregates and the local HP/MP update order in unequip handlers. These are static client findings, not proof of server acceptance or intended field semantics. Remaining client-side record semantics and formulas are tracked in [#144](https://github.com/willjasen/quest-rpg/issues/144); the original server is inactive, so [authoritative outcome and rollback evidence](https://github.com/willjasen/quest-rpg/issues/143) remains a separate blocker.

The direct [issue #109 inventory recovery](../../runbooks/2026-12-19-issue-109-inventory-recovery.md) cross-checks the archived client's backpack loader in Ghidra and RetDec. It confirms five loaded records with a 36-byte stride, three string fields and eight Int16 conversions per record; it does not recover stable item IDs, field meanings, quantity/stacking rules, or per-item mutations. The five-record snapshot is not evidence of a universal capacity or an atomic add/remove contract. Backpack identity and capacity remain tracked in [#108](https://github.com/willjasen/quest-rpg/issues/108); no actionable inventory behavior is justified yet.

The informational view added by this branch displays five positions from the hash-verified archived Beta 4.4.1 client, not five known items or a proven universal capacity. Item actions and equipment stats remain unavailable.

## Objective and scope

Implement item definitions, carried quantities, equipment slots and their stat effects as a foundation for trading, mining and weapon combat.

## Dependencies and unresolved decisions

- Requires F03's character schema and F04's numeric/money contracts.
- Recover item IDs/classes, slot compatibility, capacity/stacking, equip/unequip restrictions and stat-field meanings. Do not assign meanings from aggregate offsets alone.
- The traced equip helper checks recognized occupied slots but shows no class/race validation; server-side rules are unknown. Unequip changes local HP/MP before its request, while authoritative outcomes, rollback and complete stat recomputation remain unresolved.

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
