# Issue #100 NSIS Beta 4.4.1 client extraction

## Objective and initial state

Make extraction of `client.exe` from the archived Quest Beta 4.4.1 NSIS 2.0b3 installer reproducible, without executing the installer or client.

The repository initially listed 70 payload entries and preserved the installer CRC, but standard raw DEFLATE rejected `client.exe` and several other entries as malformed stored blocks.

## Format diagnosis

The payload word in each NSIS data record has a high-bit compressed flag. For a compressed record, the following bytes are raw DEFLATE:

1. The first 3 bits identify a DEFLATE block (`BFINAL` and `BTYPE`).
2. A `BTYPE=00` stored block is byte-aligned after the block header.
3. Standard DEFLATE then stores `LEN`, `NLEN`, and `LEN` bytes of data.
4. `NLEN` is the one's complement of `LEN`.

This archive contains NSIS 2.0b3-era payloads whose stored-block encoding omits `NLEN`. The body therefore follows `LEN` directly, leaving a standard inflater unable to find a valid complemented length. This produced `invalid stored block lengths` in Python `zlib`, Homebrew 7-Zip, and the original repository parser.

This result did not prove archive truncation. The installer's independently calculated NSIS CRC32 is `ca308eef` and matches the stored CRC32. Reader support and archive integrity are separate checks: a valid CRC does not prove that an individual decoder or third-party reader implemented the old format correctly.

## Implementation behavior

`scripts/extract_legacy_nsis.py`:

- Parses the PE overlay and the legacy NSIS header and entry table.
- Applies the existing payload offset and size bounds.
- Tries a bounded in-process NSIS/DEFLATE decoder for compressed payloads.
- Supports standard stored blocks, fixed Huffman blocks, and dynamic Huffman blocks.
- Accepts NSIS-era stored blocks with `LEN` followed immediately by the payload.
- Falls back to standard Python raw-DEFLATE decoding when the legacy interpretation fails or is not needed.
- Enforces a 128 MiB decompressed-size limit and requires a final DEFLATE block.
- Keeps listing mode read-only.
- Writes `--apply --output-dir` output atomically and refuses unsafe paths or existing files unless `--overwrite` is explicit.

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

The focused test module checks a malformed NSIS stored block, standard stored/fixed/dynamic behavior, and the complete archived installer-level client hash.

## Intel MacBook Pro notes

The primary development host is an Intel MacBook Pro (`x86_64` macOS). The verified workflow uses the system or approved Python 3.10+ runtime and no Wine, installer execution, or downloaded helper binary:

- Use `shasum -a 256`, not Linux-only `sha256sum`.
- Use `/private/...` or another approved private macOS path outside the repository for extracted payloads and Ghidra output.
- Use Python's standard library directly; no third-party NSIS package is required.
- Ghidra/JDK architecture and paths must match the Intel host. Do not assume Apple Silicon-only Homebrew paths or ARM binaries.
- Homebrew package names and prefixes may differ; verify `which python3`, `which shasum`, and the JDK/Ghidra executables before recording an environment-dependent command.
- The extractor and hash result are architecture-independent, but the returned hash and file size are the required cross-host proof.

## Interpreting failures

| Symptom | Interpretation | Required action |
| --- | --- | --- |
| Installer SHA or size differs | The source artifact is not the preserved Beta 4.4.1 archive. | Stop and obtain/verify the recorded archive. |
| `invalid stored block lengths` from a separate reader | The reader has likely not implemented this NSIS 2.0b3 variant. | Use the repository extractor; do not infer truncation. |
| NSIS CRC differs | Archive integrity is unverified. | Stop and verify the source copy before extraction. |
| Extracted `client.exe` hash differs | The payload is not the verified historical Beta 4.4.1 client. | Do not substitute it or bypass downstream hash guards. |
| Payload ends before DEFLATE completion | Decode support or source data is incomplete. | Report the exact payload name and error; keep outputs private. |
| Output path already exists | The extractor intentionally refuses overwrite. | Review the private set, or pass `--overwrite` only with an understood destination. |

Do not increase the decompression limit casually. Do not execute the installer or client while investigating the archive. Do not commit extracted binaries, Ghidra databases, pseudocode or complete private outputs.

## Final state and remaining work

`client.exe` extraction and hash verification are reproducible outside Git. Extracted binaries and Ghidra analysis artifacts must remain outside Git. No installer or client code was executed.
