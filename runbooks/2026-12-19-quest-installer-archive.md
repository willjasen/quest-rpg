# Quest installer archive

## Objective and initial state

Preserve the user's original Quest Beta 4.4.1 full installer in the private repository and document its provenance and limits. The earlier [client research](2026-11-13-quest-client-reverse-engineering.md) recorded that the original download and a March 2007 Internet Archive copy were byte-identical. Neither previously recorded local copy was available for this task.

## Archive and inspection

- Path: [`../archive/quest/quest-beta-4.4.1-full-installer.exe`](../archive/quest/quest-beta-4.4.1-full-installer.exe), unmodified full installer, not the updater or the distinct Beta 4.3.0 installer.
- Source: [Internet Archive capture, March 15, 2007](https://web.archive.org/web/20070315194123id_/http://questrpg.org/download/questfullrt.exe), originally `questfullrt.exe`.
- Size: 3,407,566 bytes.
- SHA-256: `423f7e3875b9777244c7c69bce54a82b7b6fe866dc31a4cd059b548c78d92a6c`.
- Header identification: Quest Beta 4.4.1, Nullsoft Install System v2.0b3.

Verify the file and inspect it without running installer code or writing extracted files, using Python 3.10+ and its standard library:

```sh
wc -c archive/quest/quest-beta-4.4.1-full-installer.exe
shasum -a 256 archive/quest/quest-beta-4.4.1-full-installer.exe
python3 scripts/extract_legacy_nsis.py archive/quest/quest-beta-4.4.1-full-installer.exe
```

The NSIS CRC32 checks out. Extract `client.exe` and verify it with:

```sh
python3 scripts/extract_legacy_nsis.py \
  archive/quest/quest-beta-4.4.1-full-installer.exe \
  --apply --output-dir /private/quest-4.4.1
shasum -a 256 /private/quest-4.4.1/client.exe
```

The payload should be 4,521,984 bytes with SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. Keep extracted binaries and analysis output outside Git. The archive is excluded from Docker build context. The installer was not executed.

## Why standard DEFLATE failed

The Beta 4.4.1 payload is raw DEFLATE compressed. NSIS 2.0b3-era stored blocks use a legacy layout: they contain a 16-bit `LEN` field but may omit the following 16-bit complemented `NLEN` field (`LEN XOR 0xffff`). Python's `zlib.decompress(..., -15)`, 7-Zip builds tested during this investigation, and the initial repository extractor reject this layout as `invalid stored block lengths`.

This is a format-layout diagnosis, not evidence that the archived installer was truncated. The full installer has a valid NSIS CRC32 (`ca308eef`), and the repository now accepts the legacy layout while retaining standard raw-DEFLATE support and bounded output limits.

## Intel macOS environment

The primary development environment is an Intel MacBook Pro (`x86_64` macOS). Use `shasum -a 256` for SHA-256 and keep private output under `/private/...` or another explicit location outside the repository. Python 3.10+, Ghidra and JDK selections must support the Intel architecture; do not assume an ARM64 Homebrew prefix or Apple-Silicon JDK/Ghidra distribution. The source archive and payload hash checks are architecture-independent.

## Reproducible workflow

1. Verify the installer itself before extraction:
   `wc -c archive/quest/quest-beta-4.4.1-full-installer.exe`
   and `shasum -a 256 archive/quest/quest-beta-4.4.1-full-installer.exe`.
2. Run listing mode if the private destination is not needed. Listing mode does not write files.
3. Run `--apply --output-dir` with an explicitly approved private directory. Existing files are not overwritten unless `--overwrite` is supplied.
4. Hash `client.exe`; verify the 4,521,984-byte size and exact SHA-256 above.
5. Record Ghidra project, generated pseudocode and extracted binaries only in private storage. Do not commit or package them.

Do not execute the installer or extracted client merely to test extraction. Do not treat an expected filename, PE header or version string as sufficient hash proof. If an external reader reports no payload files, an unsupported format, or a decoder failure, consult [issue #100](2026-12-19-issue-100-nsis-client-extraction.md) and use the repository decoder instead of assuming a bad download.

## Rights and final state

Quest and its assets belong to their respective rights holders, not the repository owner. Materials are included for research, education and preservation; inclusion and those purposes do not grant a license or redistribution permission. The downloaded file's size and SHA-256 match the earlier recorded original. The client payload is now reproducibly recoverable through the repository extractor.
