# Implement SEO

## Objective

Improve the public search and social metadata for the browser prototype and keep the static package crawl-ready. Track the work in [issue #70](https://github.com/willjasen/quest-rpg/issues/70).

## Initial state

The browser homepage had only UTF-8, viewport and title metadata. It had no description, canonical URL, Open Graph or Twitter metadata, robots file or sitemap.

## Changes

- Replaced the generic homepage title with a descriptive browser solo prototype title.
- Added a homepage description, theme color, canonical URL, Open Graph metadata and Twitter summary metadata.
- Added `web/robots.txt` and `web/sitemap.xml`.
- Routed both crawler files through the local web gateway and static packaging via the existing `ASSETS` map.
- Added a Playwright assertion for title, description, canonical URL, social metadata and public crawler files.
- Added SEO maintenance rules to `AGENTS.md` and described the implementation in the root README.

The canonical and sitemap host is `https://willjasen.github.io/quest-rpg/`, based on the repository owner's GitHub Pages convention. It must be replaced with deployment evidence if the site publishes under another domain.

## Verification

Run:

```sh
.venv/bin/python -m unittest web.tests.test_movement_playwright.SoloMovementTests.test_homepage_seo_metadata_and_public_files -v
```

## Final state

The focused SEO Playwright test passed, and the complete browser suite passed 13 tests on rerun.
