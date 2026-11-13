# Quest RPG

Tools and research notes for understanding the historical Quest Online client and developing a compatible server.

## Project status

The repository currently focuses on recovering and analyzing archived Windows client releases. The opening TCP message for Quest Beta 4.4.1 has been decoded as a version check. The loopback server accepts Quest Beta 4.4.1, responds to race preview requests, and saves new characters in a local SQLite database. Existing characters can set a password locally and sign in. Loading character and world data after sign-in is still under investigation.

Read-only disassembly of the installed Beta 4.4.1 client maps the version-reply parser and narrows connection-status callback candidates. The exact SocketWrench event mapping remains unconfirmed.

The archived installer and extracted game binaries are kept outside the repository. The extraction tool inspects the legacy installer without running its code.

## Contents

- [`protocol/protocol-notes.md`](protocol/protocol-notes.md) — observed client configuration and protocol clues, with unresolved questions.
- [`scripts/extract_legacy_nsis.py`](scripts/extract_legacy_nsis.py) — lists and selectively extracts payloads from the archived NSIS 2.0b3 installer. Listing is the default; extraction requires explicit `--apply --output-dir` options.
- [`scripts/quest_local_server_probe.py`](scripts/quest_local_server_probe.py) — optional loopback-only TCP/UDP probe for observing client traffic. Capture-only is the default. See [`scripts/README.md`](scripts/README.md) for usage.
- [`scripts/quest_registration_server.py`](scripts/quest_registration_server.py) — local character registration, password setup, and sign-in.
- [`runbooks/README.md`](runbooks/README.md) — index of client analysis and CrossOver runbooks.

## Getting started

Use Python 3.10 or newer. To see the extractor's options:

```sh
python3 scripts/extract_legacy_nsis.py --help
```

To see the local probe's options:

```sh
python3 scripts/quest_local_server_probe.py --help
```

The probe listens only when explicitly started with `--listen`, and is restricted to a numeric loopback address. It defaults to port `16161` and is intended for authorized local testing.

To create a character in Quest 4.4.1, follow the [local registration runbook](runbooks/2026-11-13-quest-local-registration.md). The client asks for an email address. Use `a@b.invalid` for local registration.

To set a password for an existing character and sign in, follow the [local login runbook](runbooks/2026-11-13-quest-local-login.md).

## Research caveats

The 4.4.1 version request and acceptance reply have been verified. The registration server uses placeholder stats for race previews. Other version replies come from static analysis. See the protocol notes for the message format and open questions.
