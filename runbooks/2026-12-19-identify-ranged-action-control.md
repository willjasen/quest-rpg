# Identify the ranged-action control and property

## Objective and initial state

Identify the main-form controls reached through vtable getter offsets `0x5EC` and `0x5F0`, and determine what the setter at `0x8C` changes. This continues [issue #103](https://github.com/willjasen/quest-rpg/issues/103) and supports the ranged-miss analysis in [issue #95](https://github.com/willjasen/quest-rpg/issues/95).

The earlier runbook revision recorded an unavailable-client blocker. That blocker was resolved by the [issue #100 NSIS extraction fix](2026-12-19-issue-100-nsis-client-extraction.md). The archived installer is 3,407,566 bytes with SHA-256 `423f7e3875b9777244c7c69bce54a82b7b6fe866dc31a4cd059b548c78d92a6c`; the extracted client is 4,521,984 bytes with SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. These match the previously analyzed client. The installer and client were not executed.

## Actions and evidence

Read `AGENTS.md`, the [Quest decompilation guide](../docs/quest-decompilation-guide.md), and the extraction and ranged-combat runbooks. Imported the verified client into a private Ghidra 11.4.3 project using OpenJDK 21, then ran bounded, read-only analysis of the ranged handler, action re-enable routine, relevant callers and `frmMain` metadata. The private project, temporary scripts and generated reports stayed outside Git.

Ghidra metadata identifies `frmMain` object info at `0x40B20C`, its `OptionalObjectInfo` at `0x40B244`, and 224 `ControlInfo` entries beginning at `0x40B28C` with a `0x28`-byte stride. The entries at `wIndex` `0x61` and `0x62` name the controls `cmdtradedecline` and `cmdtradeaccept`, respectively.

The observed getter offsets are consistent with the VB6 control-getter layout `base + 4*wIndex`: `0x5EC - 4*0x61` and `0x5F0 - 4*0x62` both yield `0x468`. Thus the evidence maps getter `0x5EC` to `cmdtradedecline` and getter `0x5F0` to `cmdtradeaccept`. The shared base is derived from these two matching mappings; it was not independently recovered from a standalone interface definition.

The ranged handler at `0x4DB100` obtains getter `0x5EC` and calls that control's setter at `0x8C` with false. Routine `0x4D87A0` obtains getters `0x5EC` and `0x5F0`, then calls the same setter with true on both controls. These call arguments and the control names do not establish which property is being set. Setter `0x8C` could not be tied to a property name from the available metadata, and the static call sequence does not establish effects on input, visibility, rendering, timers, battle state or damage.

## Problems and limits

The installer provenance gap is resolved; the property/accessor and side-effect question is not. Runtime behavior was not observed, and no server was needed or contacted. Do not infer server-dependent mechanics or change the web version based on these UI names or static call patterns.

Issue #103 already tracks the unresolved property and side-effect work, and #95 tracks its relation to ranged misses. No additional issue was created because it would duplicate existing open acceptance criteria. Issue #104 remains the separate runtime-observation follow-up; no Quest app was launched.

## Reproduction and verification

To reproduce the source identity check without running the installer:

```sh
PRIVATE_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/quest-issue-103.XXXXXX")"
chmod 700 "$PRIVATE_ROOT"
python3 scripts/extract_legacy_nsis.py \
  archive/quest/quest-beta-4.4.1-full-installer.exe \
  --apply --output-dir "$PRIVATE_ROOT/extracted"
shasum -a 256 "$PRIVATE_ROOT/extracted/client.exe"
```

Continue only if the hash matches the value above. The analysis used Ghidra 11.4.3 with OpenJDK 21 and a private project imported from that exact client. The targeted metadata and caller-trace scripts were temporary analysis aids and are not checked in; generated project data, scripts and reports remain private. To repeat the investigation, import the hash-verified client as described in the [decompilation guide](../docs/quest-decompilation-guide.md), inspect the `frmMain` metadata addresses and fields recorded above, and cross-check the native call sites at `0x4DB100` and `0x4D87A0`. Keep Ghidra projects, generated reports and all extracted binaries outside Git.

Verified: archived installer hash/size, extracted-client hash/size, both `ControlInfo` names and indices, and the matching getter-offset base. Not verified: the setter property's name, runtime side effects, displayed miss behavior during execution, or server-dependent behavior.
