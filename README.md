# Quest RPG

Tools and research notes for understanding the historical Quest Online client and developing a compatible local server.

## Project status

The repository focuses on recovering archived Windows clients and developing a compatible loopback server. Quest Beta 4.4.1 can pass the version check, register a character in SQLite, set a local password, and sign in. The local server now relays in-game chat between concurrently signed-in clients using the observed `1:<message>` request. The running client has been verified in CrossOver: it renders Llirrem and the player sprite, allows movement, and displays a local level 1 Slime encounter with the original Monster Pack installed. Character stats and the encounter are placeholders; combat results and progression are still under investigation.

Read-only disassembly of the installed Beta 4.4.1 client maps the version-reply parser and narrows connection-status callback candidates. The exact SocketWrench event mapping remains unconfirmed.

The archived installer and extracted game binaries are kept outside the repository. The extraction tool inspects the legacy installer without running its code.

## Contents

- [`protocol/protocol-notes.md`](protocol/protocol-notes.md) — observed client configuration and protocol clues, with unresolved questions.
- [`scripts/extract_legacy_nsis.py`](scripts/extract_legacy_nsis.py) — lists and selectively extracts payloads from the archived NSIS 2.0b3 installer. Listing is the default; extraction requires explicit `--apply --output-dir` options.
- [`scripts/quest_local_server_probe.py`](scripts/quest_local_server_probe.py) — optional loopback-only TCP/UDP probe for observing client traffic. Capture-only is the default. See [`scripts/README.md`](scripts/README.md) for usage.
- [`scripts/quest_registration_server.py`](scripts/quest_registration_server.py) — local character registration, password setup, sign-in, and starter world data.
- [`scripts/install_monster_pack.py`](scripts/install_monster_pack.py) — verifies and installs the separate archived Monster Pack.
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

To install the monster portraits and try a level 1 encounter, follow the [world entry runbook](runbooks/2026-11-13-quest-world-entry.md).

## Research caveats

The 4.4.1 version request and acceptance reply have been verified. The chat request was captured from the running client; the server relay framing is covered by loopback tests, but remote-message display still needs confirmation in CrossOver. The registration server uses placeholder stats for race previews. Other version replies come from static analysis. The installed CrossOver client has valid MIDI tracks and `sound=1`, but music is still silent in Llirrem. The client's MCI sequencer path is identified; a clean playback trace is still needed. See the protocol notes for the message format and open questions.
