# F07 Armory transaction decompilation

## Objective and initial state

Determine what the Beta 4.4.1 client establishes about Armory stock, item details, purchases and sales before implementing F07. The earlier [building-services recovery](2026-12-19-building-services-recovery.md) identified the Armory entry, `open_store`, and stock loader, but not transaction details.

## Decompilation evidence

A bounded Ghidra pass on the client was reported from the `Begin browser-native Quest client` session. The reported executable SHA-256 is `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. It used `-process client.exe -noanalysis -readOnly` for six initial targets, followed by inbound-dispatch and direct-edge passes. Reports remain private in that session's `files/quest-decompilation/armory-dispatch` and `armory-dispatch-edges` directories. Conclusions below reflect those bounded reports, not an independent full-binary review.

- Armory entry `0x4AC0F0` sends `open_store` through outbound helper `0x478FA0`. Stock loader `0x4AE6E0` splits supplied colon-delimited data into ten category controls: armor, bows, staves, swordsaxes, bluntweapons, claws, daggers, spears, thrownweapons and potions. This is supplied stock text, not a fixed catalog or numeric item-ID table.
- Item detail parser `0x49CBA0` reads Power, Type, Class, Durability, Quickness, Weight, Defmod, Hpmod, Mpmod, Strmod and Cost. Cost is converted to I4 and assigned as the selected unit cost at main-form `+0xC8`; selected item name is at `+0xC0`. This does not establish a fixed price source or sale value.
- Purchase handler `0x4B0CD0` reads a signed-16-bit quantity, applies a recovered capacity check and compares quantity times unit cost with the Currency wallet. It asks for client-side confirmation, then locally subtracts the total from the wallet before sending `<type>:<category>:<item-name>:<quantity>` through `0x478FA0`. Types are `20` for armor, `19` for the eight weapon categories and `18` for potions. This is an optimistic client-side debit, not proof of server acceptance, exactly-once processing or rollback.
- `playeritem_info_parse` `0x49C1D0` reads descriptive item fields but has no recovered Cost field or wallet/bag mutation. Its leading numeric gate and following string meaning remain unresolved.
- `QuantityAvailable` `0x49BBB0` and `QuantityUnavailable` `0x49BCE0` toggle quantity-control availability; they do not transact or reserve stock. Store-close handler `0x4AFB60` clears the category lists and detail UI; it is not a sale handler. `0x4AFAB0` is a control activation bridge, not a recovered transaction.

## Inbound dispatch and sale-confirmation pass

Ten follow-up decompilations completed. Dispatcher `0x46C3C0` and main event `0x49D710` timed out after 120 seconds; their existing-instruction assembly and reference reports were retained instead of retrying whole-function decompilation.

- Inbound routine `0x4E3C20` obtains a string through COM, calls `0x46C300`, then directly calls dispatcher `0x46C3C0` at `0x4E3D40`. Exact COM/event naming remains unverified. Dispatcher command `store` calls main slot `0x7A0` -> `load_store`; `30` calls slot `0x780` -> `item_info_parse`; `103` calls slot `0x77C` -> `playeritem_info_parse`. These indirect targets are checked against VB6 method metadata.
- Command `110` displays failure for body `0` or `Purchase Complete!` for body `1`, without wallet refund or inventory writes in the inspected branch. Adjacent commands `111` and `124` target player-store functions. No correlation to Armory purchase requests `18`/`19`/`20` is established; do not treat this message as their acknowledgement.
- Command `76` assigns the received Currency wallet at `0x4700CD`/`0x4700DE`. `travelbag` calls `0x485800`, which calls character-record parsing and refreshes state. These are general replacements, not proven shop-specific deltas or refunds.
- `load_backpack` calls `0x485BB0`. The decompiled routine replaces five records at indices 1 through 5 with stride `0x24`, consuming three BSTR and eight Int16 fields per record, then marks state and calls `0x4863E0`. Individual field meanings remain unresolved; this does not prove per-purchase insertion or a universal five-slot inventory capacity.
- Inbound `31`, `36` and `37` prompt to sell the weapon, armor and flask respectively for a received amount. Only MsgBox result 6/Yes sends `31:1`, `36:1` or `37:1` through `0x478FA0`; declining does not send those acceptance packets. The inspected branches neither credit the wallet nor remove inventory. Their initiating action, price calculation, Armory affiliation and subsequent outcomes remain unresolved. They contain no arbitrary item ID or quantity.
- Adjacent handlers `0x4B15C0`, `0x4B1C90` and `0x4B1F00` are duel/preferences or UI-refresh paths, not sale handlers. The main event wallet write near `/wiregold` is not established shop rollback.

No purchase-specific acknowledgement/rejection/rollback, authoritative stock source or fixed catalog was established. The recovered sale prompts are not a complete sale transaction. These scope-limited negative results do not prove missing code is absent. See the [earlier service findings](2026-12-19-building-services-recovery.md) for entry and loader context.

## Sale-quote initiation pass

Exact literal references identified three complete 608-byte initiators, which decompiled successfully without retrying the large dispatcher. Private reports are under the source session's `files/quest-decompilation/armory-sale-literals`, `armory-sale-handlers` and `armory-sale-ui`.

| Item | Initiator | Main-form private slot | Item-name global | Request | Send call |
| --- | --- | --- | --- | --- | --- |
| Weapon | `0x498510` | `0x8B0` | `0x4EF484` | `31` | `0x498759` |
| Armor | `0x497FB0` | `0x8A8` | `0x4EF43C` | `36` | `0x4981F9` |
| Flask | `0x498260` | `0x8AC` | `0x4EF460` | `37` | `0x4984A9` |

Each compares its item-name global to literal `0`, rejecting the no-item case; rejects names containing literal `Rare`; then prompts `Request Quote?` and proceeds only on Yes. The exact InStr case-sensitivity convention is unresolved. After Yes it disables the associated control (getters `0x64C`, `0x648`, `0x644` respectively) and sends the bare command through `0x478FA0`. No item name, ID, quantity or price is appended. Declining returns before disabling or sending. None of these complete handlers credits the wallet or removes an item.

The separately recovered incoming `31`/`36`/`37` branches supply the displayed offer amount and require another Yes before acceptance. This is evidence consistent with quote/accept stages, not proof of quote identity, lifetime, server pricing or exactly-once completion. Prompts refer to the store owner, but the initiators do not check the location global or compare to `Armory`; UI/server location restrictions remain unresolved.

The additional complete `0x4863E0` decompilation establishes only a five-record backpack picture renderer. It reads record names/types, blanks empty/`0` records, and updates a picture-control collection. Known callers include travelbag/backpack loading, Travel_Bag_Setup and UpdateScreenStats. It neither inserts items, mutates the wallet nor re-enables quote controls.

## Final bounded source and completion check

The source session reverified the installed client SHA above, inventoried 188 installed files, and inspected bounded public help/readme/version-history material. No separately identifiable item/catalog/database file or authoritative price table was found. Settings and backups were not read. These results do not exclude embedded data or another native path.

On the recovered path, `store` supplies category/item strings and `30` supplies the item Cost field. Sale-offer bodies supply displayed quote amounts. Server-supplied stock/prices are demonstrated; exclusively server-side storage or calculation is not.

Positive-control searches found the known quote-control disables at getters `0x644`/`0x648`/`0x64C`, but no additional direct references in the bounded known routines and exported dispatcher/event assembly. Complete decompilations of UpdateScreenStats `0x4C3420`, startup stats `0x4C4D20`, and two capped direct callees `0x486B70`/`0x489A30` found display/helper behavior, not quote-control release or transaction completion. Private reports are in `armory-completion` and `armory-completion-items`. This is a bounded negative result, not proof no callback exists.

Concrete source requirements and tracking:

- [Catalog and stock source #84](https://github.com/willjasen/quest-rpg/issues/84): matching original server source/data or complete archived `store` and `30` payloads covering supported items/categories.
- [Pricing and sale proceeds #83](https://github.com/willjasen/quest-rpg/issues/83): matching NPC sale rules/data or provenance-backed quotes with item identity/state; supplied amounts alone do not recover a formula.
- [Completion and reconciliation #85](https://github.com/willjasen/quest-rpg/issues/85): matching server handlers or complete purchase/sale traces with resulting wallet/equipment/backpack updates and rejection/cancellation behavior. Exact control release additionally needs original form/source metadata or an identified callback.

All three issues link to parent [#26](https://github.com/willjasen/quest-rpg/issues/26). The bounded passes are complete; no further whole-program search, client execution or network probing was performed.

## Implementation boundary

Keep the browser Armory informational and trading unsupported until a provenance-backed stock/price source and the remaining transaction semantics are recovered, or the user explicitly approves an offline adaptation. Do not infer sale proceeds, server success from UI helpers, or exactly-once behavior from the outbound purchase request.

## Preserving reusable recovery tools

Saved the supporting session's reusable Java exporters on the dedicated F07 branch as `scripts/ghidra/QuestArmoryFollowup.java`, `QuestArmoryDispatch.java` and `QuestSaleLiteralRefs.java`. Generated decompilation/assembly reports, installed assets, configuration and paused Rust/WASM work were not copied.

Dispatch now requires an explicit `core`, `edges`, `sales`, `sale-ui`, `completion` or `completion-items` selector; missing/unknown selectors fail before output creation. The old full dispatcher/main-event default is removed because those large decompilations timed out. Both function exporters retain exact-SHA and new-output-directory checks and now apply an 8,192-byte body cap to every target. The `0x486B70` label is corrected to neutral `numeric_progress_ui_486b70`.

Dependencies, inputs, output formats, selectors and safe headless invocations are documented in [scripts/README.md](../scripts/README.md#bounded-armory-recovery-exporters). Always process the already-analyzed client with `-noanalysis -readOnly`, direct exports to a new private directory outside Git, and inspect completion/error summaries. Validation of the preserved scripts is pending in the supporting Ghidra session; do not equate earlier exporter results with validation of these saved revisions.

## Final state and remaining work

The native client's purchase request, inbound stock/detail dispatch, general state replacement, sale-quote initiation and sale-acceptance packets are better understood, but Issue #26 is not implemented. Remaining priority is locating a provenance-backed catalog and establishing purchase/sale completion or control re-enabling. Authoritative prices, inventory-field meanings, complete sale outcomes, quantity/capacity policies, rollback and numeric edge cases remain unresolved. No client or repository source was modified during the reported decompilation passes.
