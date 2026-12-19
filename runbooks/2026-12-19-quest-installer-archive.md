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

The NSIS CRC32 checks out, but the extractor reports a DEFLATE decoding failure for `client.exe`; this alone does not establish a truncated archive. Extracted game binaries, assets and analysis output remain outside Git. The archive is excluded from Docker build context. The installer was not executed.

## Rights and final state

Quest and its assets belong to their respective rights holders, not the repository owner. Materials are included for research, education and preservation; inclusion and those purposes do not grant a license or redistribution permission. The downloaded file's size and SHA-256 match the earlier recorded original. Future recovery of the client payload remains unresolved.
