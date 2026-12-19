# Quest client reverse engineering

> **Supersession notice:** The 2026-12-19 format recovery in [issue #100](2026-12-19-issue-100-nsis-client-extraction.md) resolves the Beta 4.4.1 `client.exe` extraction blocker described below. The historical findings remain useful provenance; use the issue runbook for the current extraction procedure.

## Objective

Recover and analyze the historical Quest Online Windows client to determine its assets, runtime behavior, and client/server protocol. Use those findings to guide a compatible server implementation; containerized deployment with Docker Compose is a later project phase.

## Environment and initial state

- Primary development platform: Intel MacBook Pro (`x86_64` macOS).
- Project folder: `/Users/willjasen/AppData/GitHub/quest-rpg`, initially empty and not a Git repository.
- Original archived client installer: `/Users/willjasen/AppData/Resilio Sync/Userbox/Downloads/questfullrt.exe`.
- The installer is an x86 Windows PE/NSIS self-extracting executable. It has not been run.

## Findings

- The download's macOS provenance points to the Internet Archive capture at `http://questrpg.org/download/questfullrt.exe` from 2007-03-15.
- The archived file is 3,407,566 bytes with SHA-256 `423f7e3875b9777244c7c69bce54a82b7b6fe866dc31a4cd059b548c78d92a6c`; a fresh read of that capture matches the user's file byte-for-byte.
- The archived May 2006 installer is a distinct 3,366,748-byte file, SHA-256 `c2e5f06c5c0d5c963abae48ac807cb2d63341e599a0e4c5f6398610efc4ad560`.
- The uncompressed NSIS header identifies the May 2006 package as `Quest Beta 4.3.0`, the 2007 package as `Quest Beta 4.4.1`, and labels the installer `Nullsoft Install System v2.0b3`.
- The NSIS header contains a payload manifest with `client.exe`, `readme.txt`, `Quest_Constitution.txt`, `version_history.txt`, `Quest.chm`, VB6 runtime/ActiveX dependencies, map files, MIDI files, and graphics.
- The archived Quest Beta 4.3.0 `client.exe` was recovered without running the installer. It is a 32-bit PE with VB6 runtime dependencies, file/product version `4.02.0001`, compile timestamp `2005-08-15`, company `Quest Staff`, and comments pointing to `quest.dfxwebs.com`.
- The VB6 binary retains module/form names including `modSocketParser`, `encryption`, `IniFile`, `frmSignOn`, `frmNewUser`, `frmChat`, and `frmSettings`. It references `SocketWrenchCtrl.Socket`; the bundled `CSWSK32.OCX` identifies as Catalyst SocketWrench Control 3.60.3640.
- Static UTF-16 string inspection identifies `\config.ini`, the `Game Server` section, keys `qms_server` and `qms_port`, and the embedded port value `161`. The client PE imports only `MSVBVM60.DLL`; socket access is mediated through the SocketWrench ActiveX control. This narrows the connection configuration but does not establish TCP/UDP, packet framing, or the full call path.
- The bundled readme credits Brandon Walters and Ben Patterson. Its version history describes the QMS server, says `qms_server` defaults to `homegrown.dhs.org` in `config.ini`, and records that client/server packets had been encrypted since 2000. Older notes say the QMS used an Access 2000 database and that network code was consolidated into one client form. The server itself was not included in the public downloads.
- The [archived forum topic “Quest on Linux (Yes, it works)”](https://web.archive.org/web/20061020040702/http://www.questrpg.org/forum/index.php?topic=1136.0) records a 2006 Wine test. The poster reports the client and chat worked, with high-resolution transitions sometimes forcing a relog after death or leaving a dungeon. The captured download page advertised Beta 4.3.1, an updater, and a debug client, but the archive only has the May 2006 Beta 4.3.0 installer and a March 2007 Beta 4.4.1 installer/updater.
- Added `scripts/extract_legacy_nsis.py`, a read-only-by-default extractor for this NSIS 2.0b3 table layout. Writing files requires `--apply --output-dir PATH`. From the Beta 4.3.0 full installer, 43 of 48 payloads were recovered, including `client.exe`, docs, DLL/OCX dependencies, maps, MIDI, and most graphics. Five entries (`Quest.chm`, `dock.jpg`, `dock_main.jpg`, `plot.jpg`, `splash.jpg`) fail DEFLATE decoding despite the installer CRC checking out; their status is unresolved.
- The Beta 4.4.1 full installer and updater both pass the NSIS archive CRC check and expose readable docs and file tables, but their `client.exe` payloads initially fail standard DEFLATE decoding. The current extractor resolves the NSIS 2.0b3 stored-block layout; see [issue #100](2026-12-19-issue-100-nsis-client-extraction.md).
- The original user download path in Downloads was no longer present during later inspection. Its previously verified Internet Archive copy is available under `/tmp/questfullrt-20070315194123.exe` for this session; it should be downloaded again from the archive if needed later.

## Actions and commands

- Recorded PE type, size, timestamp, strings, and SHA-256 with `file`, `exiftool`, `strings`, and `shasum`.
- Retrieved the two exact Internet Archive captures to `/tmp` and compared file size/hash; temporary copies are outside the project.
- Read the upstream NSIS source at the March 2003 revision matching v2.0b3, used its structures to identify the old tables, and implemented a bounded parser/extractor in `scripts/extract_legacy_nsis.py`.
- Used the script to list all payloads and recover supported files into `/tmp/quest43-recovered`; extracted game binaries and assets are not stored in the repository.
- Inspected the readme, constitution, version history, client PE metadata, static strings, and SocketWrench control metadata. No installer code was run.
- Continued static inspection with PE import/section data and ASCII/UTF-16 string extraction; recorded current protocol clues and unknowns in [`../protocol/protocol-notes.md`](../protocol/protocol-notes.md).
- Tried bundled 7-Zip 17.05 and temporary official 7-Zip 26.06; neither recognizes the old NSIS package layout.

## Verification

- User's local installer and the March 2007 Internet Archive capture have identical byte counts and SHA-256 hashes.
- The May 2006 and March 2007 captures differ in size and in embedded Quest beta version.
- The extracted 4.3.0 client has SHA-256 `76fcc924315f40713a1e6b42001ad19bce0fa8c5bc21bc9b450fd35f8007f49d` and is recognized as a Windows 32-bit executable.
- NSIS CRC32 checks pass for the 2006/2007 full installers and updaters inspected. The 4.3.0 payloads that fail decoding therefore need separate format-level investigation.
- The embedded default port value is 161, but runtime use is unverified. The client has not been run; transport type, packet framing, encryption algorithm/keying, and server request/response details remain unknown.

## Next steps

1. Preserve the resolved Beta 4.4.1 extraction result and continue analysis with the exact-hash extracted or installed 4.4.1 client.
2. Investigate the five remaining Beta 4.3.0 payload failures separately; do not assume they use the exact Beta 4.4.1 stored-block layout.
3. Reverse engineer `modSocketParser` and `encryption` behavior and trace SocketWrench calls to establish transport and packet framing; see [`../protocol/protocol-notes.md`](../protocol/protocol-notes.md).
4. Refine the protocol notes as code paths are established, then build a small compatible server only after the client protocol is understood.
5. Package the server with Docker Compose in a later phase, as requested.
