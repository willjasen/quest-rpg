# F06 equipment recovery

## Objective and initial state

Recover the Beta 4.4.1 client's equipment request gates, record fields used by combat stats, and unequip update order for [issue #110](https://github.com/willjasen/quest-rpg/issues/110). The task branch began at `c158930` and was synced with `origin/main` at `1e4e66d` in merge commit `bcd3b02`; the runbook-index conflict was resolved by retaining both main's new entries and this task's entry. The archived installer's extracted `client.exe` was checked against SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`; the private Ghidra project was analyzed with Ghidra 12.2 and JDK 26. Executables, analysis databases, and pseudocode remain outside Git.

Existing adjacent issues cover chest storage (#97), Armory transaction reconciliation (#85), and the later solo inventory contract (#109). A targeted open-issue search found no separate issue for general equip/unequip authoritative outcomes.

## Actions and findings

- Extended `scripts/ghidra/QuestDecompile.java` from 86 to 103 labeled candidates, adding equipment request helpers/callers, stat aggregation and selected pending-flag references. Ghidra 12.2 renamed imported ordinal 593 to `rtcRandomNext`; the exporter now recognizes either the export name or original imported name. The private export completed except for the unrelated large pending-flag writer at `0x46C3C0`, which timed out at the configured per-function limit. Updated the exporter guide and `scripts/README.md`.
- `0x45F180` is the chest equip helper. It checks a selected row and recognized weapon/armor/potion occupancy, then sends a request. The successful helper path does not show a local equipment mutation and does not establish server acceptance.
- `0x45F690` blocks while the shared pending flag at `0x4EF0A2` is set, lowercases the item category and checks the seven labels weapon, armor, potion, hat, leggings, gloves and boots. It rejects recognized occupied slots with an “unequip first” message; an unrecognized category falls through to the request path. No class/race check was observed in this helper. The `boots` literal at `0x41ABE8` was confirmed as UTF-16 in the exact client.
- `0x460290` blocks on a pending operation, no item, or no backpack space. On its send path it reads the eighth and ninth pointer arguments as values used to reduce maximum HP and MP, caps current HP/MP to the reduced maxima, sends resource updates, sets the pending flag and sends an unequip request. Slot callers `0x4B8450`, `0x4B8610` and `0x4B8E50` pass per-slot record values at offsets `+0x16` and `+0x18` for those arguments. The `+0x16` values also feed the defense aggregate. This coupling is observed client behavior, not a basis for naming intended item effects or claiming rollback/atomicity.
- The client parser at `0x483BB0` converts record fields to 16-bit values. The displayed defense aggregate at `0x480360` adds `0x4EF476`, `0x4EF452` and `0x4EF49A`; the display adds base defense at `0x4EF324`. The attack aggregate at `0x480380` uses dwords at `0x4EF47C` and `0x4EF458`, then adds the word at `0x4EF4A0`; it is not simply a sum of three independent 16-bit values. Snapshot code uses additional terms, so these aggregates alone are not a complete stat contract.
- `0x4EF0A2` is shared with unrelated pending flows. The equipment request's authoritative response, reset/clear association, rejection handling and final stat recomputation were not established. Static analysis cannot establish request success, server-owned rules or runtime behavior.

## Verification

The Ghidra export completed using the [documented headless invocation](2026-12-19-quest-combat-decompilation.md); its summary records 102 successful candidate decompilations and the single timeout above. The bounded PE read verified `boots` at `0x41ABE8`. `git diff --check` passed after the main sync. No web gameplay behavior or automated test was added because the recovered contract is incomplete and server outcomes are unavailable.

## Outcome and remaining work

The findings are documented in the F06 feature plan and here. No solo equipment implementation is justified yet: item identity, complete compatibility, field semantics and recomputation rules remain incomplete. The original Quest server is inactive, so no server behavior was guessed.

Created [issue #144](https://github.com/willjasen/quest-rpg/issues/144) for the remaining client-side item-field semantics and stat formulas after checking for duplicates. Created [issue #143](https://github.com/willjasen/quest-rpg/issues/143) for authoritative equip/unequip responses and stat reconciliation. Both link back to #110; #143 distinguishes general equipment from #97 chest storage and #85 Armory reconciliation. Issue #110 remains open until the client-side field contract and server-dependent outcomes are evidenced or explicitly resolved.
