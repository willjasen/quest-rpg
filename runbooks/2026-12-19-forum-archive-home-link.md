# Forum Archive homepage link

## Objective and initial state

Add the requested “Forum Archive” link to the web homepage for [issue #54](https://github.com/willjasen/quest-rpg/issues/54). The homepage had no forum link. The [local forum preview](2026-12-19-serve-wayback-forum-locally.md) depends on a separate loopback service and port that may be used by the web app.

## Actions

- Added a homepage header link to the June 2, 2015 public Wayback capture of the original forum.
- Documented the destination in the root README and added a Playwright assertion for the link text, visibility and URL.

## Verification and final state

The focused Playwright test passed with `python -m unittest web.tests.test_movement_playwright.SoloMovementTests.test_homepage_links_to_forum_archive` in a temporary environment using `requirements-playwright.txt`. `git diff --check` passed. The link points to the public capture; the locally combined archive remains available separately through `scripts/serve_forum.py`. External Wayback availability was not checked by this test.
