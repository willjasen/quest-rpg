# Quest client decompilation assessment

## Objective and initial state

Pause the Rust/WASM migration and assess decompilation of the installed Quest Beta 4.4.1 client before porting more provisional rules. The [solo browser prototype](2026-12-19-browser-solo-play.md) remains JavaScript/Canvas. Read the earlier [binary recovery](2026-11-13-quest-client-reverse-engineering.md), [socket trace](2026-11-13-quest-socket-event-trace.md) and [world entry](2026-11-13-quest-world-entry.md) research first.

The user approved downloading Ghidra and analyzing the executable locally. No installed decompiler was found. Preserve the unfinished Rust scaffold without compiling or wiring it into the browser.

## Actions and problems

- Confirmed the installed client's SHA-256 is `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`, PE32 x86, image base `0x400000`, importing `MSVBVM60.DLL`. The entry at `0x4050D0` pushes the `VB5!` header at `0x4059E0`; project info is at `0x405BDC`. Metadata contains nine forms and seven external entries, with native code range fields `0x449930` to `0x4EDE00`. These are metadata observations, not recovered original source.
- Downloaded the official Ghidra 12.2 release, about 570 MB, into private session storage. Its distribution does not ship macOS native tools. Built them using the documented `support/gradle/gradlew --no-daemon buildNatives` procedure with the existing OpenJDK 26; the release requires JDK 25 or newer.
- The first headless attempt rejected the project directory because an ancestor path started with a dot. Moved only the analysis project location to the Git-ignored `dist/quest-decompilation/projects` directory; kept the output and logs in private session storage.
- Imported the original client read-only, limited analysis to two CPUs and 300 seconds, and exported eight candidate functions with a 60-second per-function decompilation limit. The PE was not executed or patched, no network capture was taken, and nothing was uploaded.
- Added the reusable `scripts/ghidra/QuestDecompile.java` exporter. Labels identify research candidates, not recovered original symbol names. It refuses existing output directories and records unresolved functions and decompiler errors in a TSV summary.

## Reproducible invocation

With `GHIDRA_HOME` pointing to the extracted installation, `JAVA_HOME` to a compatible JDK, `CLIENT` to the installed executable, and `OUTPUT` to a new private local directory:

```sh
mkdir -p dist/quest-decompilation/projects
"$GHIDRA_HOME/support/analyzeHeadless" \
  "$PWD/dist/quest-decompilation/projects" QuestClient \
  -import "$CLIENT" -max-cpu 2 -analysisTimeoutPerFile 300 \
  -scriptPath "$PWD/scripts/ghidra" \
  -postScript QuestDecompile.java "$OUTPUT"
```

Use a new project name for another import. Keep the executable, analysis project, pseudocode and logs out of Git; commit only tooling and summarized findings. The [official Ghidra instructions](https://github.com/NationalSecurityAgency/ghidra) describe supported installation and native builds. [VB Decompiler](https://www.vb-decompiler.org/products.htm) offers VB6-specific recovery, but its free Lite edition excludes code decompilation.

## Results and evidence limits

All eight candidate exports completed in the initial pass:

| Candidate | Identified containing function |
| --- | --- |
| Encounter request | `0x4D58D0` |
| Encounter reply | `0x4D6A10` |
| Battle character render | `0x4D7EF0` |
| Flee report | `0x4DC0F0` |
| Victory report | `0x4DC6B0` |
| Loss report | `0x4D8A60` |
| Spell eligibility | `0x489C10` |
| World render | `0x4B6370` |

- The flee candidate has a conditional failure branch and a successful report path. The browser's unconditional flee is therefore a placeholder, not a faithful recovered rule. The exact probability and global-variable meanings remain unresolved.
- The spell candidate compares six requirements against six character values and checks a matching spell entry, consistent with newer upstream spell research. Names and exact types still need annotation.
- Battle rendering branches on the character gender and uses different sprite source offsets. Victory handling includes reward text and a level-increase branch. These are useful local analysis leads; they are not sufficient to reconstruct complete combat.
- Pseudocode remains noisy with `__vba*` calls, COM dispatch offsets, untyped globals and overlapping-symbol warnings. Ghidra success means pseudocode was emitted, not that its signatures, types or inferred control flow are correct. Original VB6 source, server implementation and a directly buildable project were not recovered.
- Ghidra compiled and executed the saved reusable exporter in a second read-only pass; all eight exports completed again. The existing-output rejection path was not exercised. No tests were run.

## Final state and remaining work

The local Ghidra project and candidate pseudocode are preserved. The Rust scaffold is paused and uncommitted; the existing solo site on port 8083 was not replaced or restarted. No character database, password, client settings, or live game protocol was changed.

Next, annotate VB runtime call signatures and relevant globals, trace attack/retaliation and encounter selection into their callees, and cross-check each proposed rule against assembly. Port only verified behavior into Rust/WASM, keeping unresolved server rules explicit. Decompilation is a useful recovery step, not Windows emulation or automatic VB6-to-Rust conversion.
