# Simple forum archive styling

Objective: improve the readability of the loopback forum archive with a small stylesheet, while leaving saved HTML untouched.

The [local serving](2026-12-19-serve-wayback-forum-locally.md), [navigation](2026-12-19-forum-navigation.md), and [search](2026-12-19-forum-docfind.md) runbooks describe the preview. At start, `main` was clean at `659f713`. The saved homepage uses SMF tables and classes; the preview also generates its own catalog and missing-page HTML.

Added `scripts/forum_preview.css` for light colors, spacing, rounded surfaces and a narrow-screen overflow rule. The server serves it from `/forum-preview.css` and links it from archived HTML and generated pages. The archive stays local and unchanged. Added a browser assertion on both catalog and archived topic pages.

Verification: `../quest-rpg-docfind/.venv/bin/python -m unittest web.tests.test_forum_search -v` passed. Playwright loaded the stylesheet on generated and archived pages, confirmed the background color, and exercised search and reply navigation. The first run found that the synthetic fixture lacked a `<head>`; after correcting the fixture, the test passed. Tracked in [issue #55](https://github.com/willjasen/quest-rpg/issues/55).

Recovery: revert this branch's commit to remove the stylesheet and its injection. Remaining: review the pull request and merge if desired.

## Follow-up: absent images and dark mode

The live preview exposed missing SMF theme images, which the browser showed as broken icons and alt text. The server now removes image tags whose local path is absent from the archive, including image-only links, while preserving archived images that resolve. The stylesheet uses system color preference by default. A three-state System/Light/Dark control stores the user's choice in local storage across pages. Its inline script is allowed by an exact CSP hash; archived scripts remain blocked.

Playwright passed after adding a missing image and a saved image to the fixture. It confirmed only the saved image remains, checked system dark colors, cycled both overrides, and verified the choice after navigation. The changes are part of [issue #55](https://github.com/willjasen/quest-rpg/issues/55) and its draft PR.

Before the requested merge to `main`, the PR conflicted with newer entries in `runbooks/README.md`. Resolved the index by retaining all entries from both branches, then reran the forum Playwright test.
