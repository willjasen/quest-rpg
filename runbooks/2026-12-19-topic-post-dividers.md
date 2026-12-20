# Topic post dividers

## Objective and initial state

Track issue #253: add a visible dividing line between posts on saved forum topic pages. The shared `scripts/forum_preview.css` styled topic articles with no separator, so consecutive posts could blend together in both themes.

## Changes

- Add a 1px theme-aware top border and 24px top padding between consecutive topic articles.
- Leave the first topic article unchanged by using an adjacent-sibling selector.
- Extend the Netlify forum Playwright test to verify first-post and consecutive-post border styles on a rendered topic page.
- Correct the follow-up live-topic rendering bug by tagging rendered topic posts explicitly instead of relying on the main wrapper class.

## Verification

- `/tmp/quest-rpg-venv/bin/python scripts/build_public_forum.py --apply && /tmp/quest-rpg-venv/bin/python -m unittest web.tests.test_netlify_forum_playwright.NetlifyForumTest.test_public_forum -v` — passed; Chromium confirmed the 1px solid divider on consecutive topic posts and no top border on the first post.
- Run `git diff --check`.

## Final state

Saved forum topic pages show a divider only between consecutive posts, with the border color inherited from the active Light or Dark theme.
