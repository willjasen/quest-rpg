# Issue #105 Netlify hostname verification

## Objective

Confirm the public hostname for the Quest RPG Netlify deployment and update the repository's production metadata.

## Initial state

Issue #105 was open after a live deployment was reported at `https://quest-rpg.netlify.app/`. The homepage and crawler files still used the GitHub Pages hostname.

## Actions

- Verified with HTTP requests that `https://quest-rpg.netlify.app/` returns 200.
- Verified the homepage, map, tilesheet, character sprite sheet and forum routes are served from the Netlify publish directory.
- Updated the canonical URL and Open Graph URL to `https://quest-rpg.netlify.app/`.
- Updated `robots.txt` and `sitemap.xml` to use the confirmed Netlify hostname.
- Updated the existing homepage Playwright SEO assertion.
- Updated the README production-hosting description.

## Verification

- Run the focused homepage SEO Playwright test:
  `python3 -m unittest web.tests.test_movement_playwright.MovementTest.test_homepage_seo_metadata_and_public_files`
- The repository's Playwright environment passed the focused
  `SoloMovementTests.test_homepage_seo_metadata_and_public_files` test after installing
  `requirements-playwright.txt`.
- Confirm live HTTP responses after the deployment includes the updated files.

## Final state

The repository metadata now records the verified production hostname. The live Netlify deploy must be rebuilt after this change before production metadata can be considered deployed.
