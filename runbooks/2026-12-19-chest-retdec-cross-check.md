# Chest dispatcher RetDec cross-check

## Objective and initial state

For issue #268, independently decompile the chest tile dispatcher with RetDec
and compare its result with the instructions. The task branch was clean and
already contained the provisional solo chest screen. No game client or server
was run.

## Source and preflight

- The archived Beta 4.4.1 installer has SHA-256
  `423f7e3875b9777244c7c69bce54a82b7b6fe866dc31a4cd059b548c78d92a6c`.
  The previously extracted client was copied into a new private task directory
  and matched SHA-256
  `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`
  before and after analysis. It is PE32 x86.
- On the x86_64 host, Homebrew OpenJDK 26.0.2.1, the Ghidra 12.2 launcher,
  and the built x86_64 `decompile` and `sleigh` executables were present.
  The official Ghidra archive matched the published SHA-256
  `2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67`.
  The prior authorized #99 Ghidra export completed `world_tile_triggers`.
  See the [Intel setup](2026-12-19-ghidra-intel-verified-install.md) and
  [region branch](2026-12-19-issue-99-tile-region-branch.md) records.
- RetDec 5.0 commit `53e55b4b26e9b843787f0e06d867441e32b1604e` and
  Homebrew LLVM 23.1.6 were used.

## Commands and private outputs

`$ROOT` was a new session-private `files/chest-retdec-268` directory. The
exact-hash client, generated C, disassembly and log remain outside Git.

```sh
retdec-decompiler --timeout 300 --max-memory 4294967296 \
  --select-ranges 0x4b7480-0x4b8300 \
  --output "$ROOT/chest-dispatch.c" "$ROOT/client.exe" \
  > "$ROOT/retdec.log" 2>&1
/usr/local/opt/llvm/bin/llvm-objdump -d \
  --start-address=0x4b7f80 --stop-address=0x4b8160 \
  "$ROOT/client.exe" > "$ROOT/chest-branch.asm"
/usr/local/opt/llvm/bin/llvm-objdump -d \
  --start-address=0x4b8156 --stop-address=0x4b81e1 "$ROOT/client.exe"
```

RetDec completed in about 54 seconds and emitted a 38,280-byte C file with
`function_4b7480` covering `0x4b7480` through `0x4b82d2`. Its log reports
missing Visual Basic compiler plugins and skipped control-flow edges.

## Findings and limitations

- The machine instructions at `0x4b8004`–`0x4b801e` send tile 33 or 23 to
  `0x4b8024` when the region value is not 4. That path sets two properties
  through the chest-control getter to true and calls `0x486770` with controls
  previously identified as the chest list and gold label. The alternative
  at `0x4b8156` sets the same two properties false.
- RetDec emits a chained comparison equivalent to
  `v21 == 33 != v25 != 4`. Under C's left-associative comparison semantics
  this does **not** match the instructions: in particular, tile 33 outside
  region 4 follows the disable path in that pseudocode rather than the enable
  path in the assembly. Treat this as a decompiler disagreement, not evidence
  against the assembly or a recovered native expression.
- This bounded analysis corroborates the existing assembly-based #99 boundary,
  not the pictured chest's bank identity, a complete interaction lifecycle,
  or storage, persistence and server outcomes. The browser's Llirrem screen
  remains explicitly provisional; issue #97 tracks storage.

## Final state

No gameplay behavior was changed. The private RetDec output and disassembly
are available for further local review; their generated pseudocode is not
recovered source and must not be used without assembly cross-checks.
