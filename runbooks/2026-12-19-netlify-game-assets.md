# Netlify game assets

## Objective and initial state

Address [issue #106](https://github.com/willjasen/quest-rpg/issues/106): Netlify publishes `web/`, but its required map and tilesheet were absent. The live site returned 404 for the game assets. The requester confirmed permission to redistribute these assets publicly.

## Actions

- Use the installed Quest files for the map, tilesheet and Slime portrait, and extract the sprite sheet from the installed client with the existing gateway helper. Only the four browser assets are included; do not add the executable, configuration or forum captures.
- The sprite extraction uses `quest_web_gateway.sprite_sheet`; the other three files are copied unchanged from the local Quest installation and Monster Pack. Their published names match the browser's existing relative URLs.
- The four SHA-256 values are `315014be47aeb5ba63fa266eee5a1eec5640af2c4c63492fb75d8268d3d7b8f8` (map), `87cec657d6bdd1fa53e87aedcfdcd61f3fb8fda7343aca615fb0d1cda15e8064` (tilesheet), `7c7aa1bb5dcf5bd9c9475488097724086a734db797776447eda3cd863a322d2f` (sprite sheet), and `14409acacbcf696d744f95d82b9c3841a9fed4acef5a2709f2c1ca9fdb31d0b3` (portrait).
- The [earlier deployment record](2026-12-19-netlify-deployment-readiness.md) describes the previous missing-input state. Forum publication and a verified live deployment remain separate.
- With the user's approval, merged current `origin/main` into the feature branch and retained both entries when resolving the runbook-index conflict.

## Verification and remaining work

- Ran `PYTHONPATH=web/tests python -m unittest -v test_movement_playwright.BundledAssetTests` with the project's Playwright dependency. Chromium loaded the static `web/` directory, started solo play with the real map and artwork, and decoded the portrait without mocked asset responses.
- To serve the same directory locally, run `python3 -m http.server 8080 --bind 127.0.0.1 --directory web`. The gateway still requires `--assets-dir`; it does not serve the bundled copies.
- Netlify must deploy these changes before its public asset URLs can be checked again. The forum archive is not included and its separate redistribution basis is not established.
