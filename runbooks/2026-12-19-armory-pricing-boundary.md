# Armory pricing and proceeds boundary

## Objective and initial state

Investigate [issue #83](https://github.com/willjasen/quest-rpg/issues/83): identify purchase-price provenance, sale proceeds, eligibility and the numeric transaction contract. The browser Armory is informational. The earlier [service recovery](2026-12-19-building-services-recovery.md) found a server-supplied stock loader. [PR #52](https://github.com/willjasen/quest-rpg/pull/52) documents bounded client decompilation and is still open; its F07 recovery record is the evidence for the client routines below, not a new decompilation in this task.

## Actions and findings

- Inspected current F07/F04 plans, service recovery, the PR #52 diff, and available project source. The Ghidra project, decompiled reports and extracted client were not available in this worktree; no native behavior is newly claimed here.
- `item_info_parse` at `0x49CBA0` converts the received `Cost` field to I4 and stores it at main-form `+0xC8`. `0x4B0CD0` reads a signed Int16 quantity, checks funds against quantity times selected cost, and debits the local Currency wallet before sending the purchase request. Thus the client receives a unit price; it does not derive one from a local catalog. The server-side source and whether this field is authoritative are unverified. The pre-send debit does not establish successful purchase or rollback.
- `open_store` asks the server for stock. Its ten category strings are supplied data. Neither the repository nor the bounded client findings include a provenance-backed item-to-price catalog or stock quantities. Item identity, class eligibility and price modifiers cannot be inferred from category or display text.
- Weapon, armor and flask initiators send bare `31`, `36` and `37` after checking for a present item name and rejecting names containing `Rare`. The server response supplies the displayed offer; a second confirmation sends `31:1`, `36:1` or `37:1`. No local proceeds formula was found in the inspected routines. Because the requests contain no item ID, quantity or price, quote correlation, expiry, replacement and final settlement require server-side code or observed, controlled protocol evidence. The client's literal-name checks alone do not establish complete sale eligibility or location policy.

## Numeric contract and implementation gate

The recovered client uses a signed Int16 purchase quantity, I4 selected cost, and a VB6 Currency wallet. Currency stores signed 64-bit fixed-point units at 1/10,000. This defines a storage representation, **not** a fully verified transaction algorithm. The conversion and multiplication sites still need bounded instruction/runtime tracing for negative and zero quantities, I4 conversion rounding, intermediate width, overflow/error paths, and Currency rounding at ties. A browser implementation must reject any amount outside an explicitly recovered range or without a proven exact fixed-point conversion; JavaScript floating-point totals cannot silently stand in for Currency. Sale offer parsing and wallet credit need the same trace. No prices, sale fraction, quantity limits or rounding rule are invented here.

Until an authoritative source supplies supported stock and buy prices, plus quoted sale proceeds and response semantics, unknown items/classes/prices and invalid amounts remain non-actionable. This blocks the purchase/sale acceptance criteria in #83 and F07. An explicitly approved offline adaptation could provide a separate catalog and contract, but none is approved in this task. Link these findings to [#26](https://github.com/willjasen/quest-rpg/issues/26) and the F07 recovery record when continuing transaction work.

## Verification and final state

Compared the current checkout with PR #52 and confirmed no pricing implementation exists in `web/app.js`. Documentation only; `git diff --check` passed. No Quest client was run, no protocol traffic was generated and no price or settlement behavior was verified. Remaining work is to obtain the server-side store/quote source or a controlled quote capture, recover numeric edge behavior from the client/runtime, and then implement only supported transactions.
