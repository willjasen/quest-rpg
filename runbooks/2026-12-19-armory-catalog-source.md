# Armory catalog source recovery (#84)

## Objective and initial state

Find an authoritative Armory stock source and a safe item schema for solo play. This continues [building service recovery](2026-12-19-building-services-recovery.md). F06 inventory identity and operations remain unresolved in [#24](https://github.com/willjasen/quest-rpg/issues/24); the Armory panel has no transactions.

## Evidence and actions

- Read the service recovery, F06/F07 plans, command map, and archived installer inventory. The installer lists a client and artwork but no identified stock database. Its `client.exe` entry did not decompress through the current NSIS extractor, so that inventory is incomplete evidence, not proof that no data exists.
- Checked the installed Beta 4.4.1 `client.exe` against SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`; bounded `objdump` confirms code at stock loader `0x4AE6E0`. Earlier Ghidra recovery identified Armory entry `0x4AC0F0` sending `open_store`, and inbound `store` dispatch to the loader. The loader divides server-supplied colon-delimited text among ten UI categories. That evidence establishes presentation, not item identity or a fixed local source.
- Reviewed the current solo/server implementation and protocol map. The local server supplies an empty backpack; no verified Armory catalog, stock provider, or pricing source is present. Archived forum mechanics concern later versions and player observations, so they do not constitute Beta 4.4.1 stock records.

## Validated boundary and schema gate

No actionable item rows are validated. A future stock record must be bound to an F06 stable item ID with provenance, item class and category, supported quantity semantics, and any transaction price and eligibility explicitly sourced. A display label alone is never an ID. Unknown ID, class, category, quantity, price or eligibility makes a record display-only and blocks buying and selling. Store payload text may be retained as observation with its origin and version, but cannot be promoted to catalog data merely because the client renders it.

The ten category controls are a UI partition, not proof of ten item classes. Neither stock quantities, depletion, restocking nor per-character limits are established. The item selection/detail request flow and confirmation callbacks still need native routine decompilation and assembly checks; the bounded loader inspection and earlier service export do not resolve them.

## Verification, final state and next work

Verified the installed binary hash and bounded loader address, and checked the repository for an existing stock source. No protocol response was sent and no Quest app was started. This task documents a **blocker**: a native-compatible solo stock source cannot currently be identified. Keep Armory stock and transactions unavailable. Before any offline adaptation, obtain explicit user approval and specify its provenance and differences from native behavior. Continue native handler tracing and F06 identity recovery; link results to [#26](https://github.com/willjasen/quest-rpg/issues/26).
