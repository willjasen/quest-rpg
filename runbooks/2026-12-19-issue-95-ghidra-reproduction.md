# Issue 95 Ghidra reproduction

## Objective and initial state

Revisit issue #95 from the current `main` baseline and independently follow the repository requirement to use Ghidra before claiming Quest client behavior. The task branch was clean and already based on current `origin/main`; fetching and comparing confirmed there was no new `main` commit to merge. The only task commit was the prior documentation update.

The only archived game binary available in the worktree was `archive/quest/quest-beta-4.4.1-full-installer.exe`, an NSIS 2.0b3 self-extracting installer. The ignored `dist/` directory had no prior client executable or Ghidra project. No Quest app was launched.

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

## Installer extraction investigation

The repository's `scripts/extract_legacy_nsis.py` recognizes the NSIS header and reports a valid archive CRC. It lists 70 `EW_EXTRACTFILE` entries and decodes most files, but decoding `client.exe` fails with `invalid stored block lengths`. The framed payload begins with `0x8009eede` (650,974 stored bytes); the first compressed bytes are `ecbd0d9c...`. A scan of the first 32 candidate offsets and raw-DEFLATE window sizes found no complete stream.

Additional attempts did not recover the client:

- The preinstalled `7z` was p7zip 17.05 and could not open the NSIS archive.
- Homebrew `sevenzip` 26.06 also reports that it cannot open this file as an NSIS archive.
- Unarchiver 1.10.8 recognizes the NSIS container but lists no payload files.
- The Rust `nsis` 0.6.4 example reports NSIS V2/Deflate non-solid but misreads this 2003 header (`Entries: 0` and impossible section sizes), so it is not a usable extractor for this artifact.
- The inspected Python `NSISExtractor` project explicitly leaves NSIS 2.x ANSI recognition as future work; it was not run against the installer.

The successful fix in this session was the Ghidra toolchain setup: use the checksum-verified 11.4.3 release with JDK 21 and create the headless project directory before importing. The embedded-client extraction problem itself remains unresolved and is tracked in [#100](https://github.com/willjasen/quest-rpg/issues/100). No installer or client code was executed.

## Issue 95 findings and follow-ups

The prior PR #72 analysis remains useful background, but this worktree could not reproduce its client-specific native evidence because it could not obtain the client executable. Accordingly, no fresh claim is made here about the identity or property of the control at `0x5EC`, reachability of the `You missed` branch, runtime enemy HP, or UI setter side effects.

Separate follow-ups, all linked to issue #95:

- [#100](https://github.com/willjasen/quest-rpg/issues/100): extract and hash-check the embedded client safely.
- [#102](https://github.com/willjasen/quest-rpg/issues/102): cross-check ranged miss and message control flow against client instructions.
- [#103](https://github.com/willjasen/quest-rpg/issues/103): map the `0x5EC`/`0x5F0` controls and the `0x8C` property.
- [#104](https://github.com/willjasen/quest-rpg/issues/104): observe control-miss outcomes in an isolated runtime if safely reproducible.

## Verification and final state

Ghidra headless import of the installer stub succeeded. The NSIS archive CRC was valid; several extractors were attempted, but no `client.exe` was produced. No game runtime, protocol probe, client-specific Ghidra decompilation, or tests were run. All downloaded tools, extracted files, logs and projects are under ignored `dist/`; the source tree contains only documentation updates.
