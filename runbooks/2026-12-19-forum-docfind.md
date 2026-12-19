# Search saved forum posts

The [archive preview](2026-12-19-forum-navigation.md) served a title filter. Archived search forms posted to an inactive PHP endpoint and the preview blocked form submissions. The Mac has DocFind 0.5.1. The goal is local browser search over captured messages with direct links to replies. This is archive tooling independent of the native game.

## Operation

Install the [DocFind CLI](https://github.com/microsoft/docfind) on PATH. From this worktree run `python3 scripts/serve_forum.py ../quest-rpg-wayback/wayback-downloads --apply` with Python 3.10+. Substitute your own archive directory as needed. Without --apply the script only reports inventory.

Startup extracts text per message, builds DocFind in a temporary directory, and serves the generated module from memory. Restart after adding captures. The catalog enables local JavaScript and WASM, while archived pages keep scripts disabled. Local search forms use GET. Ranked results come first, supplemented by literal body matches, with a combined limit of 50. The title and ID filter remains available. Stop with Ctrl+C. For rollback run the previous server from the navigation worktree with the same archive argument.

## Verification

The previous preview occupied port 8080 during the first build. Replaced it after the ephemeral Chromium check. Installed the pinned Playwright requirements in the ignored virtual environment. The forum Playwright test passed with a synthetic archive. The live server indexed 1,987 text posts across an archive of 140 topics. Checked searches from the home page, board and thread. The keyword index alone missed meditation in a long guide. After supplementing results, the homepage search found the guide and the link targeted the correct reply. Missing captures and image-only posts have no searchable body.
