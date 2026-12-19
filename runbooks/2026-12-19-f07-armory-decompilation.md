# F07 Armory transaction decompilation

## Objective and initial state

Determine what the Beta 4.4.1 client establishes about Armory stock, item details, purchases and sales before implementing F07. The earlier [building-services recovery](2026-12-19-building-services-recovery.md) identified the Armory entry, `open_store`, and stock loader, but not transaction details.

## Decompilation evidence

A bounded Ghidra pass on the exact-SHA client was reported from the `Begin browser-native Quest client` session. It used `-process client.exe -noanalysis -readOnly` for six targets; pseudocode and reference reports were emitted. The full executable SHA and reports are not present in this worktree, so conclusions below reflect that bounded report and are not an independent full-binary review.

- Armory entry `0x4AC0F0` sends `open_store` through outbound helper `0x478FA0`. Stock loader `0x4AE6E0` splits supplied colon-delimited data into ten category controls: armor, bows, staves, swordsaxes, bluntweapons, claws, daggers, spears, thrownweapons and potions. This is supplied stock text, not a fixed catalog or numeric item-ID table.
- Item detail parser `0x49CBA0` reads Power, Type, Class, Durability, Quickness, Weight, Defmod, Hpmod, Mpmod, Strmod and Cost. Cost is converted to I4 and assigned as the selected unit cost at main-form `+0xC8`; selected item name is at `+0xC0`. This does not establish a fixed price source or sale value.
- Purchase handler `0x4B0CD0` reads a signed-16-bit quantity, applies a recovered capacity check and compares quantity times unit cost with the Currency wallet. It asks for client-side confirmation, then locally subtracts the total from the wallet before sending `<type>:<category>:<item-name>:<quantity>` through `0x478FA0`. Types are `20` for armor, `19` for the eight weapon categories and `18` for potions. This is an optimistic client-side debit, not proof of server acceptance, exactly-once processing or rollback.
- `playeritem_info_parse` `0x49C1D0` reads descriptive item fields but has no recovered Cost field or wallet/bag mutation. Its leading numeric gate and following string meaning remain unresolved.
- `QuantityAvailable` `0x49BBB0` and `QuantityUnavailable` `0x49BCE0` toggle quantity-control availability; they do not transact or reserve stock. Store-close handler `0x4AFB60` clears the category lists and detail UI; it is not a sale handler. `0x4AFAB0` is a control activation bridge, not a recovered transaction.

No sale handler, authoritative purchase acknowledgement/rejection/rollback callback, stock quantity source or fixed catalog was identified in this bounded pass. This is not evidence that such code does not exist. See the [earlier service findings](2026-12-19-building-services-recovery.md) for entry and loader context.

## Implementation boundary

Keep the browser Armory informational and trading unsupported until a provenance-backed stock/price source and the remaining transaction semantics are recovered, or the user explicitly approves an offline adaptation. Do not infer sale proceeds, server success from UI helpers, or exactly-once behavior from the outbound purchase request.

## Final state and remaining work

The native client’s purchase request and local pre-send checks are better understood, but Issue #26 is not implemented. Remaining recovery includes authoritative item/stock data, sale behavior and payload, inventory mutation, response and rollback flow, full quantity/capacity semantics, and numeric edge cases. No client or repository source was modified during the reported decompilation pass.
