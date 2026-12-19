# F07 transaction completion and reconciliation

## Objective and initial state

Work on [issue #85](https://github.com/willjasen/quest-rpg/issues/85): establish when an Armory purchase or sale completes, how inventory and gold reconcile, and what can safely be implemented. Read the [building-service recovery](2026-12-19-building-services-recovery.md) and the still-open [Armory decompilation PR #52](https://github.com/willjasen/quest-rpg/pull/52), especially its new `runbooks/2026-12-19-f07-armory-decompilation.md`. The browser has an informational Armory panel; the local server implements no shop transaction handler. F06 inventory and F04 numeric contracts remain open.

## Evidence and limits

The PR #52 runbook reports bounded, read-only decompilation of the exact-SHA Beta 4.4.1 client. It is upstream work in an open PR, not independently repeated in this task. The relevant routines and limits are:

| Stage | Reported routine / command | Established behavior | Missing link |
| --- | --- | --- | --- |
| Stock/detail | `0x4AE6E0` / `store`; `0x49CBA0` / `30` | Server-supplied categories and a selected Cost field | Authoritative catalog, stock count and price lifetime |
| Purchase | `0x4B0CD0` / `18`, `19`, `20` | Client confirms, debits wallet optimistically, sends category/name/quantity | Request ID, server acceptance/rejection, refund and backpack insertion |
| Sale quote | `0x498510`, `0x497FB0`, `0x498260` / `31`, `36`, `37` | Bare quote request after local eligibility prompts; related control disabled | Quote identity, expiry, stock ownership and control re-enable |
| Sale accept | Dispatcher `31`, `36`, `37` | Displays offered amount; Yes sends `<command>:1` | Server commit, rejection, wallet credit and item removal |
| State refresh | `76`, `travelbag`, `load_backpack` | Replaces wallet, character or five displayed backpack records | Transaction correlation and update order |
| Nearby message | `110` | Displays a purchase completion/failure message | No proven connection to NPC Armory purchases |

The five-record backpack loader is a display/loading observation, not a universal capacity rule. Sale quote and acceptance packets contain no item ID or quantity; an implementation must not infer those fields. The quote controls' re-enable path and any duplicate/replay handling were not recovered. No inspected branch establishes an atomic transaction or a compensation protocol. These are bounded negative findings, not proof that the native server lacks those behaviors.

The current local server's `world_reply` supplies an empty `load_backpack` response for `lbp`; no `open_store`, buy or sale handler was found in `scripts/quest_registration_server.py`. `web/app.js` only catalogs the Armory entrance and opens its information panel. These source checks establish the current project boundary, not native behavior.

## Supported implementation contract once dependencies are resolved

For solo play, an explicit, versioned item identity and provenance-backed stock/price record must first exist. The F06 inventory schema must state quantity, equipment slot and capacity rules; F04 must fix money arithmetic and bounds. An operation then validates item, quantity, stock, ownership, capacity and total *before* mutation. Gold, inventory and stock changes commit as one durable state transition with a stable transaction ID. Reusing an ID returns its recorded outcome without another mutation; rejection records a reason and leaves all balances unchanged. Save/load persists the committed snapshot and processed IDs together so loading cannot replay a request. This is a proposed local contract, not recovered native protocol.

Connected mode must keep a request pending until an authoritative server result or correlated state snapshot is established. An optimistic client debit, `110` text, or an uncorrelated `76`/`travelbag`/`load_backpack` refresh cannot mark completion. Quote acceptance requires a server-backed identity/lifetime or remains disabled. On failure or disconnect, the UI must report unknown/pending rather than claiming a local sale or purchase.

## Actions, verification and final state

- Reviewed issue #85, F06/F07 plans, the open PR #52 evidence and current browser/server source. No Quest app was launched and no network probe was sent.
- Kept trading gated. The evidence cannot justify native pricing, atomic mutation, rollback, duplicate handling, quote lifetime or capacity semantics; no transaction implementation was made.
- Documentation and Git whitespace were checked for this branch. No tests are needed for this documentation-only recovery boundary.

Remaining work: recover or supply an approved offline catalog, finish F06/F04, trace authoritative purchase/sale outcomes and quote control behavior, then implement and test the atomic solo contract with F16 persistence. Link this record to parent #26 and the F07 plan.
