# F07 native Armory category panel

## Objective and initial state

Resume [#26](https://github.com/willjasen/quest-rpg/issues/26), sync its dedicated branch with main, and implement only behavior supported by native decompilation. Read the updated `AGENTS.md`, [prior F07 recovery](2026-12-19-f07-armory-decompilation.md), [pricing boundary](2026-12-19-armory-pricing-boundary.md), and [location transitions](2026-12-19-f02-location-transitions.md).

The browser had only a generic Armory description. Full trading remains blocked by catalog, pricing and transaction-completion evidence. The earlier supporting session's interrupted exporter validation was incomplete.

## Actions and problems

- Fetched `origin/main` and merged it into `willjasen-fix-issue-26` without rewriting history. Resolved README, F07 plan and runbook-index conflicts by retaining main's solo-only/SEO/coordinate/instruction updates and this branch's native recovery findings.
- Main advanced concurrently with F05 scheduling work. Merged that update after committing the Armory subset, verified main ancestry, and reran the same three location/Armory cases successfully.
- Directly ran the preserved exporters against the existing analyzed client through Ghidra 12.2 with `-process client.exe -noanalysis -readOnly`; all new outputs went to this session's private files directory, not Git.
- Completed six Followup targets, three sale initiators and two completion-item callbacks. Added the bounded Dispatch `stock` selector and completed Armory entry `0x4AC0F0` (1,084 bytes) and stock loader `0x4AE6E0` (4,982 bytes). All thirteen function results reported completion without errors.
- Independently checked the resulting literal report for `open_store` and all ten categories, including the previously misleading resource-pointer labels. The loader decompilation confirms supplied stock is distributed into indexed category controls. This is category/loader evidence, not a local item or price catalog.
- Literal discovery completed. Missing and unknown Dispatch selectors raised the expected argument errors without creating output directories. The full dispatcher/main-event routines were not retried.
- Implemented an Armory-only category selector with the recovered category keys, explicit unavailable-stock status, and disabled quantity/buy/sell controls. No items, prices, stock quantities, inventory operations or optimistic debits are invented.
- Preserved location guards, reset category selection when reopening the Armory, and hid the Armory section for other destinations. Browser presentation is not a recovered native layout.

## Reproduction and verification

The generic safe Ghidra invocation is documented in [scripts/README.md](../scripts/README.md#bounded-armory-recovery-exporters). Use `stock`, `sales` or other explicit small selectors with fresh private output directories. Completion summaries, not the headless exit code alone, establish the result; expected selector errors can occur with a zero process exit code.

The default Python lacked Playwright. Created the ignored `.venv`, installed `requirements-playwright.txt`, and installed Chromium headless tooling. Ran:

```sh
.venv/bin/python -m unittest \
  web.tests.test_movement_playwright.SoloMovementTests.test_armory_categories_keep_unrecovered_trading_unavailable \
  web.tests.test_movement_playwright.SoloMovementTests.test_verified_entrance_pauses_play_and_returns_to_entrance \
  web.tests.test_movement_playwright.SoloMovementTests.test_unresolved_entrance_requires_manual_action_and_escape_returns -v
```

All three passed before and after the final main sync. The Armory case verifies ten category keys, changing categories, unavailable controls, unchanged character stats, paused encounters/movement, return and reopening, and hiding the panel on Mining entry. Synthetic assets and an ephemeral loopback server are used; no original Quest app or game server is executed. Git whitespace checks passed. These direct completed runs supersede the earlier interrupted exporter-validation status; the supporting session itself remains stopped.

## Final state and remaining work

Main is synced, preserved exporters have direct validation, and the browser exposes the decompilation-backed category subset. This is not complete trading and does not satisfy the full purchase/sale acceptance criteria. [Catalog #84](https://github.com/willjasen/quest-rpg/issues/84), [pricing #83](https://github.com/willjasen/quest-rpg/issues/83), and [completion #85](https://github.com/willjasen/quest-rpg/issues/85) remain open; no offline adaptation is approved. Generated decompilation reports and installed assets remain private.
