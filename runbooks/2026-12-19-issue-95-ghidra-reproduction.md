# Issue 95 Ghidra reproduction

## Objective and initial state

Continue issue #95 from current `main` and follow the repository requirement to use Ghidra before claiming Quest client behavior. At the start of this follow-up, `origin/main` was `b6683ba` and was merged into the task branch at `5ad55afe`. The upstream extraction fix now recovers the archived installer payload. The extracted client's SHA-256 matches the executable used by the existing Ghidra address annotations, establishing byte-for-byte identity with the archived payload.

The source is `archive/quest/quest-beta-4.4.1-full-installer.exe`, an NSIS 2.0b3 self-extracting installer (3,407,566 bytes; SHA-256 `423f7e3875b9777244c7c69bce54a82b7b6fe866dc31a4cd059b548c78d92a6c`). No Quest app was launched.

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

The client was imported into `dist/quest-ranged-projects/QuestRangedIdentity`. The exporter was then run against the existing program using `-process client.exe -noanalysis -readOnly` and a new output directory. The read-only run completed and is the output used for the findings below; the first import/export pass is retained only as local ignored analysis history. That run was at repository revision `276b5bb7e17ebdc816431ec277b3ec99677e7fca` with `scripts/ghidra/QuestDecompile.java` SHA-256 `f0014878f37cc5f08486b56a3664254d74572d0a2c0f03e9831595f31e616f29`, Ghidra 11.4.3 and OpenJDK 21.0.12.1. This follow-up did not repeat the broad export: the newly extracted archived payload is byte-identical by SHA-256 to the program already analyzed, so the existing Ghidra output applies to the archived client.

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

Before the upstream fix, `scripts/extract_legacy_nsis.py` listed 70 entries but failed to decode `client.exe` with `invalid stored block lengths`; several standard readers also failed. The updated decoder in [the issue #100 extraction work](2026-12-19-issue-100-nsis-client-extraction.md) now supports this NSIS 2.0b3 stored-block variant. The installer CRC is valid (`ca308eef`), and the read-only listing reports the expected `client.exe` size and SHA-256.

An initial attempt to write to `/private/quest-4.4.1` failed because this user could not create a directory directly under `/private`. A mode-700 temporary directory was created under `/tmp` instead, and the extractor successfully wrote all 48 listed payloads there:

```sh
python3 scripts/extract_legacy_nsis.py \
  archive/quest/quest-beta-4.4.1-full-installer.exe \
  --apply --output-dir /tmp/quest-4.4.1.emWPM2
shasum -a 256 /tmp/quest-4.4.1.emWPM2/client.exe
```

`client.exe` is 4,521,984 bytes with SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. This establishes byte identity between the embedded client and the historically analyzed client and resolves extraction/provenance issue #100. The extracted files remain outside Git. No installer or client code was executed.

## Installed-client decompilation and native cross-check

The archived client's SHA-256 is `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`, matching the Ghidra program byte-for-byte. The existing read-only Ghidra 11.4.3 pass of `scripts/ghidra/QuestDecompile.java` completed all 86 candidates. Its private output includes `ranged_attack_candidate.c`, `enable_battle_actions.c`, `main_method_slots.tsv`, and `summary.tsv`; the archive hash verification now ties those findings to the committed installer payload.

- Ghidra decompilation of `0x4DB100` shows the Throw (`0x42C190`) and Bowshot (`0x42C184`) branches compare level against three times the corresponding skill. The random-control failure stores zero in the damage local at `0x4DB2F6`.
- Native instructions confirm the handler obtains a control through main-form vtable offset `0x5EC` at `0x4DB319`, invokes its setter at `0x8C` with false at `0x4DB331`, and checks the setter HRESULT. This export did not establish the control or property name; a later metadata/assembly pass maps the getters at `0x5EC`/`0x5F0` to `cmdtradedecline`/`cmdtradeaccept`, while the `0x8C` property remains unresolved (see [control recovery](2026-12-19-identify-ranged-action-control.md)).
- The handler recalculates damage after the control check. At `0x4DB3C9`-`0x4DB3DF`, the recalculated zero is replaced with one; `0x4DB3F4` then subtracts the resulting value from enemy HP. This independently confirms the earlier control-miss-zero overwrite finding for the ordinary path.
- After that adjustment, the normal message branch compares the damage local with zero at `0x4DB533`. A zero value selects `You missed the ...`; nonzero branches to hit text at `0x4DB58D`. The normal recalculation has already changed zero to one, so this miss-message branch is unreachable on the ordinary path. The earlier special multiplier message branches and exceptional exits remain distinct; no runtime behavior was observed.
- `main_method_slots.tsv` records the form's procedure slots, but does not itself identify the control getters or setter property. The later getter mapping is documented in [control recovery](2026-12-19-identify-ranged-action-control.md); the `0x8C` property and its side effects remain unresolved.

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

- [#100](https://github.com/willjasen/quest-rpg/issues/100): extraction and hash verification are complete on current `main`; the issue is closed. This also resolves the installer/client provenance gap relevant to F07 issue #26.
- [#102](https://github.com/willjasen/quest-rpg/issues/102): native ranged miss/message cross-check completed from the hash-matched installed client.
- [#103](https://github.com/willjasen/quest-rpg/issues/103): identify the `0x5EC`/`0x5F0` controls and `0x8C` property.
- [#104](https://github.com/willjasen/quest-rpg/issues/104): runtime verification was attempted but blocked because the existing CrossOver UI could not confirm a client launch; no runtime outcome was observed. The blocker is documented in [the runtime-verification runbook](2026-12-19-issue-104-ranged-runtime-verification.md), and the issue is closed.

## Verification and final state

The archived installer CRC is valid; the updated extractor decoded all 48 listed payloads, and the extracted `client.exe` hash matches the existing Ghidra program. The prior read-only Ghidra export completed 86/86 candidates, and native disassembly cross-checks the control-miss overwrite and message branch. The getter names are documented in the later control recovery; the setter property and side effects remain unresolved. Runtime verification was attempted but blocked before a client launch, with no protocol probe or runtime observation; see the linked #104 runbook. No tests were run for this documentation change. Extracted files were kept in a mode-700 temporary directory outside Git; Ghidra projects and exports remain in ignored `dist/`.
