# Quest client reverse engineering

## Objective

Recover and analyze the historical Quest Online Windows client to determine its assets, runtime behavior, and client/server protocol. Use those findings to guide a compatible server implementation; containerized deployment with Docker Compose is a later project phase.

## Environment and initial state

- Project folder: `/Users/willjasen/AppData/GitHub/quest-rpg`, initially empty and not a Git repository.
- Original archived client installer: `/Users/willjasen/AppData/Resilio Sync/Userbox/Downloads/questfullrt.exe`.
- The installer is an x86 Windows PE/NSIS self-extracting executable. It has not been run.

## Findings

- The download's macOS provenance points to the Internet Archive capture at `http://questrpg.org/download/questfullrt.exe` from 2007-03-15.
- The archived file is 3,407,566 bytes with SHA-256 `423f7e3875b9777244c7c69bce54a82b7b6fe866dc31a4cd059b548c78d92a6c`; a fresh read of that capture matches the user's file byte-for-byte.
- The archived May 2006 installer is a distinct 3,366,748-byte file, SHA-256 `c2e5f06c5c0d5c963abae48ac807cb2d63341e599a0e4c5f6398610efc4ad560`.
- The uncompressed NSIS header identifies the May 2006 package as `Quest Beta 4.3.0`, the 2007 package as `Quest Beta 4.4.1`, and labels the installer `Nullsoft Install System v2.0b3`.
- The NSIS header contains a payload manifest with `client.exe`, `readme.txt`, `Quest_Constitution.txt`, `version_history.txt`, `Quest.chm`, VB6 runtime/ActiveX dependencies, map files, MIDI files, and graphics.
- Current 7-Zip and an isolated, non-executing NSIS extraction parser both fail to enumerate/extract the payload. The parser decompresses the header but does not recognize its legacy layout. The installer has not been executed.

## Actions and commands

- Recorded PE type, size, timestamp, strings, and SHA-256 with `file`, `exiftool`, `strings`, and `shasum`.
- Retrieved the two exact Internet Archive captures to `/tmp` and compared file size/hash; temporary copies are outside the project.
- Examined the NSIS header using a temporary Python virtual environment and parser under `/tmp/NSISExtractor`; no installer code was run.
- Tried bundled 7-Zip 17.05 and a temporary official 7-Zip 26.06 console binary; neither recognizes the legacy archive layout.

## Verification

- User's local installer and the March 2007 Internet Archive capture have identical byte counts and SHA-256 hashes.
- The May 2006 and March 2007 captures differ in size and in embedded Quest beta version.
- No payload files have yet been extracted, and no client/server runtime behavior has yet been tested.

## Next steps

1. Implement or locate a safe extractor for the legacy NSIS 2.0b3 format and recover the installer payload without executing it.
2. Inventory and hash extracted files; inspect the readme, version history, client executable, and assets.
3. Determine network endpoints/protocol from static analysis and available documentation.
4. Only after protocol findings, design a compatible server and later package it with Docker Compose.
