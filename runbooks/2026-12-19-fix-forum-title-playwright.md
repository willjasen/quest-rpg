# Fix the public forum Playwright title assertion

## Objective and diagnosis

[Issue #225](https://github.com/willjasen/quest-rpg/issues/225) records a
Playwright failure on main. Run 50557854851 expected the old forum index title,
`Quest Online forum archive`, but received `Quest - Free Online RPG`.
Commit `92cc08c` changed the generated index title during the
[board-index redesign](2026-12-19-netlify-forum-layout.md) without updating the
Netlify browser test. The exporter and checked-in page agree on the new title;
board and search pages retain their own titles.

## Action and verification

Update the exact index-title assertion without changing the public page or the
other browser checks. After that correction, the test exposed another stale
assumption: the FAQ is no longer directly visible on the index because its
discussion list is collapsed. Navigate through the Llirrem Tavern board page
and assert its title before opening the FAQ.

The original failure was reproduced locally with
`python -m unittest web.tests.test_netlify_forum_playwright -v` using Python 3.13
and Playwright 1.56.0. The same test passed after both updates, exercising the
board, FAQ, search, reply reload, and theme flow. The full suite was not run;
the GitHub workflow runs on relevant pushes to main, not pull requests.

The public page and exporter are unchanged. Revert the test change to restore
the old assertions if the prior index layout and title are restored.
