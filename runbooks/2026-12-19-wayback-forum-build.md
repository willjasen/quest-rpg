# Build the forum from a Wayback source

## Objective and starting state

Prepare a repeatable generator for `/forum/`, source it from a sanitized snapshot under `wayback/`, configure Netlify to rebuild it, and run the local preview for review. At start, `origin/main` was checked out in a new feature worktree. The existing published forum had 1,986 sanitized posts and six board descriptions; the raw Wayback archive remained in a sibling local directory.

The requester reviewed the generated forum and authorized adding the sanitized normalized `wayback/forum-source.json` dataset to Git. Raw HTML captures and partial snapshots remain outside the project. Netlify requires the source file and exits with a clear error when it is absent.

## Changes

- Added `scripts/build_public_forum.py`, which validates local forum routes, reapplies common private-data redactions, and generates the forum index, board pages, search catalog, post JSON and DocFind assets. It previews by default; `--apply` writes to `web/forum/`.
- Moved the topic reader logic to `scripts/forum_reader.js` and source the search module from `scripts/forum_search.js`, so the generator can create a clean output directory without relying on previously generated assets.
- Updated `scripts/forum_preview.css` to match the supplied forum index reference: large three-column rows, archived board totals and last-post summaries without expandable discussion lists on the index. Board detail pages retain their descriptions, including Game Mechanics.
- Configured Netlify to download the pinned DocFind 0.5.1 CLI with a SHA-256 check and run the generator. A missing `wayback/forum-source.json` now fails the build clearly instead of deploying without a forum. Updated deploy skip detection for the source and generator inputs.
- Updated the Playwright workflow to generate the ignored forum output before browser tests run in clean CI checkouts.
- Added generated `/web/forum/` output to `.gitignore`; removed the previous checked-in static forum assets while retaining regenerated output locally for preview.
- Updated project and script documentation, and added the sanitized Wayback source to the tracked source set.

## Commands and verification

- `python3 scripts/build_public_forum.py` — passed; 6 boards and 1,986 posts prepared, including a DocFind index.
- `python3 -m py_compile scripts/build_public_forum.py` — passed.
- `git check-ignore -v web/forum/index.html` — confirms generated forum files are ignored; `git ls-files web/forum` is empty in the index.
- A pattern scan across all 1,986 post titles, bodies, authors and dates found no remaining URLs, email addresses, IP addresses, phone numbers, long numeric identifiers or credential/session patterns.
- Parsed `netlify.toml` with Python `tomllib`; confirmed the required source, pinned DocFind build command and source-aware deploy skip paths.
- Generated `/forum/` and `/forum/board/16/` returned HTTP 200 from the local server. Browser inspection confirmed the six three-column index rows, non-expandable index, missing-post labels, archived aggregate forum stats, and the Game Mechanics description and saved topic link.
- `python -m unittest web.tests.test_netlify_forum_playwright -v` — passed after updating the browser flow to navigate from the compact index through a board page to a saved topic. The test also checks the Game Mechanics description.
- Full local Playwright discovery reached all 53 tests; two unrelated tests could not complete because the reused local environment lacks `aiohttp` and `pefile`. The GitHub workflow installs `requirements-web.txt` before running the full suite.
- Local preview remains running with `python3 -m http.server 8080 --bind 127.0.0.1 --directory web` in the feature worktree.

## Current state and recovery

The tracked source is a normalized, filtered JSON export, not a raw archive. PR [#236](https://github.com/willjasen/quest-rpg/pull/236) merged to `main` at `827505f`. After the deploy, Netlify returned HTTP 200 for `/forum/`, `/forum/board/16/`, and `/forum/posts.json`; the index and Game Mechanics introduction were present. Generated `web/forum/` files remain available locally but ignored; rerun `python3 scripts/build_public_forum.py --apply` to recreate them. To undo the generator configuration or layout, revert the task-owned code and documentation changes; raw captures remain untouched.
