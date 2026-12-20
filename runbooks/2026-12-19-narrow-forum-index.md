# Narrow the forum index

## Objective and initial state

[Issue #245](https://github.com/willjasen/quest-rpg/issues/245) requests a narrower forum index. Its navigation, search and board list previously used a 1,540px content width, with padding making the navigation and board list wider still. The other archive pages use 1,100px. See the [previous layout work](2026-12-19-netlify-forum-layout.md) and [text-size update](2026-12-19-forum-text-size-dividers.md).

## Actions

- Fast-forwarded the task branch to `origin/main`.
- Set a shared 1,100px outer-width cap on the index navigation, search and board list, retaining responsive spacing and board columns.
- Added a browser check for alignment, width, overflow and board layout at desktop, tablet and phone viewport widths.

## Verification and final state

- `python3.13 scripts/build_public_forum.py --apply` generated six boards and 1,986 posts with DocFind 0.5.1. Generated files remain ignored.
- The initial Python environments lacked Playwright; created `.venv` and installed the pinned `requirements-playwright.txt` dependency.
- `.venv/bin/python -m unittest web.tests.test_netlify_forum_playwright -v` passed both tests. Chromium checked widths of 320, 390, 768, 1280 and 1920px, plus forum navigation, search, topic links and themes.
- The existing Playwright workflow runs for pull request updates.

The index is centered and capped at 1,100px, matching the width used on other archive pages. Live deployment follows the normal merge and Netlify build process.
