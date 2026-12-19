# Quest client decompilation and evidence guide

This is the canonical procedure for **separately authorized, bounded, offline static analysis** of the historical Quest client. Read the relevant feature plan and newer recovery records as well as this guide before decompiling or claiming native fidelity. Addresses and observations below apply **only** to the exact installed-client SHA-256 identified below. This guide describes work; it does not authorize running the client or installer, gameplay, network capture, sending responses, changing the protocol, resuming paused work, or downloading tools.

## Contents

- [Purpose and evidence boundaries](#purpose-and-evidence-boundaries)
- [Start-of-task checklist](#start-of-task-checklist)
- [Identify and preserve the source](#identify-and-preserve-the-source)
- [Prepare Ghidra and private storage](#prepare-ghidra-and-private-storage)
- [Import once, then process](#import-once-then-process)
- [GUI investigation](#gui-investigation)
- [Checked-in exporter contracts](#checked-in-exporter-contracts)
- [Review output and rejection behavior](#review-output-and-rejection-behavior)
- [PE addresses and bounded disassembly](#pe-addresses-and-bounded-disassembly)
- [VB6 metadata, COM slots and thunks](#vb6-metadata-com-slots-and-thunks)
- [BSTR literals and references](#bstr-literals-and-references)
- [Assembly and decompiler cross-checks](#assembly-and-decompiler-cross-checks)
- [Worked Armory trace](#worked-armory-trace)
- [Worked numeric and state traces](#worked-numeric-and-state-traces)
- [Troubleshooting](#troubleshooting)
- [Evidence checklist and finding template](#evidence-checklist-and-finding-template)
- [Handoff and maintenance](#handoff-and-maintenance)
- [References](#references)

## Purpose and evidence boundaries

Static decompilation reads program bytes and produces an *interpretation* of machine instructions. C-like pseudocode is neither original VB6 source nor necessarily valid, complete, or correctly typed C. Compiler optimization, runtime helpers, COM calls, indirect branches, data-flow analysis and missing type information can conceal behavior or invent apparent expressions. A successful export proves that a tool emitted output, not that every path, precision, server decision or error case is understood.

Original source recovery would require independently obtaining the original source and establishing its provenance; reconstructing a buildable project from pseudocode is a different and substantially harder task. Executing or emulating the executable, observing live behavior, and interacting with a server are separate activities requiring separate authorization and safeguards. This guide does not authorize them. Static analysis does not prove a network request succeeded or what a server did.

Keep analysis local and offline. Respect rights holders: possession, research or an archived copy does not itself grant redistribution rights. Do not upload binaries, assets, raw pseudocode, captures, settings, character data, credentials or sensitive logs to third-party services. The repository has an explicitly preserved installer; that exception does not authorize committing newly extracted files or generated reports. Keep other private research artifacts outside Git, including ignored directories. Do not inspect unrelated configuration or credentials.

## Start-of-task checklist

Before any analysis, decide what the user actually authorized:

1. In the task's isolated worktree, run `git status --short --branch`; preserve unrelated or paused changes. Identify the base revision and the current [project instructions](../AGENTS.md). Do not use another task's checkout or overwrite another analysis project.
2. Read the relevant [feature plan and roadmap](README.md), current project status, the newest applicable runbooks, this guide and the current source of any tool you intend to use. Later evidence can supersede an earlier interpretation; historical runbooks remain read-only.
3. State one bounded question, such as “what does the received item-detail handler store at form offset `0xC8`?” Identify a known entry, a small caller or consumer, and the expected artifacts. Avoid a whole-form or whole-program sweep.
4. Record the source origin, exact hash, architecture, program/project name, tool version, script revision and any provenance gaps. Review input paths, data sensitivity, script side effects, SHA guards, output paths and permissions before running anything. An output directory must be new; never overwrite a failed or partial run.
5. Set a stop condition and evidence needed: e.g. one exact handler and its producer/consumer, bounded assembly corroboration, one completed summary row, and an explicit unresolved server edge. Stop on a wrong hash, absent authorization, inaccessible source, unknown function boundary, timeout or unresolved provenance rather than expanding the scan.
6. Preserve running services, other people's work, local data and paused tasks; do not start or stop them as part of static research. If execution is separately authorized, the project permits only one Quest app at a time; this guide itself authorizes none.

## Identify and preserve the source

There are **two different artifacts**, not interchangeable:

| Artifact | Recorded identity | Provenance and limit |
| --- | --- | --- |
| Committed [Beta 4.4.1 installer](../archive/quest/quest-beta-4.4.1-full-installer.exe) | 3,407,566 bytes; SHA-256 `423f7e3875b9777244c7c69bce54a82b7b6fe866dc31a4cd059b548c78d92a6c` | An NSIS installer, not the analyzed client program. |
| Historically analyzed installed `client.exe` | SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`; PE32 x86; image base `0x400000`; 4,521,984 bytes | Byte-verified equivalent to `client.exe` extracted from the archived Beta 4.4.1 installer. |

The primary development host is an Intel MacBook Pro (`x86_64` macOS). Use macOS `shasum -a 256` for hashes, `python3` from an approved Python 3.10+ installation, and Intel-compatible Ghidra/JDK binaries. Keep projects and exports outside Git. Do not assume Apple Silicon Homebrew prefixes or ARM64 Ghidra/JDK distributions.

The [F07 provenance recheck](../runbooks/2026-12-19-f07-installer-provenance.md) obtained a matching installer CRC and identified a second archive reader failure. The repository extractor now supports the NSIS v2.0b3-era stored-block encoding, and [issue #100](../runbooks/2026-12-19-issue-100-nsis-client-extraction.md) documents the reproducible result. Extracted `client.exe` has SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`, byte-identifying it with the historically analyzed installed client. If the authorized source is unavailable or extraction has the wrong hash, stop and record the blocker. Never bypass or change an exporter's SHA guard to make it run.

When a future task explicitly authorizes inspection, point `CLIENT` to the authorized *file*, not a process or settings folder. From the repository root, for example:

```sh
CLIENT="/private/quest-source/client.exe"
shasum -a 256 "$CLIENT"
wc -c < "archive/quest/quest-beta-4.4.1-full-installer.exe"
shasum -a 256 "archive/quest/quest-beta-4.4.1-full-installer.exe"
```

Expect the exact hashes and installer size above; the client's size is not interchangeable with the installer size. Record the actual result privately, and stop on a mismatch. A matching hash establishes byte identity to the historically analyzed client, not the missing installer-to-client chain. Use a PE header/section viewer such as a compatible `objdump -x "$CLIENT"` to check machine, PE32 and image base without executing the file; avoid publishing its complete output.

## Prepare Ghidra and private storage

### Intel macOS preflight

The primary development host is an Intel x86_64 Mac. The repository does not include Ghidra or a JDK, and it must not be assumed that an existing `java` on `PATH` is suitable.

The historical environment used Ghidra 12.2 PUBLIC with JDK 25 or newer. This does not mean every Ghidra task requires those exact versions: **check the selected release's installation guide**. Ghidra 12.2 requires JDK 25 or newer, while Java 8/21 is insufficient. Java 8 may remain the output of `/usr/bin/java` or `java -version` because an old system JVM, app plugin, or explicit `JAVA_HOME` is still selected.

Run this bounded preflight before importing or tracing:

```sh
uname -m
command -v brew
brew info ghidra
java -version
/usr/bin/java -version
```

On Intel macOS, an x86_64 result is expected. If no compatible Ghidra distribution and JDK are available, stop and resolve the environment using the verified installation route below; do not substitute another decompiler, a previous Ghidra project, or runbook pseudocode. A missing Homebrew formula alone is not a blocker when the authorized official release is installed and verified.

Homebrew provides Ghidra as a formula, but `brew info ghidra` only reports formula metadata; it neither proves the formula is installed nor that its dependencies are architecture-compatible. In the verified Intel environment, `brew install ghidra` failed because the formula required an arm64-only OpenJDK 25 dependency. Do not repeatedly retry an incompatible formula or assume `brew --prefix` establishes a successful install.

The verified fallback for this host was the official Ghidra 12.2 PUBLIC release archive, whose published SHA-256 is `2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67`, plus the already installed x86_64 Homebrew OpenJDK 26.0.2.1. The release page and exact procedure are recorded in the [Intel verified-install runbook](../runbooks/2026-12-19-ghidra-intel-verified-install.md). Use an official distribution only with the user's authorization and verify its published checksum; never substitute arbitrary third-party packages.

OpenJDK formulae are commonly keg-only. Do not rely on `java -version` alone; select an installed compatible JDK explicitly:

```sh
JAVA_HOME="$(brew --prefix openjdk)/libexec/openjdk.jdk/Contents/Home"
export JAVA_HOME
export PATH="$JAVA_HOME/bin:$PATH"
"$JAVA_HOME/bin/java" -version
```

If another JDK formula is intentionally selected for the target Ghidra release, set `JAVA_HOME` to that installed JDK and verify its major version and architecture. On the verified host, `brew --prefix openjdk` selected x86_64 OpenJDK 26.0.2.1, which satisfied Ghidra 12.2's JDK 25+ requirement. Verify `file "$JAVA_HOME/bin/java"` before use.

Point `GHIDRA_HOME` at the checksum-verified Ghidra distribution and use its headless entry instead of assuming Homebrew's prefix or guessing a versioned directory:

```sh
GHIDRA_HEADLESS="$GHIDRA_HOME/support/analyzeHeadless"
test -x "$GHIDRA_HEADLESS" || {
  echo "Ghidra analyzeHeadless was not found" >&2
  exit 1
}
"$JAVA_HOME/bin/java" -version
```

The preflight must also verify the Ghidra distribution's architecture and JDK pairing where supplied. Intel macOS requires x86_64 Ghidra/JDK components; do not use an ARM-only Ghidra, JDK or native decompiler binary even if a generic project file can open. A Java 25 or 26 binary from `/usr/local/opt` must be checked with `file "$JAVA_HOME/bin/java"` before use.

On the verified Ghidra 12.2 installation, `analyzeHeadless -help` printed its usage text but returned exit status 1. Do not use that command as a zero-exit health check; verify that the launcher exists and use a successful authorized import/export as the operational check.

Stop and ask for a tool/source decision if Ghidra is absent, Java is 8/21 or otherwise below the release's minimum, `analyzeHeadless` cannot start, native decompiler components are missing, or only ARM binaries are available. If Homebrew dependencies are incompatible, use the authorized official-release/native-build procedure in the [verified Intel runbook](../runbooks/2026-12-19-ghidra-intel-verified-install.md); do not substitute a different decompiler, existing pseudocode, or a runbook address as evidence for the requested Ghidra trace.

The historical environment was Ghidra **12.2 PUBLIC** with OpenJDK 26; that release required JDK 25 or newer. Check the release-specific [Ghidra installation instructions](https://github.com/NationalSecurityAgency/ghidra/blob/master/GhidraDocs/InstallationGuide.md) and [repository releases](https://github.com/NationalSecurityAgency/ghidra/releases), since supported JDKs and command-line flags change. Verify the trusted distribution and its published checksums using your organization's process. Do not automatically download or execute arbitrary installers. Set these illustrative paths to existing local installations and an approved private workspace:

```sh
export GHIDRA_HOME="/opt/ghidra"
export JAVA_HOME="/opt/jdk"
CLIENT="/private/quest-source/client.exe"
PROJECT_ROOT="$PWD/dist/quest-decompilation/projects"
PRIVATE_ROOT="/private/quest-analysis"
OUTPUT="$PRIVATE_ROOT/exports/armory-stock-001"
"$JAVA_HOME/bin/java" -version
test -x "$GHIDRA_HOME/support/analyzeHeadless"
test -f "$CLIENT"
```

On macOS the verified Ghidra 12.2 distribution lacked native x86_64 decompiler tools. If needed, consult that release's official native-build instructions and prerequisites, then, **only with separate authorization**, build inside the trusted Ghidra installation. The wrapper must run from its Gradle project directory; running it from the Ghidra root fails:

```sh
cd "$GHIDRA_HOME/support/gradle"
./gradlew --no-daemon buildNatives
```

The verified build produced `Ghidra/Features/Decompiler/build/os/mac_x86_64/decompile` and `sleigh`. Return to the repository root before using `$PWD` in later examples. A native build may need a compatible toolchain, Gradle dependencies and network access; check the release instructions first. For the observed setup, tool versions, checksum and failure/resolution details, see the [Intel verified-install runbook](../runbooks/2026-12-19-ghidra-intel-verified-install.md).

Suggested private layout (examples only):

```text
private/quest-analysis/
  sources/             authorized source copy, unchanged
  manifests/           hashes, origin, tool versions, source revision
  logs/                one analysis and one script log per run
  exports/             new, distinct output directory per invocation
dist/quest-decompilation/projects/
  QuestClient.gpr      project and companion QuestClient.rep directory
```

Installed assets and settings, if a separately authorized task needs them, stay private and are not automatically inspected. Ghidra projects, generated C, assembly, TSVs, captures and logs must remain outside tracked files. `dist/` is Git-ignored; it is not a security boundary or permission to commit artifacts. Historically a dot-prefixed ancestor caused Ghidra project-path rejection, so the ignored non-hidden `dist/quest-decompilation/projects` project parent was used. Do not move or delete an existing project to fix a path without preserving it.

Create **parents only**, not the output directory itself:

```sh
mkdir -p "$PROJECT_ROOT" "$PRIVATE_ROOT/exports" "$PRIVATE_ROOT/logs" "$PRIVATE_ROOT/manifests"
test ! -e "$OUTPUT" || { echo "Choose a new OUTPUT; preserve the existing directory." >&2; exit 1; }
```

Use unique names for every run, including failed attempts. A private manifest should include the hash of the source and script, git revision, tool/JDK versions, command with non-secret paths, date, limits, output/log names, outcome and unresolved gaps. Do not include secrets or live client configuration.

## Import once, then process

Ghidra import and autoanalysis write a *project database*, not the input executable. Keep the original file unchanged and verify its hash before and after a separately authorized analysis. The initial operation must be allowed to persist the project if it is to be reused; `-readOnly` on an import must **not** be presented as creating a reusable saved program. Choose a new project name if the proposed project already exists. The following example imports/analyzes without running a Quest exporter:

```sh
"$GHIDRA_HOME/support/analyzeHeadless" "$PROJECT_ROOT" QuestClient \
  -import "$CLIENT" -max-cpu 2 -analysisTimeoutPerFile 300 \
  -log "$PRIVATE_ROOT/logs/import-001.log" \
  -scriptlog "$PRIVATE_ROOT/logs/import-001-script.log"
```

Expect a `QuestClient.gpr` and companion `QuestClient.rep` in the project parent and an imported program named `client.exe` **if the source basename is `client.exe`**. Confirm the actual program name, successful import and completed analysis in the log/project; a timeout or interrupted import is not a completed baseline. CPU and analysis timeout flags are version-sensitive: check the installed `analyzeHeadless` help. The analysis timeout bounds autoanalysis, not a later script's per-function decompiler timeout.

For subsequent bounded exports, reuse the analyzed project instead of rerunning autoanalysis. The following is the historical name and one explicit small selector; use distinct new output and log names:

```sh
OUTPUT="$PRIVATE_ROOT/exports/armory-stock-001"
test ! -e "$OUTPUT" || { echo "Choose a fresh OUTPUT." >&2; exit 1; }
"$GHIDRA_HOME/support/analyzeHeadless" "$PROJECT_ROOT" QuestClient \
  -process client.exe -noanalysis -readOnly -max-cpu 2 \
  -scriptPath "$PWD/scripts/ghidra" \
  -postScript QuestArmoryDispatch.java "$OUTPUT" stock \
  -log "$PRIVATE_ROOT/logs/armory-stock-001.log" \
  -scriptlog "$PRIVATE_ROOT/logs/armory-stock-001-script.log"
```

`-process client.exe` selects the exact existing program; check case and project folder/name rather than importing another copy. `-noanalysis` avoids repeating the expensive autoanalysis. `-readOnly` discards analysis-database modifications made during this processing pass; it does not prevent the script from writing its private output. Never run this concurrently with another process holding a project lock. Close a GUI session using the same project before headless processing.

## GUI investigation

If separately authorized, open the existing project and select the exact `client.exe` program, not the installer or a similarly named import. Confirm executable SHA in program metadata against the source hash. Open the listing and decompiler views; use the address/navigation control to go to a known virtual address such as `0x4AC0F0`. Menu names, hotkeys and window arrangements vary by Ghidra release: consult that version's help rather than assuming a particular label.

Inspect the *actual* function entry and body, instruction bytes, disassembly, control-flow edges and decompiled view together. A requested address inside a function is not necessarily its entry. Navigate references to and from that entry, inspect a concrete caller and callee, and follow relevant data reads **and writes**. For an indirect COM call record the offset and resolve the target using verified metadata, not a guessed control name. Record whether each observation is a direct instruction, Ghidra inference or hypothesis.

If the database has no function at a known address, inspect nearby instructions and incoming control flow first; do not blindly create a function or expand its body. Analysis-only annotations may be necessary for a verified unusual return, but must be documented and reversible. GUI edits can persist in the project; work in a deliberately chosen copy when preservation matters. Do not patch the binary bytes. No GUI operation was exercised for this documentation task.

## Checked-in exporter contracts

Read the current Java source immediately before an authorized run; examples are not a substitute for its guards. All four scripts require the installed-client SHA above and reject existing outputs. They are Ghidra scripts: running them executes Java **in Ghidra**, not the client. Their result files and project changes can contain sensitive reverse-engineering material.

| Script | Arguments following script name | Scope, bounds and output |
| --- | --- | --- |
| [`QuestDecompile.java`](../scripts/ghidra/QuestDecompile.java) | `OUTPUT` | Current source lists **103** labeled candidates, including the chest equip helper, equipment aggregate caller, stat-refresh predecessor, equipment-name consumer and its callers, pending-flag write candidates and unequip-action callers; 69 was the earlier building-services milestone. Uses the containing function, not necessarily an exact entry; 60 seconds per function. Writes `LABEL.c`, `summary.tsv`, `references.tsv`, `global_references.tsv`, `main_method_slots.tsv`. It has no Armory-style 8,192-byte cap. |
| [`QuestArmoryFollowup.java`](../scripts/ghidra/QuestArmoryFollowup.java) | `OUTPUT` | Six exact entries: item detail `0x49CBA0`, player item detail `0x49C1D0`, quantity available `0x49BBB0`, quantity unavailable `0x49BCE0`, controls `0x4AFAB0` and `0x4AFB60`. Writes completed `LABEL.c`, summary, incoming, outgoing, globals and indirect-call TSVs. |
| [`QuestArmoryDispatch.java`](../scripts/ghidra/QuestArmoryDispatch.java) | `OUTPUT SELECTOR` | Explicit bounded selector required. Writes completed `LABEL.c`, existing-instruction `LABEL.asm`, `summary.tsv`, `strings.tsv`, `incoming.tsv`, `outgoing.tsv`, `globals.tsv`, `indirect_calls.tsv`. |
| [`QuestSaleLiteralRefs.java`](../scripts/ghidra/QuestSaleLiteralRefs.java) | `OUTPUT` | Six exact BSTRs in `[0x414000, 0x430000)`, `literal_refs.tsv` and `LITERAL-ADDRESS.asm` existing-instruction contexts within roughly `0x70` bytes of each instruction reference. No summary file. |

Followup and Dispatch use exact existing entries, an 8,192-byte body cap and 120 seconds per decompilation, without retries. Followup writes a false summary row and continues on a missing entry; Dispatch throws on a missing entry. Either throws on an oversized body. The Dispatch selectors below are fixed sets in the checked-in source:

| Selector | Exact entry addresses |
| --- | --- |
| `stock` | `0x4AC0F0`, `0x4AE6E0` |
| `core` | `0x4B15C0`, `0x4B1C90`, `0x4B1F00`, `0x4C0EF0`, `0x49BE80`, `0x4B0CD0` |
| `edges` | `0x4E3C20`, `0x485800`, `0x485BB0`, `0x4673F0` |
| `sales` | `0x498510`, `0x497FB0`, `0x498260` |
| `sale-ui` | `0x4863E0` |
| `completion` | `0x4C3420`, `0x4C4D20` |
| `completion-items` | `0x486B70`, `0x489A30`; the first label is neutral, not a proven equipment refresh |

There is no default or whole-dispatch selector. To choose another exporter, use the same headless command and replace only the post-script line, for example:

```sh
-postScript QuestArmoryFollowup.java "$OUTPUT"
-postScript QuestSaleLiteralRefs.java "$OUTPUT"
-postScript QuestDecompile.java "$OUTPUT"
```

Each line is an alternative argument line **inside** the full command, not a standalone shell command. Assign a different nonexistent `OUTPUT` and unique logs each time.

`QuestDecompile` checks `frmMain` metadata and all ordinary thunks, applies numeric helper signatures, two checked shared-return overrides and analysis-only function definitions for two tile predicates and a Mining wrapper. These modify the in-memory Ghidra program database; `-readOnly` processing discards them, not the output files. It checks continuation instructions and relevant imports; an early exception can occur after creating output but before summary creation. It disposes its decompiler in a `finally` block after opening it.

Followup/Dispatch dispose their decompiler and write accumulated TSVs in `finally` after entering their processing block, so a thrown error may leave partial tables. Sale literal scanning can leave partial assembly output before its final TSV is written. They do not perform the general exporter's numeric annotations. Preserve the partial output and logs rather than treating cleanup as a complete run.

Historical milestones reported 69 completed candidates; later source contains 86. [F07's first saved revision](../runbooks/2026-12-19-f07-armory-decompilation.md) reported interrupted/pending validation; the [subsequent panel record](../runbooks/2026-12-19-f07-native-armory-panel.md) documents direct runs of six Followup targets, Dispatch `sales`, `completion-items`, `stock`, literal discovery and selector rejection. The [provenance recheck](../runbooks/2026-12-19-f07-installer-provenance.md) separately reports `stock`. These results do not prove every selector or later source revision was validated. Compare the recorded script revision to the actual source for each claim.

## Review output and rejection behavior

Inspect logs and `summary.tsv` **first**, when the chosen exporter produces it. General summary columns are `candidate`, `requested_address`, `function_entry`, `completed`, `message`: a containing entry can differ from the requested address. Followup uses `label`, `entry`, `completed`, `body_bytes`, `error`; Dispatch uses `label`, `entry`, `completed`, `bytes`, `error`. Count expected rows and check each entry, `completed` flag, message and body size. An absent row, false result, timeout, error, missing output, unexpected body or interrupted run means incomplete evidence, even if other files exist. A successful headless process exit may coexist with a script exception: inspect **both** headless and script logs. The literal exporter instead prints counts and writes `literal_refs.tsv`; check its log and expected report explicitly.

General `references.tsv` maps candidates and function entries to reference origin/type and containing caller; `global_references.tsv` maps selected global address to origin/type and containing function. These are direct database references only. `main_method_slots.tsv` records procedure index, visibility, surviving public name, vtable offset, thunk and native entry. Armory `incoming.tsv` records reference origin/type/caller, `outgoing.tsv` call origin/target/callee (Followup also records type), `globals.tsv` selected direct memory references, and `indirect_calls.tsv` instructions without resolved call flows. Dispatch `strings.tsv` records label, instruction, BSTR address and text. Literal columns identify literal, BSTR, reference origin/type, containing function/body size and instruction. Blank, `unknown`, missing or non-instruction references are not proof of no caller or no write.

For a future separately authorized validation, use a **disposable private project**, a deliberately wrong-source project and unique nonexistent output paths. Record the source revision, logs and filesystem state:

1. A wrong SHA must raise the guard error and leave the proposed output absent. Do not import unknown or unauthorized files just to perform this check.
2. For an existing directory, put a harmless private sentinel in it, invoke each relevant exporter with that path, and verify an error and unchanged sentinel; never use an actual evidence directory for this check.
3. With the correct source, invoke Dispatch once with a new output and no selector, then with another new output and an unknown selector. Verify each argument error in logs and both paths absent. A zero headless exit is not acceptance.
4. For a valid bounded run, check all expected rows and artifacts, false/error flags, cap, script log and source hash. These checks verify a contract, not behavior. Preserve all output, including failure evidence.

For example, after preparing the already analyzed correct and wrong-source projects separately, the following performs Dispatch rejection checks only. Set `WRONG_PROJECT` and `WRONG_PROGRAM` to the actual names of the authorized, previously imported wrong source. Do not execute this example in the present documentation task:

```sh
WRONG_PROJECT="WrongSource"
WRONG_PROGRAM="other-client.exe"
REJECT_ROOT="$PRIVATE_ROOT/exports/rejection-check-001"
test ! -e "$REJECT_ROOT" || { echo "Choose a new rejection-check root." >&2; exit 1; }
mkdir -p "$REJECT_ROOT/existing"
printf 'preserve this sentinel\n' > "$REJECT_ROOT/existing/sentinel.txt"

run_rejection() {
  case_name="$1"; project="$2"; program="$3"; shift 3
  "$GHIDRA_HOME/support/analyzeHeadless" "$PROJECT_ROOT" "$project" \
    -process "$program" -noanalysis -readOnly \
    -scriptPath "$PWD/scripts/ghidra" \
    -postScript QuestArmoryDispatch.java "$@" \
    -log "$PRIVATE_ROOT/logs/rejection-001-$case_name.log" \
    -scriptlog "$PRIVATE_ROOT/logs/rejection-001-$case_name-script.log" \
    || printf 'Nonzero headless status for %s; inspect logs.\n' "$case_name"
}
run_rejection missing QuestClient client.exe "$REJECT_ROOT/missing"
run_rejection unknown QuestClient client.exe "$REJECT_ROOT/unknown" not-a-selector
run_rejection existing QuestClient client.exe "$REJECT_ROOT/existing" stock
run_rejection wrong "$WRONG_PROJECT" "$WRONG_PROGRAM" "$REJECT_ROOT/wrong" stock
test ! -e "$REJECT_ROOT/missing" && test ! -e "$REJECT_ROOT/unknown" &&
  test ! -e "$REJECT_ROOT/wrong" && echo "New rejection outputs absent"
cat "$REJECT_ROOT/existing/sentinel.txt"
```

Inspect the four distinct headless and script logs for the respective argument, selector, existing-output and SHA errors. Confirm the sentinel text and directory contents are unchanged; a missing program or project is not a successful SHA-guard check. Repeat equivalent wrong-source and existing-directory checks for the other three scripts using their actual argument contracts. The final `test` and `cat` do not establish that the expected exceptions occurred; logs are required.

No such checks were run for this documentation task.

## PE addresses and bounded disassembly

For a PE section, `RVA = VA - image_base`; here the historical image base is `0x400000`. To map a file-backed RVA, first find the section whose virtual address range contains it, then compute `delta = RVA - section.VirtualAddress` and `file_offset = section.PointerToRawData + delta`. Read only if `delta` and the *entire* requested length fall within `SizeOfRawData` and the actual file. Virtual size can exceed raw size: the virtual-only tail/BSS has no corresponding file bytes. Raw padding and virtual size can also differ in the other direction; check the actual section bounds and loader mapping, not just arithmetic. Reject overflow, a cross-section read or a partial read. Do not assume a universal VA-to-file constant.

Use PE section headers and a bounded hex reader when examining a specific metadata field or literal. Avoid a full section/resource dump; historical `objdump -s` ignored requested COFF bounds. For an already identified instruction boundary, a bounded disassembly example is:

```sh
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4805d0 --stop-address=0x48077e "$CLIENT"
```

The start is the historical ratio-helper entry; stop is exclusive. Tool variants differ, so verify their options and displayed addresses against Ghidra. For a different question first find a verified entry or preceding instruction in the listing, then set the smallest useful range. Starting in the middle of an x86 instruction can decode convincing garbage; do not interpret it as a new routine. For relative jumps, sign-extend the encoded displacement and add it to the address *after* the instruction, not its start.

## VB6 metadata, COM slots and thunks

The exact historical client imports `MSVBVM60.DLL` despite the `VB5!` metadata signature. Entry `0x4050D0` pushes header `0x4059E0`; project info is `0x405BDC`. These are native VB metadata observations, not recovered source. Use the [VB6 file-format reference](https://sandsprite.com/vbdec/VB6_FileFormat_Spec.html) as background, then check every pointer and size in this binary.

For this exact hash, `frmMain` object info is `0x40B20C`; its object pointer is at info `+0x18`, with 212 methods and name-pointer array `0x4142EC`. The private descriptor is read at info `+0x0C`; its public-prototype-table pointer is at descriptor **`+0x18`, not `+0x14`**, and resolves to `0x4491A8`. The general exporter validates these values before writing slots. Public method names and prototype slots survive; null name pointers indicate unnamed/private entries, including event entries. They are not original private control names.

The `frmMain` `OptionalObjectInfo` is at `0x40B244`; its 224-entry `ControlInfo` table begins at `0x40B28C` with a `0x28`-byte stride. The `wIndex` and name pointer in entries `0x61` and `0x62` identify `cmdtradedecline` and `cmdtradeaccept`. In the ranged call sites, getter offsets `0x5EC` and `0x5F0` each imply the same control-getter base when subtracting four bytes per index (`0x468`). This paired slot arithmetic corroborates the serialized names, but is not an independent interface definition. The separate setter slot `0x8C` remains unidentified: its call arguments and nearby control metadata do not establish the property name or runtime side effects. See the [ranged-control evidence record](../runbooks/2026-12-19-identify-ranged-action-control.md).

Derive the private slot base from the highest validated public prototype offset plus four: historically `0x7E8`. Enumerate **all** unnamed entries in order, including private/event entries; omitting events shifts later ordinals. For ordinary procedures `i = 1..211`, the historically checked thunk starts at `0x41311A + 13*i`; verify its expected bytes and `E9` opcode before decoding. Its signed 32-bit displacement begins at thunk `+9`; target is `thunk + 13 + sign_extended_disp32`. Procedure zero has a nonstandard first stub and remains unresolved; do not force it into this formula.

Independently cross-check all four recorded anchors: `0x934 -> 0x4B6FB0`, `0x938 -> 0x4B7480`, `0xA60 -> 0x4CBEC0`, and `0xA64 -> 0x4CBF40`. A mismatch invalidates the derived table for that source/analysis. Slot arithmetic is evidence of a target, not proof of a private label, control getter identity or event binding. Corroborate public names, private inferred labels, getter offsets and event bindings separately using prototypes, caller instructions, serialized form metadata and consumers. See [building services recovery](../runbooks/2026-12-19-building-services-recovery.md).

## BSTR literals and references

A BSTR pointer conventionally points at UTF-16LE text, with a preceding four-byte little-endian **byte** length. Validate the pointer and preceding length against the correct mapped, readable region; require a nonnegative, bounded, even byte count and a complete read before decoding. Do not assume null termination, confuse bytes with characters or accept a prefix/substring as an exact match. A readable string is a lead, not a reachable action, successful protocol exchange or price.

The bounded sale example searches exactly `31`, `31:`, `36`, `36:`, `37`, `37:` in the fixed pool `[0x414000, 0x430000)`. The checked-in script validates each exact length and UTF-16LE byte sequence, checks the entire pool read, lists references and saves existing-instruction context near each reference. Its output can miss references absent from Ghidra's database; candidate counts are not counts of reachable handlers. Inspect a reference's containing function, branch gates, caller, sent value and separate consumer. This is not permission to dump all resources or strings.

## Assembly and decompiler cross-checks

- Match actual calling convention, stack cleanup, register storage and `ByRef` arguments to the instructions. `AX` is 16 bits, `EAX` 32; check sign extension, signed comparisons and stores. An `int *` pseudocode index `0x32` represents byte offset `0xC8` only if its actual element width is four; verify the native displacement.
- Track Float32 stores, Float64 operands and x87 `ST0` separately. Currency is signed fixed point in the observed runtime; `__vbaFpCy` returns a compound `EDX:EAX` value, not just EAX. `__vba*` functions can convert, allocate, throw or erase data; their names do not prove a generic host-language cast. Read actual instructions/runtime evidence for rounding, overflow, error paths and compatibility branches.
- Distinguish memory reads from writes and inspect the producer and consumer. Direct references can miss indirect writes, aliases, overlapping globals and descriptor-based operations. Do not infer a complete state lifecycle from a selected global-reference report.
- `PUSH continuation; ... RET` can implement a shared return rather than an ordinary return. Check the pushed address, `RET`, continuation instructions and function body before any analysis-only flow override. The general exporter checks two such flows; do not extrapolate to other functions or patch bytes.
- Recover helper signatures, call order, RNG state and seeding from actual instructions and relevant runtime evidence. A mathematical-looking expression or generic `Math.random()` is not proof of identical numeric/RNG behavior.

## Worked Armory trace

This is a **historical, exact-installed-SHA bounded trace**, not a fresh run or complete transaction specification. Start with the [F07 transaction record](../runbooks/2026-12-19-f07-armory-decompilation.md), then its [validated panel](../runbooks/2026-12-19-f07-native-armory-panel.md) and [provenance update](../runbooks/2026-12-19-f07-installer-provenance.md). Check newer feature evidence before claiming current status.

1. Entry `0x4AC0F0` passes `open_store` to send helper `0x478FA0`. Inbound `store` dispatches through form slot `0x7A0` to stock loader `0x4AE6E0`, which distributes supplied text into ten categories. Requesting stock is not a local catalog.
2. Inbound `30` dispatches via slot `0x780` to item parser `0x49CBA0`. Its incoming Cost is converted and stored as unit cost at form `+0xC8`. Confirm the native displacement, not just a typed C index.
3. Purchase handler `0x4B0CD0` uses types `18` potions, `19` weapons and `20` armor; after capacity/funds checks and confirmation, it locally debits before sending. This is an optimistic client action, not server acceptance.
4. Exact literal references lead to these complete quote initiators:

| Item | Entry | Private slot | Item-name global | Getter disabled | Bare request |
| --- | --- | --- | --- | --- | --- |
| Weapon | `0x498510` | `0x8B0` | `0x4EF484` | `0x64C` | `31` |
| Armor | `0x497FB0` | `0x8A8` | `0x4EF43C` | `0x648` | `36` |
| Flask | `0x498260` | `0x8AC` | `0x4EF460` | `0x644` | `37` |

Each rejects the exact `0` name sentinel and names containing `Rare`, asks for confirmation, and only on Yes disables its corresponding control before sending the bare request. Exact substring case behavior remains unresolved. Independently recovered inbound `31`/`36`/`37` branches display a received offer and require a **second** Yes to send `31:1`/`36:1`/`37:1`. These stages are consistent with quote and acceptance but do not prove request identity, quote lifetime, price formula, item removal, success acknowledgment, rollback, or control re-enable.

General inbound command `76` and `travelbag`/`load_backpack` state replacements are not correlated transaction callbacks. Bounded installed assets and routines yielded no provenance-backed local catalog; this does not prove storage or calculation is server-only everywhere. Missing authoritative data is a blocker, not permission to invent it.

## Worked numeric and state traces

**Numeric/control flow:** the historical random helper at `0x4612F0` uses actual arithmetic at `0x461331`-`0x46134F` consistent with `Int((maximum - minimum + 1) * Rnd()) + minimum`; the final integer is loaded at `0x461377`. A pushed continuation and shared `RET` at `0x461373` lead to `0x461374`. Initial pseudocode missed the epilogue; the exporter checks the push and return before adding an analysis-only edge. Compare native instructions, signature and post-annotation output; do not infer seeding, rounding edge cases or identical RNG state. See [combat recovery](../runbooks/2026-12-19-quest-combat-decompilation.md) and [attack recovery](../runbooks/2026-12-19-quest-attack-recovery.md).

**Producer/consumer correction:** an early candidate described `0x4D8990` as damage dispatch, but native instructions show it writes sign-extended input to gauge `0x4EF418` and updates a control; the scheduler at `0x4DD420` consumes and increments that gauge. Likewise, the ratio helper's word `0x4EF326` was initially treated too generically. Character-record parsing stores the second base attribute there at `0x484EA7`; later original display/label evidence corroborated DEX. These independent producer/consumer checks corrected a plausible name, without proving all state or timing semantics. See [combat recovery](../runbooks/2026-12-19-quest-combat-decompilation.md), [attack recovery](../runbooks/2026-12-19-quest-attack-recovery.md) and [enemy-turn recovery](../runbooks/2026-12-19-quest-enemy-turn-recovery.md).

As another lifecycle check, the [restart record](../runbooks/2026-12-19-quest-restart-recovery.md) distinguishes the allocation descriptor `0x4EF848` from its data pointer `0x4EF854`: descriptor-based `__vbaErase` can be missed by searches for the data pointer alone. Findings are version-bound, not an exhaustive game specification.

## Troubleshooting

| Symptom | Bounded response |
| --- | --- |
| `java -version` prints 1.8 or Java 8 | Java 8 is a legacy system JVM and not sufficient for Ghidra 12.2. Select a verified x86_64 JDK 25+ with `JAVA_HOME` and `PATH` explicitly; the observed host used its existing Homebrew OpenJDK 26. Do not set a Java 8 `JAVA_HOME` and call the decompiler. |
| `GHIDRA_HOME` unset or `support/analyzeHeadless` missing | Verify the authorized installation path and architecture; do not infer installation from `brew info`. On the observed Intel host, use the authorized checksum-verified release/native-build route or stop for the user's tool decision. |
| Homebrew's Ghidra formula has an incompatible dependency | `brew info` is not proof that the formula can install on this architecture. The observed Intel host's formula required arm64 OpenJDK 25; use the checksum-verified official release/native-build route in the [Intel setup runbook](../runbooks/2026-12-19-ghidra-intel-verified-install.md) if authorized. |
| `analyzeHeadless -help` prints usage but exits 1 | This is the observed Ghidra 12.2 behavior; do not treat the help command's exit status as an installation failure. Verify the executable path and architecture, then use a successful authorized import/export. |
| JDK rejected | Check the selected release's required JDK, `JAVA_HOME` and `java -version`; do not assume historical JDK 26 is required by every release. Verify an x86_64 JDK on Intel macOS. |
| macOS decompiler native executable missing | Check the release installation guide and native-build prerequisites; only then consider the separately authorized `buildNatives` procedure above, from `$GHIDRA_HOME/support/gradle/`. |
| Project path rejected due to hidden ancestor | Use a new project under the ignored non-hidden project parent described above; preserve the old project and private evidence. |
| Program/project not found or locked | Verify the `.gpr`/`.rep` pair, project parent, case, internal program name and active Ghidra process. Close the other legitimate owner; do not delete lock files or overwrite a live project. |
| Missing function or incorrect boundary | Confirm the exact address and source hash, inspect surrounding instructions and references, and check analysis completed. A missing exact entry differs from a containing function. Do not blindly create or force boundaries. |
| Wrong hash or source provenance | Stop, record actual hash and source limitation. Do not alter the guard or relabel installed evidence as extracted archive evidence. |
| Existing output or bad selector | Preserve it, choose a new output, use one of the explicit selectors, and inspect script logs. Never remove prior evidence to rerun. |
| Partial read, missing table or timeout | Check mapped file/region bounds, full read lengths, summary rows and logs. Preserve partial output; narrow the question rather than silently accepting it. |
| Exit status zero but script failed | Read the headless **and** script logs and expected artifacts; Ghidra can report script errors with a successful process exit. |
| Noisy pseudocode, wrong types or missing return | Check instruction widths, actual flow, runtime helpers and documented analysis annotations. Treat unresolved indirect writes/error paths as unknown. |
| Results differ from prior record | Record script hash, repository revision, Ghidra/JDK versions and project identity; Ghidra may compile a different or stale script copy. Inspect `-scriptPath` and logs before rerunning. |

Do **not** rerun whole-function decompilation of dispatcher `0x46C3C0` or main event `0x49D710`: each was roughly 51 KB and previously timed out after 120 seconds. Instead inspect a known instruction-aligned assembly context or literal reference, then follow a concrete small caller/callee with explicit bounds.

## Evidence checklist and finding template

Before reporting a rule:

- [ ] Authorized question, source provenance and exact hash are recorded; a mismatch or unresolved installer linkage is stated.
- [ ] Tool, JDK, script revision, project/program, command, limits and private artifact/log references are reproducible.
- [ ] Entry and body are verified; output is complete, errors and both logs reviewed, and the assembly supports the interpretation.
- [ ] Relevant producer, consumer, indirect calls/writes, widths, runtime helpers and error/alternate paths are checked or explicitly unknown.
- [ ] Client-side observations are separated from server-side outcomes, fixtures, assumptions and browser adaptations.
- [ ] Missing catalog, server data, acknowledgement or numeric contract is a fidelity blocker; absence in a bounded search is not proof of absence everywhere.

Use this compact template in a task's current runbook or feature record, without committing raw artifacts:

```text
Question and scope:
Source origin, SHA-256, architecture; installer/client correlation:
Repository revision, script hash, Ghidra/JDK version, project/program:
Entry, relevant addresses, bounds; private artifact and log references:
Observed assembly:
Decompiler output and analysis-only annotations:
Interpretation and supported rule:
Producer/consumer or independent corroboration:
Unresolved paths, widths, indirect writes, server/data and provenance:
Next bounded action or stop reason:
```

Call behavior native-faithful only for the specified source/version and scope when provenance, relevant routines, assembly, producer/consumer, numeric/control-flow semantics and applicable external data are sufficiently established. If a necessary edge cannot be verified, explicitly label that edge provisional; compilation, an exact string, a plausible label or a passing export is insufficient.

## Handoff and maintenance

Keep private sources, projects, failed/partial runs, generated outputs and logs with hashes and a manifest for reproducibility. Share only appropriately authorized distilled findings and safe reproducible tools; never commit credentials, captures, executable extracts, raw C/assembly/TSV or project databases. Review `git status`, stage only task-owned paths, inspect staged changes and exclude sensitive data. Never use blanket staging or fabricate validation.

Create the current task's dated runbook when required; preserve older runbooks unchanged. Update the root README, relevant feature plan, `docs/README.md`, `scripts/README.md` and `runbooks/README.md` when their subjects change. Record what was actually checked, what was not run and the next bounded stop or evidence gap. Do not resume gameplay, server operations or paused migrations merely because this procedure exists.

## References

- [Current script index and bounded exporter invocation](../scripts/README.md#bounded-armory-recovery-exporters)
- [Initial Ghidra assessment](../runbooks/2026-12-19-quest-decompilation.md), [combat](../runbooks/2026-12-19-quest-combat-decompilation.md), [attack](../runbooks/2026-12-19-quest-attack-recovery.md), [enemy turns](../runbooks/2026-12-19-quest-enemy-turn-recovery.md), [progression](../runbooks/2026-12-19-quest-progression-recovery.md), [restart](../runbooks/2026-12-19-quest-restart-recovery.md), and [building services](../runbooks/2026-12-19-building-services-recovery.md)
- [F07 decompilation](../runbooks/2026-12-19-f07-armory-decompilation.md), [panel validation](../runbooks/2026-12-19-f07-native-armory-panel.md), [installer provenance](../runbooks/2026-12-19-f07-installer-provenance.md), and [pricing boundary](../runbooks/2026-12-19-armory-pricing-boundary.md)
- [Ghidra installation guide](https://github.com/NationalSecurityAgency/ghidra/blob/master/GhidraDocs/InstallationGuide.md) and [VB6 file-format background](https://sandsprite.com/vbdec/VB6_FileFormat_Spec.html)
