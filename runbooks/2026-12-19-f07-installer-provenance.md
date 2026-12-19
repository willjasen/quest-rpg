# F07 archived installer provenance

## Objective and initial state

Continue [Armory issue #26](https://github.com/willjasen/quest-rpg/issues/26) after PR #52 merged. Fetch and merge `origin/main`, read `AGENTS.md`, and check the archived installer rather than treating the feature plan as native evidence. The branch fast-forwarded to `814d91e`; no conflicts or local changes existed.

Read the [native panel recovery](2026-12-19-f07-native-armory-panel.md), [transaction recovery](2026-12-19-f07-armory-decompilation.md), and [initial binary recovery](2026-11-13-quest-client-reverse-engineering.md).

## Actions and verification

- SHA-256 of `archive/quest/quest-beta-4.4.1-full-installer.exe`: `423f7e3875b9777244c7c69bce54a82b7b6fe866dc31a4cd059b548c78d92a6c`.
- Ran `python3 scripts/extract_legacy_nsis.py archive/quest/quest-beta-4.4.1-full-installer.exe --apply --output-dir NEW_PRIVATE_DIRECTORY --json`, with output outside Git. The manifest identifies NSIS 2.0b3 and Quest Beta 4.4.1; stored and calculated CRC32 both equal `ca308eef`.
- The extraction attempt at that milestone returned status 1: `client.exe` failed standard DEFLATE decoding with `invalid stored block lengths`. That result was format-specific, not evidence of archive truncation; the issue was resolved in [issue #100](2026-12-19-issue-100-nsis-client-extraction.md). Successfully decoded documentation and neighboring payloads did not establish executable identity before the corrected decoder and hash check.
- `7z l archive/quest/quest-beta-4.4.1-full-installer.exe` using 7-Zip 26.06 also failed to open it as NSIS. Neither failure proves the archive is truncated.
- Ran the saved `QuestArmoryDispatch.java` exporter with selector `stock` against the existing analyzed installed client, using Ghidra 12.2, `-process client.exe -noanalysis -readOnly`, and a new private output directory. The executable guard requires SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`.
- Both decompilations completed without reported errors: Armory entry `0x4AC0F0` (1,084 bytes) and stock loader `0x4AE6E0` (4,982 bytes). Inspected literal references confirm `open_store`, colon delimiters, and all ten existing category keys. This supports the current category subset, not a local catalog, price calculation, or completed transaction.

Use the [documented bounded invocation](../scripts/README.md#bounded-armory-recovery-exporters). Keep generated pseudocode, assembly, extraction reports, and binaries private. The installed client is now byte-verified against `client.exe` extracted from the archived Beta 4.4.1 installer: both are SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. The primary development host is an Intel MacBook Pro (`x86_64` macOS); use Intel-compatible Ghidra/JDK binaries and macOS `shasum -a 256`.

## Final state and remaining work

No browser behavior changed. Do not enable buying/selling or add fixture prices without recovered evidence or explicit approval for an offline adaptation.

Existing separate follow-ups cover each unresolved area and link to #26: [catalog/stock #84](https://github.com/willjasen/quest-rpg/issues/84), [prices/proceeds #83](https://github.com/willjasen/quest-rpg/issues/83), and [completion/reconciliation #85](https://github.com/willjasen/quest-rpg/issues/85). Reuse [archived-client extraction #100](https://github.com/willjasen/quest-rpg/issues/100) for the newly reconfirmed provenance blocker and link it back to #26; do not duplicate the existing extraction issue.
