# Issue #100 NSIS Beta 4.4.1 client extraction

## Objective and initial state

Make extraction of `client.exe` from the archived Quest Beta 4.4.1 NSIS 2.0b3 installer reproducible, without executing the installer or client.

The repository initially listed 70 payload entries and preserved the installer CRC, but standard raw DEFLATE rejected `client.exe` and several other entries as malformed stored blocks.

## Actions

- Added a bounded DEFLATE decoder to `scripts/extract_legacy_nsis.py`.
- The decoder handles standard raw DEFLATE plus NSIS 2.0b3 stored blocks that contain LEN but omit the complemented NLEN field.
- Kept extraction read-only by default and retained the existing atomic `--apply --output-dir` write behavior.
- Added synthetic stored/fixed/dynamic DEFLATE tests and an archive-level hash assertion.
- Updated the installer and script documentation.

## Verification

```sh
python3 scripts/extract_legacy_nsis.py \
  archive/quest/quest-beta-4.4.1-full-installer.exe
python3 scripts/extract_legacy_nsis.py \
  archive/quest/quest-beta-4.4.1-full-installer.exe \
  --apply --output-dir /private/quest-4.4.1
shasum -a 256 /private/quest-4.4.1/client.exe
python3 scripts/tests/test_extract_legacy_nsis.py
```

The installer CRC remains valid and all 48 successfully listed payload records are now decodable. `/private/quest-4.4.1/client.exe` is 4,521,984 bytes and has SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`.

## Final state and remaining work

`client.exe` extraction and hash verification are reproducible outside Git. Extracted binaries and Ghidra analysis artifacts must remain outside Git. No installer or client code was executed.
