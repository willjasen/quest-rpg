# Publish saved forum discussions on Netlify

[Issue #106](https://github.com/willjasen/quest-rpg/issues/106) tracks public build inputs. Production returned HTTP 404 for /forum. The [local package](2026-12-19-static-forum-package.md) was built outside the [Netlify publish directory](2026-12-19-netlify-web-only-deploys.md). The requester confirmed public redistribution of public posts and requested the latest snapshot alone.

Use the existing web publish directory. Export only public discussion text, navigation and the search and display files. Exclude raw captures, the earlier partial snapshot, accounts, session fields, remote images and download metadata. This is static archive hosting independent of client behavior.

## Refresh and recovery

Use Python 3.10+ with DocFind 0.5.1 on PATH. From the worktree, preview with `python3 scripts/export_public_forum.py ../quest-rpg-wayback/wayback-downloads`. Add `--apply` to replace the generated files under `web/forum/`. The reader is maintained separately in that directory. Review text and identifiers before publishing and regenerate both search files if redactions change. Revert the publication commit and redeploy to roll back.

The exporter reads only latest, groups posts by topic and board, removes links and common contact and session patterns, and generates DocFind from the filtered text. Public handles and dates are included where available. Text-only rendering omits profile information, media and legacy controls. Automated filtering cannot identify every personal reference in prose. Generated forum routes stay out of the sitemap.

## Verification

The export has 140 topics and 1,986 posts after excluding blank and link-only text. Reviewed the output inventory and checked for contact, credential and session patterns. The first Chromium run exposed a fragment lookup before the replies loaded. The reader now reapplies the fragment after rendering. The three forum Playwright modules matching *forum*playwright.py passed, including direct access to /forum, opening a discussion, finding the mage guide through DocFind, reloading its reply and switching themes. The site publishes web/ directly. Verify the preview and production after their respective deploys.
