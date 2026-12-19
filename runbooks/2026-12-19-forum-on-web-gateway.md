# Forum on the web gateway

## Objective and initial state

Serve the saved forum under `/forum/` on the web app's origin and open it in a new tab from the homepage. Track the change in [issue #62](https://github.com/willjasen/quest-rpg/issues/62). The [previous homepage link](2026-12-19-forum-archive-home-link.md) pointed to Wayback, while the [local archive server](2026-12-19-forum-docfind.md) required its own listener. The captures remain outside Git.

## Actions

- Shared the forum renderer between the standalone preview and the existing aiohttp web gateway.
- Added `--forum-dir` to the gateway to load captures and the DocFind search index at startup. Forum routes and search assets now live under `/forum/`.
- Changed the homepage link to `/forum/` with a new-tab target and `noopener`.
- Updated the README and script index.
- Reapplied the task on current `main` after concurrent solo-only browser changes. Kept the solo-only homepage and README instructions while resolving the resulting conflicts.
- Reapplied it again after forum styling landed on `main`; kept the theme toggle, stylesheet, and missing-image filtering on both forum-serving paths.

## Verification and final state

Ran `python -m unittest web.tests.test_gateway_forum_playwright web.tests.test_forum_search web.tests.test_movement_playwright.SoloMovementTests.test_homepage_links_to_forum_archive web.tests.test_movement_playwright.SoloMovementTests.test_homepage_is_solo_only` in a temporary environment with the pinned Playwright requirement and web dependencies: four tests passed. The gateway test replaced literal search results with an empty response, confirmed the DocFind WASM asset returned 200, and still found the indexed post. `git diff --check` passed. The gateway remains loopback only. The static solo package does not bundle forum captures; its `/forum/` link requires a host that also serves the archive. No live Quest app was started.
