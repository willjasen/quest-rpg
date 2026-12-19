# Intel Mac Ghidra and JDK setup

## Objective

Make Ghidra setup explicit for the primary Intel x86_64 macOS development host and prevent a task from substituting another decompiler or runbook notes when Ghidra is unavailable.

## Why Ghidra may be absent

The repository contains Ghidra exporter Java sources, but it does not vendor Ghidra or a JDK. Ghidra is also not guaranteed to be discoverable by `PATH`, the Applications folder or `/opt/ghidra`.

In the observed Intel Mac environment:

- `uname -m` reports `x86_64`.
- `/usr/bin/java` reports Java 8 (`1.8.0_513`).
- `java -version` is therefore not evidence of a Ghidra-compatible JDK.
- `/usr/libexec/java_home -V` exposes only the legacy Java 8 installation.
- Ghidra 12.2 is available as a Homebrew formula, but is not installed.
- Homebrew OpenJDK 25 and the current OpenJDK 26 formula are available for Intel macOS; the formulae are often keg-only and not selected automatically.

Java 8 or Java 21 cannot satisfy Ghidra 12.2's JDK 25+ requirement. Java 26 is known to have been used by a historical Ghidra 12.2 environment, but the selected Ghidra release's installation guide remains authoritative.

## Preflight

Do not begin import or decompilation until all checks pass:

```sh
test "$(uname -m)" = "x86_64" || {
  echo "Unexpected architecture; use an explicit Intel-compatible toolchain" >&2
  exit 1
}
command -v brew || {
  echo "Homebrew is unavailable" >&2
  exit 1
}
brew info ghidra

JAVA_HOME="$(brew --prefix openjdk@25)/libexec/openjdk.jdk/Contents/Home"
export JAVA_HOME
export PATH="$JAVA_HOME/bin:$PATH"

"$JAVA_HOME/bin/java" -version
file "$JAVA_HOME/bin/java"

GHIDRA_HEADLESS="$(
  find "$(brew --prefix ghidra)" -type f \
    -name analyzeHeadless -perm -111 -print -quit
)"
test -n "$GHIDRA_HEADLESS" || {
  echo "Ghidra analyzeHeadless was not found" >&2
  exit 1
}
test -x "$GHIDRA_HEADLESS"
"$GHIDRA_HEADLESS" -help >/dev/null
```

The `find` step is required because Ghidra's installation layout can be versioned or release-dependent. Do not assume `/opt/ghidra/support/analyzeHeadless` exists.

## Installing with Homebrew

Homebrew provides Ghidra 12.2 as a formula. It does not provide a `ghidra` cask by default:

```sh
brew install ghidra
```

At the checked repository environment, `brew info ghidra` reports Ghidra 12.2 and lists `openjdk@25` as a required dependency, so installing the Ghidra formula also brings in the compatible JDK. Installing `openjdk@25` separately is not required by the Ghidra formula. It can be useful for explicit JDK management, but it remains keg-only.

If the target Ghidra release requires a different JDK, select that supported JDK instead. Keg-only formulae do not update `/usr/bin/java` or `/usr/local/bin/java` automatically. Set `JAVA_HOME` and `PATH` as above, and verify `"$JAVA_HOME/bin/java" -version` rather than relying on the legacy system command.

This is not an instruction to download or execute an arbitrary Ghidra installer. For an official release, verify the trusted distribution and published checksum using the user's/organization's process before use.

## When setup is blocked

Stop and report the environment result if:

- Ghidra is absent or `analyzeHeadless` cannot be located.
- Java is 8/21 or otherwise below the target Ghidra release minimum.
- `JAVA_HOME` still points to an old JDK or app plugin.
- Only ARM/Apple-Silicon Ghidra/JDK components are available on the Intel host.
- Ghidra-native components cannot be found or built as authorized.
- The source hash or Ghidra/JDK/script version cannot be recorded.

Do not proceed by:

- substituting objdump, Cutter, Radare2 or any other decompiler;
- copying decompiled output from an existing runbook;
- treating historical addresses or pseudocode as this task's Ghidra trace;
- changing an executable SHA guard;
- attempting to execute the archived installer or client.

The correct handoff is a tool-blocked status plus the exact preflight output, selected Java 25/26 path, missing Ghidra path, architecture and source hash. If the user wants to continue, their decision is needed to install or authorize Ghidra and the JDK.

## Verification

- `uname -m` is `x86_64`.
- `JAVA_HOME/bin/java -version` reports JDK 25+ and an x86_64 runtime.
- `brew info ghidra` or the official release identifies Ghidra 12.2 PUBLIC or the selected release.
- `find` discovers an executable `analyzeHeadless`.
- `analyzeHeadless -help` succeeds.
- The exact client hash, Ghidra/JDK versions and private project/output paths are recorded.

See [the canonical setup section](../docs/quest-decompilation-guide.md#prepare-ghidra-and-private-storage) and [issue #117](https://github.com/willjasen/quest-rpg/issues/117).
