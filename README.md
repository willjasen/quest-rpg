# Quest RPG

Tools and research notes for understanding the historical Quest Online client and developing a compatible server.

## Project status

The repository currently focuses on recovering and analyzing archived Windows client releases. The opening TCP message for Quest Beta 4.4.1 has been decoded as a version check. The client’s version reply parser has been traced in the executable. The rest of the protocol is still under investigation, and a compatible server remains to be implemented.

The archived installer and extracted game binaries are kept outside the repository. The extraction tool inspects the legacy installer without running its code.

## Contents

- [`protocol/protocol-notes.md`](protocol/protocol-notes.md) — observed client configuration and protocol clues, with unresolved questions.
- [`scripts/extract_legacy_nsis.py`](scripts/extract_legacy_nsis.py) — lists and selectively extracts payloads from the archived NSIS 2.0b3 installer. Listing is the default; extraction requires explicit `--apply --output-dir` options.
- [`scripts/quest_local_server_probe.py`](scripts/quest_local_server_probe.py) — optional loopback-only TCP/UDP probe for observing client traffic. Capture-only is the default. See [`scripts/README.md`](scripts/README.md) for usage.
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

## Research caveats

The 4.4.1 version request matches the captured bytes. The expected version replies come from static analysis and still need a loopback check. See the protocol notes for the message format and open questions.
