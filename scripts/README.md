# Scripts

- [`extract_legacy_nsis.py`](extract_legacy_nsis.py) — Lists files in the archived Quest NSIS 2.0b3 installer and selectively extracts payloads without running installer code. Requires Python 3.10+ and the standard library. Run `python3 scripts/extract_legacy_nsis.py --help`; listing is the default, and writes require `--apply --output-dir PATH`.
- [`quest_local_server_probe.py`](quest_local_server_probe.py) — Dry-run by default; with `--listen`, captures TCP and UDP packets on a numeric loopback address only. Uses Python's standard library, defaults to unprivileged port 16161, and sends no responses unless an experimental `--reply-hex` TCP payload is explicitly supplied. Run `python3 scripts/quest_local_server_probe.py --help`.
- [`quest_registration_server.py`](quest_registration_server.py) — Loopback TCP registration server for Quest 4.4.1, using Python 3.10+ and SQLite from the standard library. Run with `--database PATH` to preview, or add `--apply` to listen and save character records. Use a placeholder email in the client. See the [registration runbook](../runbooks/2026-11-13-quest-local-registration.md) for setup and verification.

See the [test index](tests/README.md) for automated checks.
