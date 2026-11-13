# Quest RPG

Tools and research notes for understanding the historical Quest Online client and developing a compatible server.

## Project status

The repository currently focuses on recovering and analyzing archived Windows client releases. Findings about connection settings and protocol behavior are preliminary; the client/server protocol has not been fully reverse engineered, and no compatible server is implemented here yet.

The archived installer and extracted game binaries are kept outside the repository. The extraction tool inspects the legacy installer without running its code.

## Contents

- [`protocol/protocol-notes.md`](protocol/protocol-notes.md) — observed client configuration and protocol clues, with unresolved questions.
- [`scripts/extract_legacy_nsis.py`](scripts/extract_legacy_nsis.py) — lists and selectively extracts payloads from the archived NSIS 2.0b3 installer. Listing is the default; extraction requires explicit `--apply --output-dir` options.
- [`scripts/quest_local_server_probe.py`](scripts/quest_local_server_probe.py) — optional loopback-only TCP/UDP probe for observing client traffic; it sends no responses. See [`scripts/README.md`](scripts/README.md) for usage.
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

Static strings and historical documentation provide leads, not a complete protocol specification. In particular, the transport, packet framing, encryption, and request/response formats remain unknown. Review the protocol notes and relevant runbooks before drawing implementation conclusions.
