# F14 status-effect trace

## Objective and initial state

Investigate [issue #36](https://github.com/willjasen/quest-rpg/issues/36) before implementing named status effects. The browser still uses provisional alternating turns; [enemy-turn recovery](2026-12-19-quest-enemy-turn-recovery.md) establishes two unsigned-looking positive counters in the native scheduler, but neither their writers nor names. [F05](../docs/features/05-combat-scheduling.md) has not established the full scheduling contract.

## Evidence reviewed

- Native scheduler `0x4DD420` checks both gauges for readiness before decrementing `0x4EF836` or `0x4EF838`. Enemy readiness wins a tie. A positive `0x4EF836` suppresses the enemy increment and decreases every local iteration; a positive `0x4EF838` does so on every third local iteration. These are scheduler counter behaviors, not established status identities.
- The escape path also tests whether `0x4EF836` is positive, providing another reader with a different consequence. The direct-reference report described in the earlier runbook is explicitly incomplete for indirect or overlapping writes.
- Follow-up inspection of the installed client (SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`) found direct word writes: `0x4D75C6` clears `0x4EF836`, `0x4D75CC` clears `0x4EF838`, and `0x4DA597` assigns a nonzero word from a record at offset `+0x42` to `0x4EF836`. The latter follows a record flag check at `+0x44`; the record's identity and action source need decompilation before naming the effect. The direct instruction search found no nonzero write to `0x4EF838`; indirect or overlapping writes remain possible.
- A fresh Ghidra 12.2 decompilation places `0x4DA597` in attack routine `0x4D9E20`. Its selected 72-byte attack record supplies signed word `+0x42`; nonzero values replace `0x4EF836`, so this direct writer refreshes rather than adds durations. The neighboring byte `+0x44` sets a separate flag `0x4EF834`. This does not identify a named effect. The exporter places the three-counter zeroing at `0x4D75C0`–`0x4D75CC` in encounter-reply routine `0x4D6A10`. It reports no other direct reference to `0x4EF838`. Decompiled scheduler `0x4DD420` and bounded assembly agree on readiness checks before both decrement branches, but do not supply a complete browser scheduler contract.
- The current web app has no shared effect state or recovered gauge scheduler. The existing effect names, sources, applications, durations, reapplication rules, immunity rules, and cleanup boundaries cannot be inferred from these reads.

## Actions and verification

Inspected the feature plan, related recovery runbooks, current browser code and local checkout. Initially missed the bound CrossOver path and used the installed client for Ghidra analysis. After syncing with current `main`, the fixed repository extractor decoded the tracked installer `client.exe` into private storage; its SHA-256 matches the installed client and prior decompilation. The source is PE32 x86. Built Ghidra 12.2 macOS natives, imported the client into private project `/tmp/quest-f14-tools/projects/QuestF14`, and extended the exporter with the reset and writer routines. The exporter defines 105 candidates; the recorded run emitted 71 pseudocode files, a count not yet reconciled with 105, plus reference reports under `/tmp/quest-f14-tools/output`; both new candidates completed. RetDec 5.0 used `--select-ranges` and `--select-decode-only` on `0x4D9E20`–`0x4DAA21`, `0x4D6A10`–`0x4D75D2`, and `0x4DD420`–`0x4DD738`; it agrees on the key writes/decrements, though it warned of skipped CFG edges at range boundaries. Bounded `objdump` confirms instruction widths and order. Keep private output and executable out of Git. No Quest app was started or protocol traffic sent.

Current-main extractor recovery and local catalog initialization at `0x4898C0` show a 126-entry, 72-byte attack array within the client. The effect-bearing `+0x42` field has immediate values such as 125, 150, 175, 200 and 225. BSTR literals near two records name attacks “Splitting Earth” and “Pitfall”; these are attack names, not proven status names. The exact record catalog and action availability remain for [#238](https://github.com/willjasen/quest-rpg/issues/238). An absent nonzero direct writer for the second counter remains for [#239](https://github.com/willjasen/quest-rpg/issues/239). Existing [#92](https://github.com/willjasen/quest-rpg/issues/92) covers gauge thresholds and [#91](https://github.com/willjasen/quest-rpg/issues/91) covers elapsed pacing. This bounded client-local catalog finding does not require a live original server.

After syncing to main revision `9c16af2`, extracted the archived installer again and verified its client hash. RetDec 5.0 decompiled catalog builders `0x48A3B0`–`0x48EB00` in private output. Cross-checking each nonzero record `+0x42` immediate against native instructions and the paired UTF-16 BSTR attack-name literal found:

| Attack names | `+0x42` value |
| --- | ---: |
| Splitting Earth; Electric Sparks; Bubbles; Sparks; Sparkling Shards | 125 |
| Pitfall | 150 |
| Tremble | 175 |
| Bolt; Hydro Jet; Flood; Blinding Flame; Holy Flame; Blinding Light; Holy Blast | 200 |
| Sand Storm; Blinding; Blinding Sparks | 225 |

These are 17 attack-record names and counter values, not 17 independently named effects. The name and value come from the client-local builder, while action eligibility, UI feedback, and any indirect/dynamic counter writers still need evidence. No live server was used. The default solo Unarmed action has no matching record in this nonzero set, so the mapping does not justify enabling a new solo effect action. Follow-up #238 now has the catalog map to continue action/eligibility work.

The work was moved onto a fresh branch based on `9c16af2` to incorporate current main without rewriting the shared PR branch. On this branch, the focused Playwright counter test and both save compatibility tests passed again (3 tests total). `git diff --check` passed. The catalog trace changed documentation only; the implemented counter model remains limited as described below.

Further bounded scheduler assembly at `0x4DD57F` initializes the local iteration to zero, and `0x4DD593` increments it to one before readiness checks. The first positive-counter decrement therefore uses iteration one; the second counter's modulo-three branch can first fire on iteration three. The helper now rejects zero/negative iterations so an invalid caller cannot prematurely consume the second counter. Native gauge-control values remain unresolved.

Added a Playwright save/restore case for an active counter: a nonzero reapplication replaces its previous value, reload restores that single value, and battle completion clears it. The focused test passed; it does not claim that a currently available solo action can apply the counter.

Draft PR #280 supersedes #242 for the synced branch. Its Playwright GitHub Actions check passed after the active-counter save test was added; the failure-reporting job skipped. The branch remains open for review, and issue #36 remains open for action and scheduling integration.

## Final state and remaining work

The solo browser now has one counter lifecycle model: signed 16-bit replacement on nonzero application, first-counter priority, every-third-iteration decrement for the second, and encounter/result cleanup. Its tick helper is deliberately separate from the browser's provisional logical scheduler until #92 establishes threshold and iteration semantics; current Unarmed actions apply no recovered effect. The model is a verified native counter subset, not a claim that named effects or attack actions are complete. Remaining work is tracked by #238, #239, #92, #91 and #35. Avoid advertising stun, sleep, poison or immunity rules without source evidence.

## Verification and handoff

The focused Playwright counter lifecycle test and two save compatibility tests passed. `git diff --check` passed. The archived installer extraction returned the documented client hash. RetDec's bounded output corroborates the key Ghidra writes and decrements, with range-edge warnings treated as a limitation. Draft PR #280 carries the implementation; #81 was closed as superseded after syncing to current `main`. The worktree contains no committed executable, raw pseudocode, private analysis project, or capture. GitHub Actions Playwright validation passed on PR #280; its failure-reporting job skipped as expected.
