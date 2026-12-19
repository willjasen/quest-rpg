# Match the Netlify forum layout

## Objective and initial state

[Issue #221](https://github.com/willjasen/quest-rpg/issues/221) tracks the forum layout change. The local archive homepage used the original board-index structure, while Netlify's static `/forum/` homepage listed discussions grouped directly by board. The public export and authorization boundaries are described in the [forum publication runbook](2026-12-19-netlify-forum.md).

## Actions

- Updated `scripts/export_public_forum.py` to build the homepage from the sanitized public post export and the archived homepage's public board names, descriptions, totals, and last-post summaries.
- Added static `/forum/board/<id>/` pages that list only saved discussions. Unavailable last-post threads are labeled `[not saved]` instead of linking to missing content.
- Preserved DocFind, the existing search and theme controls, and the text filtering. The generated post search data does not include the export-only board identifier.
- Refreshed the committed static files under `web/forum/`; raw captures remain outside the repository.
- Synced the PR branch with the latest `main` before merging. The incoming asset-gallery update conflicted with the forum paragraph in `README.md`; combined the current asset-permission details with the forum-layout description.

## Verification and final state

The export read the latest snapshot only and produced 140 discussions with 1,986 posts. It found six boards and mapped the saved discussions into those boards. Static files were generated under `web/forum/`, including one page per board. The local static preview rendered the single board-index heading and all six boards. `curl` returned HTTP 200 for `/forum/`, `/forum/board/16/`, and the saved discussion `/forum/?topic=2170`. The export contains no external links on the forum homepage; search records retain the previous sanitized fields. `git diff --check` passed. Automated tests were not run. The live Netlify page still needs confirmation after merge and a successful deployment.

No automated tests were added or run for this task.

## Recovery

Revert the task commit to restore the prior topic-catalog homepage and remove the generated board pages. The source Wayback archive is unchanged.
