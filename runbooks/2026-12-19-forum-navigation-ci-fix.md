# Fix forum navigation CI overlap

## Objective and initial state

PR #257's Playwright run on commit `2953a4e` failed at 801px: the Linux
Chromium navigation links overlapped the centered title. The PR's absolute
positioning did not reserve space for font-dependent link widths. See
[the original implementation](2026-12-19-center-forum-title-navigation.md).

## Actions

- Reserve equal-width side columns around the centered title and allow the
  links to wrap within their column. Preserve the existing narrow layout.
- Exercise the boundary with enlarged navigation text as well as normal text.

## Verification and final state

- Ran `web.tests.test_forum_navigation_playwright.ForumNavigationTest` with
  generated fixture files served from memory; the enlarged-link case fails
  against the original stylesheet and passes against the updated stylesheet.
- The test covers widths from 320px to 1280px, including 800px and 801px.
- `git diff --check` passed.

The PR's Linux CI must verify the fix on its next run.
