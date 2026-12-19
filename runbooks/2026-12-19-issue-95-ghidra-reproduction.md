# Issue 95 Ghidra reproduction

## Objective and initial state

Revisit issue #95 from the current `main` baseline and independently follow the repository requirement to use Ghidra before claiming Quest client behavior. The branch was synchronized with current `origin/main`. The archived installer is still not extractable, but a previously installed Beta 4.4.1 client was found in the documented CrossOver bottle and its SHA-256 matches the executable used by the existing Ghidra address annotations. Its byte-for-byte equivalence to the archived payload remains unverified.

The archived game binary in the worktree is `archive/quest/quest-beta-4.4.1-full-installer.exe`, an NSIS 2.0b3 self-extracting installer. No Quest app was launched.

## Ghidra setup and commands

Homebrew's current Ghidra 12.2 formula requires JDK 25; Homebrew rejected that requirement on this Intel macOS host. A compatible official Ghidra 11.4.3 release was downloaded and verified against its published SHA-256 `b22a8baebb14339f19903c54363ba7e01781930cc43ab430539aabce0d58547a`. It runs with the existing Homebrew JDK 21.

The following headless import analyzed the archived installer PE stub without executing it:

```sh
mkdir -p dist/ghidra-installer-projects
JAVA_HOME=/usr/local/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home \
GHIDRA_JAVA_HOME=/usr/local/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home \
PATH=/usr/local/opt/openjdk@21/bin:$PATH \
dist/ghidra/ghidra_11.4.3_PUBLIC/support/analyzeHeadless \
  "$PWD/dist/ghidra-installer-projects" LegacyQuestInstaller \
  -import "$PWD/archive/quest/quest-beta-4.4.1-full-installer.exe"
```

The first attempt failed because the project directory did not exist; creating the directory resolved that setup error. Ghidra then recognized a 32-bit x86 PE, analyzed it, and saved the installer-stub project. This is not a decompilation of the embedded Quest client and does not verify the ranged handler.

The installed client was imported separately into `dist/quest-ranged-projects/QuestRangedIdentity`. After that initial import, the exporter was run again against the existing program using `-process client.exe -noanalysis -readOnly` and a new output directory. The read-only run completed and is the output used for the findings below; the first import/export pass is retained only as local ignored analysis history. The read-only pass ran at repository revision `276b5bb7e17ebdc816431ec277b3ec99677e7fca` with `scripts/ghidra/QuestDecompile.java` SHA-256 `f0014878f37cc5f08486b56a3664254d74572d0a2c0f03e9831595f31e616f29`, Ghidra 11.4.3 and OpenJDK 21.0.12.1.

With the existing `QuestRangedIdentity` project and `client.exe` program:

```sh
GHIDRA_HOME="$PWD/dist/ghidra/ghidra_11.4.3_PUBLIC"
PROJECT_ROOT="$PWD/dist/quest-ranged-projects"
OUTPUT="$PWD/dist/quest-ranged-readonly-export"
test ! -e "$OUTPUT"
JAVA_HOME=/usr/local/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home \
GHIDRA_JAVA_HOME=/usr/local/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home \
PATH=/usr/local/opt/openjdk@21/bin:$PATH \
"$GHIDRA_HOME/support/analyzeHeadless" "$PROJECT_ROOT" QuestRangedIdentity \
  -process client.exe -noanalysis -readOnly \
  -scriptPath "$PWD/scripts/ghidra" \
  -postScript QuestDecompile.java "$OUTPUT" \
  -log "$PWD/dist/quest-ranged-readonly.log" \
  -scriptlog "$PWD/dist/quest-ranged-readonly-script.log"
```

The checked-in exporter requires the exact installed-client SHA-256 recorded below, rejects an existing output directory, and writes reports locally. Ghidra reported `Discarding changes` for the read-only program after the export.

## Installer extraction investigation

The repository's `scripts/extract_legacy_nsis.py` recognizes the NSIS header and reports a valid archive CRC. It lists 70 `EW_EXTRACTFILE` entries and decodes most files, but decoding `client.exe` fails with `invalid stored block lengths`. The framed payload begins with `0x8009eede` (650,974 stored bytes); the first compressed bytes are `ecbd0d9c...`. A scan of the first 32 candidate offsets and raw-DEFLATE window sizes found no complete stream.

Additional attempts did not recover the client:

- The preinstalled `7z` was p7zip 17.05 and could not open the NSIS archive.
- Homebrew `sevenzip` 26.06 also reports that it cannot open this file as an NSIS archive.
- Unarchiver 1.10.8 recognizes the NSIS container but lists no payload files.
- The Rust `nsis` 0.6.4 example reports NSIS V2/Deflate non-solid but misreads this 2003 header (`Entries: 0` and impossible section sizes), so it is not a usable extractor for this artifact.
- The inspected Python `NSISExtractor` project explicitly leaves NSIS 2.x ANSI recognition as future work; it was not run against the installer.

The Ghidra setup issue was resolved by using the checksum-verified 11.4.3 release with JDK 21 and creating the headless project directory before importing. The embedded-client extraction problem itself remains unresolved and is tracked in [#100](https://github.com/willjasen/quest-rpg/issues/100). This workaround enabled analysis of the separate installed client; it does not prove that the installed file is identical to the archived payload. No installer or client code was executed.

## Installed-client decompilation and native cross-check

The installed PE32 client's SHA-256 is `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. A fresh read-only Ghidra 11.4.3 processing pass ran `scripts/ghidra/QuestDecompile.java`; all 86 candidate routines completed. The final output is in ignored `dist/quest-ranged-readonly-export/`, including `ranged_attack_candidate.c`, `enable_battle_actions.c`, `main_method_slots.tsv`, and `summary.tsv`. The earlier import/export output remains separate at `dist/quest-ranged-export/`.

- Ghidra decompilation of `0x4DB100` shows the Throw (`0x42C190`) and Bowshot (`0x42C184`) branches compare level against three times the corresponding skill. The random-control failure stores zero in the damage local at `0x4DB2F6`.
- Native instructions confirm the handler obtains a control through main-form vtable offset `0x5EC` at `0x4DB319`, invokes its setter at `0x8C` with false at `0x4DB331`, and checks the setter HRESULT. The control name and property name are not established by this export.
- The handler recalculates damage after the control check. At `0x4DB3C9`-`0x4DB3DF`, the recalculated zero is replaced with one; `0x4DB3F4` then subtracts the resulting value from enemy HP. This independently confirms the earlier control-miss-zero overwrite finding for the ordinary path.
- After that adjustment, the normal message branch compares the damage local with zero at `0x4DB533`. A zero value selects `You missed the ...`; nonzero branches to hit text at `0x4DB58D`. The normal recalculation has already changed zero to one, so this miss-message branch is unreachable on the ordinary path. The earlier special multiplier message branches and exceptional exits remain distinct; no runtime behavior was observed.
- `main_method_slots.tsv` records the form's procedure slots, but does not identify the control getters at `0x5EC`/`0x5F0` or the setter property at `0x8C`. The control/property mapping remains unresolved.

Native disassembly was produced with:

```sh
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4db1f0 --stop-address=0x4db320 "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4db300 --stop-address=0x4db3fe "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4db3f8 --stop-address=0x4db678 "$CLIENT"
```

The client copy and all analysis output remain local; no client was launched and no protocol traffic was sent.

## Issue 95 findings and follow-ups

- [#100](https://github.com/willjasen/quest-rpg/issues/100): make extraction from the archived installer safe and reproducible; also relates to F07 provenance issue #26. The installed copy permits analysis but does not resolve archive extraction or prove payload equivalence.
- [#102](https://github.com/willjasen/quest-rpg/issues/102): native ranged miss/message cross-check completed from the hash-matched installed client.
- [#103](https://github.com/willjasen/quest-rpg/issues/103): identify the `0x5EC`/`0x5F0` controls and `0x8C` property.
- [#104](https://github.com/willjasen/quest-rpg/issues/104): observe control-miss outcomes in an isolated runtime if safely reproducible.

## Verification and final state

Ghidra headless import and read-only decompilation of the installed client succeeded with 86/86 candidate routines complete; native disassembly cross-checks the control-miss overwrite and message branch. The archived installer CRC is valid, but extraction attempts still did not produce its embedded `client.exe`. No game runtime, protocol probe or tests were run. Ghidra projects, exports and logs are under ignored `dist/`; the source tree contains only documentation updates.
