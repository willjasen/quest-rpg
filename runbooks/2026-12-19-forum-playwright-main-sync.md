# Forum Playwright main sync

## Objective and initial state

Sync the fix for [issue #225](https://github.com/willjasen/quest-rpg/issues/225)
with main and verify the current forum workflow. The
[earlier fix](2026-12-19-fix-forum-title-playwright.md) targeted the former
checked-in static forum. Main now uses the
[Wayback generator](2026-12-19-wayback-forum-build.md), which restores the
`Quest Online forum archive` index title and removes collapsed index lists.

## Actions

Merged main, preserved its generated-forum navigation assertions and restored
its exact index title assertion. Retained the additional Llirrem Tavern board
title assertion from the earlier fix. Generate the forum with
`python scripts/build_public_forum.py --apply` before running browser tests.

## Verification and final state

The generator built six boards and 1,986 posts using DocFind 0.5.1. The full
`python -m unittest discover -s web/tests -v` suite passed all 53 tests using
Python 3.13 and Playwright 1.56.0. An initial run exposed missing local
`aiohttp` and `pefile` dependencies; installing `requirements-web.txt`, as the
workflow does, resolved those environment failures. The generated index and
board title assertions both passed. The updated GitHub workflow runs on
relevant pull request updates.
