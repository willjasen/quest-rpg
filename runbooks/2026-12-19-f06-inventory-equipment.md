# F06 inventory and equipment foundation

## Objective

Add a validated browser inventory/equipment contract and view for Issue #24 without inventing item IDs, classes, slots, stacking limits, prices or combat effects.

## Initial state

Solo combat used base attributes only. The Armory panel reported that inventory and trading were absent. No individual item or equipment record was recovered, although native evidence identified aggregate armor/equipment mitigation and an equipment attack helper.

## Actions

- Added an empty, explicitly supported item catalog and a versioned solo inventory snapshot.
- Added carried-item and equipped-item browser sections, with empty-state text.
- Added atomic add/remove/equip/unequip helpers that reject unknown items, invalid quantities and unequipped removal.
- Aggregated repeated item quantities by stable item ID and prevented negative quantities.
- Added derived attack/defense bonuses to recompute from equipped records instead of applying cumulative bonuses repeatedly.
- Preserved no-gear behavior: Unarmed combat and enemy defense remain unchanged with an empty catalog.
- Did not guess item capacity, stack rules, slot compatibility, prices or effects.

## Verification

Installed the repository Playwright environment and ran `.venv/bin/python -m unittest discover -s web/tests -v`: 9 browser tests passed, including the inventory snapshot and unknown-item atomic rejection guard.
Ran `python3 -m unittest discover -s scripts/tests`: 12 server tests passed.
Git whitespace validation passed.

## Final state

The browser exposes an inventory/equipment view and snapshot contract. The solo character starts with no items and no equipped gear. Supported item operations reject unknown records and do not mutate state on failure.

## Remaining work

Recover stable item records and classes, equipment slots, stacking/capacity and field meanings. Add only recovered item data, provenance and stat effects.
