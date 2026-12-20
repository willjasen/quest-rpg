# F07: Armory stock, buying and selling

**Status:** Decompilation-backed category panel implemented; purchases and sales remain unsupported pending stock and transaction recovery. [Roadmap](../README.md).

## Existing behavior and evidence

[Service recovery](../../runbooks/2026-12-19-building-services-recovery.md) resolves Armory `0x4AC0F0`, its `open_store` request and stock loader `0x4AE6E0`. The loader distributes supplied category data; it is not a fixed-price catalog recovered from the executable.

A bounded [transaction decompilation](../../runbooks/2026-12-19-f07-armory-decompilation.md) identifies ten stock categories, the item-detail `Cost` field, and a purchase request shaped as `<type>:<category>:<item-name>:<quantity>`. The client checks capacity and funds, prompts for confirmation, then debits its wallet before sending. This is optimistic local behavior; it does not establish server acceptance, rollback or exactly-once handling. A fixed catalog, authoritative stock quantities and sale flow remain unrecovered.

Follow-up dispatch recovery maps incoming `store`, `30` and `103` to the stock/item parsers and identifies general wallet/backpack replacement. Weapon/armor/flask sale initiators send bare `31`, `36` or `37` after a quote prompt, rejecting literal `0` item names and names containing `Rare`. Incoming offers supply the displayed amount and send `31:1`, `36:1` or `37:1` on a second Yes. Neither stage credits gold or removes gear. Price calculation, quote correlation, location restrictions and transaction outcomes remain unresolved. `110`'s `Purchase Complete!` message is not correlated to Armory purchases and must not be treated as their acknowledgement.

[Pricing boundary recovery](../../runbooks/2026-12-19-armory-pricing-boundary.md) identifies a received item `Cost` used for client-side purchase checking and a received sale offer used for the second sale confirmation. The authoritative store/quote source, settlement and exact numeric edge behavior remain unavailable. Unknown prices, classes and invalid amounts stay non-actionable; no guessed sell fraction is supported.

The [resumed native pass](../../runbooks/2026-12-19-f07-native-armory-panel.md) directly decompiled Armory entry and the stock loader with the preserved bounded exporter. The browser now displays their ten category keys, reports unavailable solo stock/prices, and keeps quantity/buy/sell disabled. No inventory or gold mutations occur. This implements the recovered category subset, not native UI layout or completed trading.

A separate bounded [RetDec cross-check](../../runbooks/2026-12-19-f07-retdec-cross-check.md) on the byte-verified installer client confirms the same Armory, stock, purchase and sale-quote routine regions. RetDec's VB6 pseudocode retains unresolved globals and COM/runtime semantics; it adds no catalog, pricing or transaction-completion evidence.

## Objective and scope

Make the Armory usable in solo through documented local stock and transaction rules, with inventory and gold changes applied together.

## Dependencies and unresolved decisions

- Requires F06 inventory operations and its F04 money contract.
- Recover an authoritative stock source, item/response semantics, quantity and capacity limits, sale handler/proceeds and confirmation/rollback flow. If server-owned rules/data are unavailable, obtain an explicitly approved offline adaptation or leave transactions unsupported.

Bounded recovery is complete without establishing a usable local catalog or correlated transaction completion. The recovered path demonstrably receives stock/prices; that does not prove all pricing is exclusively server-side. Track remaining work through [catalog/stock #84](https://github.com/willjasen/quest-rpg/issues/84), [pricing/proceeds #83](https://github.com/willjasen/quest-rpg/issues/83), and [completion/reconciliation #85](https://github.com/willjasen/quest-rpg/issues/85), all linked to parent #26. Matching server source/data or provenance-backed payloads/traces are required to resolve these gaps without an approved adaptation.

## Implementation plan

1. Correlate purchase/sale requests with state replacement, control re-enabling and outcomes. Purchase requests, incoming stock/detail dispatch, sale initiation and acceptance packets are recovered; full sale and authoritative completion are not.
2. Establish the stock source and transaction schema with provenance; do not treat display text or optimistic client wallet changes as authoritative server results.
3. Implement stock/category, quantity, affordability and inventory controls only for supported data. Validate the complete operation and server outcome before reporting a committed transaction.
4. Surface rejection/rollback behavior and expose persistence hooks to F16 once transaction semantics are established. Keep connected authoritative transactions separate through F19.

## Acceptance criteria

- Purchases charge the documented price and add the correct quantity exactly once.
- Sales remove owned items and credit documented proceeds together; insufficient funds/stock/items cause no partial mutation.
- Unknown prices or unsupported item classes cannot be purchased.
- Solo transactions require no Quest server and are clearly distinguished from native server approval.

The current native evidence does not meet these implementation criteria: a local pre-send wallet deduction does not prove purchase completion, and sale prompts/acceptance packets do not establish complete sale behavior.
