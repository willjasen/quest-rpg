# Static forum package

## Objective and initial state

Fix [issue #74](https://github.com/willjasen/quest-rpg/issues/74). The solo web app on port 8083 used `python -m http.server` to serve an existing `dist/quest-web` package. Its homepage linked to `/forum/`, but that package had no `forum/` directory, so the static server returned 404. The [gateway integration](2026-12-19-forum-on-web-gateway.md) covered only requests served by the aiohttp gateway. Saved captures were available locally outside Git.

## Actions

- Added a dry-run static forum bundler and made the normal web package include the saved forum. The builder renders the archive homepage, topic catalog, available topic/board routes, theme styling, media, and DocFind assets into `/forum/`.
- Search uses the indexed posts and a local post-data fallback, so it works without a dynamic `/forum/literal` endpoint. Query-style topic links are converted to static paths.
- Added the forum files to the existing package served on port 8083 without replacing its game files. The live bundle contains 2,255 files and is about 109 MB.

## Verification and final state

The full Playwright suite passed (`python -m unittest discover -s web/tests -q`: 14 tests). The static package test covered the new tab, a saved topic and DocFind with post-data fallback disabled. A live browser check on port 8083 opened `/forum/` in a new tab and returned a DocFind result with the same fallback disabled. The captures and generated package remain outside Git. The running static server did not need a restart.

## Recovery

The new `forum/` directory in the port 8083 package can be removed to return that package to its prior state; its existing web and game files were not replaced. Rebuild or add the forum again with the documented scripts if the package is regenerated.
