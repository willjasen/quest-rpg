# Ghidra 12.2 Intel verified installation

## Objective and initial state

Record the Ghidra setup that worked for the authorized Beta 4.4.1 client analysis on the Intel macOS host. This supersedes the Homebrew installation and root-level native-build command in the older [Intel Mac setup notes](2026-12-19-ghidra-macos-intel.md) for this environment, and is reflected in the [canonical decompilation guide](../docs/quest-decompilation-guide.md). It does not authorize downloading tools or building native components for a future task.

The host was `x86_64`. `/usr/bin/java` was legacy Java 8, while Homebrew OpenJDK `26.0.2.1` was already installed and x86_64. `brew install ghidra` failed because the formula's required OpenJDK 25 dependency was arm64-only. `brew info ghidra` did not reveal that the formula could not be installed compatibly.

## Actions and working procedure

1. Use the official [Ghidra 12.2 release](https://github.com/NationalSecurityAgency/ghidra/releases/tag/Ghidra_12.2_build), not a third-party mirror. Its published release SHA-256 was `2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67`. Verify the downloaded archive before extraction:

   ```sh
   GHIDRA_ARCHIVE="/private/path/to/official-ghidra-12.2.zip"
   EXPECTED_GHIDRA_SHA256="2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67"
   printf '%s  %s\n' "$EXPECTED_GHIDRA_SHA256" "$GHIDRA_ARCHIVE" | shasum -a 256 -c -
   ```

   Keep the archive and extracted installation outside Git. After the checksum passes, extract into a private tools directory and point `GHIDRA_HOME` at the release folder:

   ```sh
   GHIDRA_INSTALL_ROOT="/private/path/to/tools"
   mkdir -p "$GHIDRA_INSTALL_ROOT"
   unzip -q "$GHIDRA_ARCHIVE" -d "$GHIDRA_INSTALL_ROOT"
   GHIDRA_HOME="$GHIDRA_INSTALL_ROOT/ghidra_12.2_PUBLIC"
   export GHIDRA_HOME
   test -x "$GHIDRA_HOME/support/analyzeHeadless"
   ```
2. Select the already installed x86_64 Homebrew JDK. Ghidra 12.2 requires JDK 25 or newer; Java 8 and 21 do not qualify. Confirm the formula and binary rather than assuming a prefix exists:

   ```sh
   brew list --versions openjdk
   JAVA_HOME="$(brew --prefix openjdk)/libexec/openjdk.jdk/Contents/Home"
   export JAVA_HOME
   export PATH="$JAVA_HOME/bin:$PATH"
   "$JAVA_HOME/bin/java" -version
   file "$JAVA_HOME/bin/java"
   ```

   On the verified host this reported OpenJDK `26.0.2.1` and a Mach-O x86_64 executable. Do not rely on the system `java` selection.
3. The official Ghidra distribution lacked macOS x86_64 decompiler binaries. After consulting the release's native-build instructions and with separate authorization, build them inside the trusted installation. The first attempt from the Ghidra root failed because it is not the Gradle project directory. The working command was:

   ```sh
   cd "$GHIDRA_HOME/support/gradle"
   ./gradlew --no-daemon buildNatives
   ```

   This produced `Ghidra/Features/Decompiler/build/os/mac_x86_64/decompile` and `sleigh`. The wrapper may need network access for Gradle dependencies; do not run it automatically or bypass release prerequisites.
4. Verify the installation using its actual paths:

   ```sh
   test -x "$GHIDRA_HOME/support/analyzeHeadless"
   file "$GHIDRA_HOME/Ghidra/Features/Decompiler/build/os/mac_x86_64/decompile"
   file "$GHIDRA_HOME/Ghidra/Features/Decompiler/build/os/mac_x86_64/sleigh"
   ```

   `analyzeHeadless -help` printed its usage text but returned status 1 on this installation, so it was not used as a zero-exit health check. The launcher and native binaries were verified, and Ghidra imported and analyzed the extracted Beta 4.4.1 `client.exe` with SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`; the corrected checked-in exporter then completed successfully. Project databases, logs and pseudocode remained in private locations outside Git.

## Reuse and limits

- For future environments, first inspect installed Homebrew formulae and architectures. Use Homebrew only if its Ghidra and JDK dependencies are compatible; otherwise follow the authorized official-release path and verify the release's published checksum.
- Do not assume the release archive contains native decompiler binaries. Follow that exact release's native build guide, build only when needed and separately authorized, and run Gradle from `$GHIDRA_HOME/support/gradle/`.
- Record the source hash, Ghidra/JDK versions, archive checksum, commands, script revision and private project/output paths. Keep sources, projects, generated decompiler outputs and logs outside Git.
- If tool setup or native compilation is unavailable, stop and report it. Do not substitute another decompiler, existing pseudocode or an old runbook trace for new Ghidra evidence.
