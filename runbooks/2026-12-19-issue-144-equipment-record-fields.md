# Issue #144 equipment record fields

## Objective and initial state

Resolve the remaining client-side field semantics and stat formulas for
[issue #144](https://github.com/willjasen/quest-rpg/issues/144), following
[#110](https://github.com/willjasen/quest-rpg/issues/110). The exact Beta
4.4.1 client is identified by SHA-256
`2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`, but
the archive and private Ghidra project are not currently available in this
worktree.

The existing static recovery establishes only the following:

- `0x483BB0` parses equipment records into 16-bit fields.
- `0x480360` is a defense aggregate, with three observed global inputs at
  `0x4EF476`, `0x4EF452`, and `0x4EF49A`.
- `0x480380` is an attack aggregate, using inputs at `0x4EF47C`,
  `0x4EF458`, and `0x4EF4A0`.
- `0x460290` passes slot-record values at `+0x16` and `+0x18` into local
  unequip HP/MP updates. The `+0x16` value also feeds the defense aggregate.

These observations do not establish complete per-item field meanings,
conversions, overflow behavior, or every formula consumer.

## Actions and findings

1. Assigned issue #144 to the active task branch
   `willjasen-start-unstarted-issue`.
2. Rechecked the existing #110 runbook and the checked-in Ghidra exporter.
   The exporter includes `0x483BB0`, the equipment aggregates, unequip
   handlers and equipment slot callers.
3. Searched the worktree and common private locations for `client.exe`,
   `QuestClient.gpr`, and a configured Ghidra/JDK installation. No authorized
   binary or saved project was found, and `GHIDRA_HOME`/`JAVA_HOME` are unset.

## Verification and boundary

No new decompilation claim is made from prior pseudocode or address listings.
The remaining field/formula assertions require exact-routine assembly and
decompiler cross-checks for the exact-hash client.

Unsupported meanings and server-owned behavior remain unresolved:

- Complete semantic mapping for each equipment-record field.
- Exact signedness and width conversions for every formula.
- Overflow, rounding, division and x87 behavior.
- The intended meanings of the fields coupled by unequip HP/MP updates.
- Authoritative recomputation or rollback, which is tracked in #143.

## Remaining work

Before implementation, rerun or extend the verified Ghidra workflow with:

1. The exact-hash `client.exe`.
2. A verified Ghidra 12.2 installation and x86_64 JDK 25+.
3. Bounded exports for `0x483BB0`, `0x480360`, `0x480380`, `0x460290`,
   and their concrete callers.
4. Assembly cross-checks for record offsets, register widths, conversion
   instructions and arithmetic order.

Keep the source hash, tool versions, private project/output paths and routine
evidence in this follow-up. Do not assign item effects from offsets alone or
introduce guessed solo behavior.
