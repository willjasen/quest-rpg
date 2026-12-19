# Netlify web-only deploys

## Objective and initial state

Limit Git-triggered Netlify builds to changes under `web/` for [issue #125](https://github.com/willjasen/quest-rpg/issues/125). The existing [Netlify readiness record](2026-12-19-netlify-deployment-readiness.md) documents the publish directory and missing assets. A live HTTP check found the homepage available and the archived installer unavailable.

## Actions

- Added a Netlify `ignore` command comparing `CACHED_COMMIT_REF` and `COMMIT_REF` with `git diff --quiet` scoped to `web/`. Exit 0 skips the build; exit 1 proceeds.
- Missing revisions or a Git comparison error proceed with a build rather than silently skipping one. Netlify documents that build-hook triggers bypass `ignore`.
- No Quest behavior was changed; client decompilation is not applicable.

## Verification and remaining work

Parsed the TOML with Python 3.11 and ran its actual ignore command against real Git revisions: unchanged `web/` returned 0, a `web/` change returned 1, and missing or invalid comparison revisions returned 1. `git diff --check` passed.

Actual Netlify builds and deploy previews still require verification after the change reaches the connected branch. The separately tracked missing game and forum assets remain unresolved.
