# Netlify deployment readiness

## Objective and initial state

Work on [issue #66](https://github.com/willjasen/quest-rpg/issues/66), which requests a repeatable Netlify deployment for the browser solo prototype. The worktree was clean and based on `main`; it was fast-forwarded to `origin/main` before inspection.

Initially the repository had no Netlify configuration or site link, and the `netlify` CLI was not installed in this environment. The static package builder requires an installed Quest asset directory and a local Wayback forum capture directory. Both are excluded from Git, as is generated `dist/`; the project does not establish permission to redistribute the original game assets publicly.

## Actions

- Reviewed `AGENTS.md`, the static-package and solo-play runbooks, the web gateway, and `scripts/package_quest_web.py`.
- Confirmed the package requires the Llirrem map and Standard2 tilesheet; the Slime portrait and sprite extracted from `client.exe` are optional. Forum packaging also requires the local archive and DocFind.
- Did not run Ghidra: this task concerns hosting configuration only and does not change or claim fidelity for Quest behavior.
- Initially no deployment configuration or site was added: without an authorized source for package inputs, a repository-based cloud build cannot create the complete package safely.
- Created [issue #106](https://github.com/willjasen/quest-rpg/issues/106) for an authorized and reproducible source of deployment inputs, and [issue #105](https://github.com/willjasen/quest-rpg/issues/105) for site provisioning and hostname confirmation. Both relate to issue #66.
- After the user reported `https://quest-rpg.netlify.app/`, observed HTTP 404 at `/`, HTTP 200 for `/web/index.html` and the archived installer, and HTTP 404 for `/web/game-assets/llirrem.qmp` and `/forum/`. The deployment is serving repository-root files, not a complete packaged site. The user identified `main` as the connected branch and does not know an authorized asset source.
- Added `netlify.toml` with `[build] publish = "web"` for future builds. Netlify documents that this setting overrides the corresponding UI setting and excludes files outside the publish directory. It does not repair the already-published deploy or provide missing assets. Until a new deploy is live, unpublish the current deploy or set the site's publish directory to `web` in Netlify and redeploy.

## Verification and final state

- Inspected the package-builder arguments and `.gitignore`; they confirm that the required asset/archive inputs are local and generated output is excluded from Git.
- Parsed `netlify.toml` with Python 3.11+ `tomllib`: `web/index.html`, `web/robots.txt` and `web/sitemap.xml` exist, while the required packaged map does not. The system `python3` lacked `tomllib`; using an installed newer Python resolved that check.
- Confirmed no `netlify` executable was available; no authenticated site settings or deploy logs were inspected.
- No gameplay behavior changed, so no client decompilation was performed. The live site currently fails to serve the root page and required map; a corrected Netlify deploy and deploy preview are not yet verified.
- Updated the root README and this index to state the deployment limitation and link the follow-up work. The existing canonical metadata remains unchanged until the intended production hosting URL and complete site are confirmed.

Issue #66 remains open. Publishing `web` exposes only the source frontend, not the playable static package: the map, tilesheet and forum are missing. Do not claim Netlify deployment is complete until the follow-up issues are resolved and a real deploy is verified. Public release of original game or forum assets requires authorization.
