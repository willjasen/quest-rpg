# Seamless reload main sync

## Objective and initial state

Merge `origin/main` into the clean seamless reload branch for PR #206.
The branch matched its remote at `08f1ff4`; the fetched base was `82872ae`.
See the [reload implementation](2026-12-19-seamless-game-reload.md) and
[incoming status layout](2026-12-19-compact-stats-vertical.md).

## Actions

- Merged `origin/main` without rewriting history.
- Resolved the runbook index conflict by retaining both entries. The compact
  status layout and reload visibility changes merged without code conflicts.

## Verification and remaining work

Eleven focused Chromium Playwright cases passed using
`PYTHONDONTWRITEBYTECODE=1 /tmp/quest-rpg-playwright-venv/bin/python -m unittest -v`.
They cover compact responsive stats, header alignment, delayed restoration,
first visit, map and script failures, corrupt and out-of-bounds saves,
unavailable storage, position and battle restoration. The deployed browser
tab was not shared and remains unavailable for direct verification.
