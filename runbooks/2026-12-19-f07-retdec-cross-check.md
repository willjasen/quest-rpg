# F07 RetDec cross-check

## Objective and initial state

Sync the F07 branch with `origin/main` and independently cross-check bounded Armory routines with RetDec, as requested in [issue #26](https://github.com/willjasen/quest-rpg/issues/26). Main advanced from `61bf944` to `795e056`; the worktree was clean before synchronization. Read `AGENTS.md`, the [Quest decompilation guide](../docs/quest-decompilation-guide.md), [F07 evidence](2026-12-19-f07-armory-decompilation.md), and the [resolved installer extraction procedure](2026-12-19-issue-100-nsis-client-extraction.md).

## Source and invocation

- Archived installer: `archive/quest/quest-beta-4.4.1-full-installer.exe`, SHA-256 `423f7e3875b9777244c7c69bce54a82b7b6fe866dc31a4cd059b548c78d92a6c`.
- Extracted client: 4,521,984-byte PE32 x86, SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. The extractor's archive CRC verified. This matches the historical Ghidra client's exact bytes, establishing the installer-to-client link.
- RetDec 5.0, commit `53e55b4b26e9b843787f0e06d867441e32b1604e`, x86_64 macOS. No installer or game code was executed.
- Extracted client, C output and log were placed in new private session directories, outside Git. Their session-relative paths are `files/f07-retdec-20261219/client.exe`, `files/f07-retdec-armory-20261219.c`, and `files/f07-retdec-armory-20261219.log`.
- Bounded command from the repository root:

  ```sh
  python3 scripts/extract_legacy_nsis.py \
    archive/quest/quest-beta-4.4.1-full-installer.exe \
    --apply --output-dir "$PRIVATE_ROOT/f07-retdec-20261219" --json \
    > "$PRIVATE_ROOT/f07-retdec-extract-20261219.json"
  shasum -a 256 "$PRIVATE_ROOT/f07-retdec-20261219/client.exe"

  retdec-decompiler --timeout 300 --max-memory 4294967296 \
    --select-ranges 0x497fb0-0x498800,0x49c1d0-0x49c400,0x49cba0-0x49d000,0x4ac0f0-0x4b1000 \
    --output "$PRIVATE_ROOT/f07-retdec-armory-20261219.c" \
    "$PRIVATE_ROOT/f07-retdec-20261219/client.exe"
  ```

  Actual private output path: `files/f07-retdec-armory-20261219.c`; log: `files/f07-retdec-armory-20261219.log`. RetDec completed in about 47 seconds and emitted 291 KiB of C, listing 50 functions in the selected regions. The selected function ranges include `0x497FB0`, `0x498260`, `0x498510`, `0x49C1D0`, `0x49CBA0`, `0x4AC0F0`, `0x4AE6E0`, and `0x4B0CD0`. No whole-program dispatcher or main-event decompilation was requested.

## Cross-check and limits

- RetDec's Armory entry (`0x4AC0F0–0x4AC52B`) and stock loader (`0x4AE6E0–0x4AFA4C`) agree in address and broad structure with the prior successful Ghidra exports. Ghidra assembly/literal references independently map `open_store`, the colon delimiter and ten category keys; RetDec's output represents several of those strings as unresolved data references rather than recovering their names.
- RetDec emits the same purchase handler range (`0x4B0CD0–0x4B1532`), including VB6 quantity conversion, Currency helper use, request-string construction and a call to the existing send helper. The exact request shape and category/type literals remain grounded in the prior Ghidra literal and assembly evidence, not inferred from RetDec's generic variables alone.
- The three sale-quote initiators' RetDec ranges match Ghidra's (`0x497FB0`, `0x498260`, `0x498510`). Each has a Yes-gated branch that calls the send helper; Ghidra string references and assembly provide the exact command strings and associated controls.
- RetDec's output uses generic globals, weak types and opaque VB6 runtime/COM helper calls. Its log says no matching compiler plugins were found, although emitted meta-information identifies Visual Basic 6. Neither decompiler output establishes server acceptance, a local catalog, sale proceeds, rollback, quote correlation or exactly-once completion. No material disagreement was found in the bounded cross-check, but this is corroboration of code regions—not a replacement for assembly review or proof of full semantics.

## Final state and remaining work

No web behavior changed. Keep purchases and sales disabled; there is still no provenance-backed local catalog or complete transaction behavior. Existing open follow-ups remain linked to #26: [catalog/stock #84](https://github.com/willjasen/quest-rpg/issues/84), [prices/proceeds #83](https://github.com/willjasen/quest-rpg/issues/83), and [completion/reconciliation #85](https://github.com/willjasen/quest-rpg/issues/85). Extraction issue #100 is resolved. No new issue was needed.
