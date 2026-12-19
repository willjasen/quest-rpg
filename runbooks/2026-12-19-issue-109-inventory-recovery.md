# Issue #109 inventory recovery

## Objective and initial state

Determine whether the archived Beta 4.4.1 client provides enough evidence to implement the versioned inventory snapshot and atomic item operations in [issue #109](https://github.com/willjasen/quest-rpg/issues/109). The clean task branch was synced from `c158930` to `origin/main` at `0fffea1`. Read `AGENTS.md`, the canonical [Quest decompilation guide](../docs/quest-decompilation-guide.md), F06's [feature plan](../docs/features/06-inventory-equipment.md), and the existing [F06 equipment recovery](2026-12-19-issue-110-equipment-recovery.md).

## Source and bounded analysis

- Archived installer: `archive/quest/quest-beta-4.4.1-full-installer.exe`, SHA-256 `423f7e3875b9777244c7c69bce54a82b7b6fe866dc31a4cd059b548c78d92a6c`.
- Extracted client: 4,521,984-byte PE32 x86, SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`, matching the verified client used by the checked-in exporters.
- Ghidra 12.2 PUBLIC and its `mac_x86_64` decompiler components ran with x86_64 OpenJDK `26.0.2.1`. RetDec was v5.0, commit `53e55b4b26e9b843787f0e06d867441e32b1604e`.
- The extracted binary, private Ghidra project, logs and decompiler output were kept outside Git. The temporary Ghidra project was removed after export; Ghidra exports remain in the private session files under `issue-109-retdec-20261219/ghidra-edges` and `ghidra-renderer`, with RetDec output at `retdec-inventory.c`.

The archive was extracted without executing it:

```sh
python3 scripts/extract_legacy_nsis.py \
  archive/quest/quest-beta-4.4.1-full-installer.exe \
  --apply --output-dir "$PRIVATE_ROOT" --json \
  > "$PRIVATE_ROOT/extraction.json"
shasum -a 256 "$PRIVATE_ROOT/client.exe"
```

RetDec's independent pass was limited to the receive, loader and renderer regions:

```sh
retdec-decompiler --timeout 300 --max-memory 4294967296 \
  --select-ranges 0x4673f0-0x467800,0x485800-0x486500,0x4e3c20-0x4e4800 \
  --output "$PRIVATE_ROOT/retdec-inventory.c" "$PRIVATE_ROOT/client.exe"
```

Ghidra 12.2's checked-in `QuestArmoryDispatch.java` exporters were run against the same hash: selector `edges` for `0x4E3C20`, `0x485800`, `0x485BB0` and `0x4673F0`, then selector `sale-ui` for `0x4863E0` with `-noanalysis -readOnly`. The first Ghidra attempt used the hidden `.copilot` session path for its project and was rejected; a new private project was created at `/private/tmp/quest-issue-109-ghidra-20261219`. Both bounded exports completed with all five expected summary rows; the source hash guard passed.

## Findings and evidence limits

- `0x485BB0` loops over record indices 1 through 5. The native instructions compute a `0x24` (36-byte) stride per record. The loader reads three string values and converts eight values through the VB6 string-to-Int16 helper, storing them into the record fields. RetDec and Ghidra agree on the loop, stride and field operations; Ghidra's emitted assembly confirms the loop bounds, offset arithmetic and word stores.
- After loading the five records, `0x485BB0` sets a global word to `-1` and calls `0x4863E0`. That routine reads the slots to update UI controls; it is not an add/remove transaction handler.
- `0x4E3C20` reaches the generic event/data dispatcher. The bounded paths do not identify a stable item ID, define the fields' meanings, establish quantity or stacking rules, prove the five-record layout is a universal capacity, or establish an authoritative response/rollback contract.
- RetDec reported no Visual Basic 6 compiler plugins and emits generic globals plus opaque runtime/COM calls. Its output is an independent structural cross-check, not proof of VB6 runtime semantics. No client or installer was executed and no protocol behavior was inferred.

The findings do not support implementing actionable items or atomic operations. Existing open issues already cover the distinct prerequisites: backpack identity/fields/quantity/capacity [#108](https://github.com/willjasen/quest-rpg/issues/108), catalog provenance [#84](https://github.com/willjasen/quest-rpg/issues/84), chest storage [#97](https://github.com/willjasen/quest-rpg/issues/97), Armory reconciliation [#85](https://github.com/willjasen/quest-rpg/issues/85), authoritative equip/unequip outcomes [#143](https://github.com/willjasen/quest-rpg/issues/143), and equipment field/stat semantics [#144](https://github.com/willjasen/quest-rpg/issues/144). No duplicate issues were created. Issue #109 remains open for implementation after its contracts are recovered.

## Verification and final state

Verified the installer and extracted-client SHA-256 values, Ghidra/JDK/native binary architectures, successful RetDec completion, Ghidra summary rows, and matching client hash guards. Removed the temporary Ghidra database after preserving the bounded exports and logs. No gameplay code or tests changed; no test suite was run. `git diff --check` is the documentation-change check. The documentation commit is under [PR #151](https://github.com/willjasen/quest-rpg/pull/151); issue #109 remains open.

The web inventory remains informational and non-actionable. The next implementation step is still gated on the open evidence issues above; no catalog, quantity semantics, equipment effects, or server behavior was guessed.
