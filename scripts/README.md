# Scripts

- [`extract_legacy_nsis.py`](extract_legacy_nsis.py) — Lists files in the archived Quest NSIS 2.0b3 installer and selectively extracts payloads without running installer code. Requires Python 3.10+ and the standard library. Run `python3 scripts/extract_legacy_nsis.py --help`; listing is the default, and writes require `--apply --output-dir PATH`.
