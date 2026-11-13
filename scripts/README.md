# Scripts

- [`extract_legacy_nsis.py`](extract_legacy_nsis.py) — Lists files in the archived Quest NSIS 2.0b3 installer and selectively extracts payloads without running installer code. Requires Python 3.10+ and the standard library. Run `python3 scripts/extract_legacy_nsis.py --help`; listing is the default, and writes require `--apply --output-dir PATH`.
- [`quest_local_server_probe.py`](quest_local_server_probe.py) — Dry-run by default; with `--listen`, captures TCP and UDP packets on a numeric loopback address only. Uses Python's standard library, defaults to unprivileged port 16161, and sends no responses unless an experimental `--reply-hex` TCP payload is explicitly supplied. Run `python3 scripts/quest_local_server_probe.py --help`.
