# F07: Armory stock, buying and selling

**Status:** Informational panel only; transaction/data recovery needed. [Roadmap](../README.md).

## Existing behavior and evidence

[Service recovery](../../runbooks/2026-12-19-building-services-recovery.md) resolves Armory `0x4AC0F0`, its `open_store` request and stock loader `0x4AE6E0`. The loader distributes supplied category data; it is not a fixed-price catalog recovered from the executable.

[Catalog source recovery](../../runbooks/2026-12-19-armory-catalog-source.md) found no validated native-compatible solo stock source. No item row is actionable: an F06 stable item ID, provenance, class, category, quantity semantics, price and eligibility must be independently established before a transaction is enabled. The ten display categories do not establish ten item classes. Stock depletion and restocking are unknown. An offline adaptation requires explicit approval.

## Objective and scope

Make the Armory usable in solo through documented local stock and transaction rules, with inventory and gold changes applied together.

## Dependencies and unresolved decisions

- Requires F06 inventory operations and its F04 money contract.
- Recover supplied stock format, item identity, prices, quantity limits, buy/sell handlers and confirmations. If server-owned rules/data are unavailable, obtain an explicitly approved offline adaptation or leave transactions unsupported.

## Implementation plan

1. Trace category/stock parsing and purchase/sale event handlers through outbound requests and confirmation callbacks.
2. Define a local stock source with provenance and supported transaction schema; do not treat display text as an authoritative price.
3. Replace the panel with stock/category, quantity, affordability and inventory controls. Validate the whole operation before changing either gold or items.
4. Commit each transaction once, surface rejection reasons, and expose persistence hooks to F16. Keep connected authoritative transactions separate through F19.

## Acceptance criteria

- Purchases charge the documented price and add the correct quantity exactly once.
- Sales remove owned items and credit documented proceeds together; insufficient funds/stock/items cause no partial mutation.
- Unknown prices or unsupported item classes cannot be purchased.
- Solo transactions require no Quest server and are clearly distinguished from native server approval.
