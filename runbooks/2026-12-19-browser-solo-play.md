# Browser solo play

## Objective and initial state

Continue the [grass Slime battles](2026-11-13-grass-slime-battles.md) with selectable solo play, automatically served assets, and no online game component. The user clarified that assets should be delivered by the web app, not selected in a file picker. The existing gateways and Quest server were stopped at the user's request; leave them stopped.

## Actions

- Added an initial mode screen. Solo starts a separate, unsaved display-name character with 23 HP and local Slimes; it never creates a WebSocket or accesses the character database. Connected play opens the existing gateway connection only after selection and retains registration, sign-in and chat.
- Load map, tilesheet, sprite and portrait via relative static asset paths, so hosting under a subdirectory works. No asset file picker remains. This uses JavaScript and Canvas, not WASM. It requires static HTTP hosting, not a Quest server or gateway; `file://` is unsupported.
- Added `scripts/package_quest_web.py`, reusing the gateway's allowlisted assets and sprite extraction. It previews by default, requires `--apply` to write, refuses existing output directories, and excludes the executable and database. Generated `dist/` is ignored by Git.
- Improved the shared local battle with distinct player/Slime turns, a bounded turn log, health bars, sprite artwork and reduced-motion-aware hit feedback. Escape/flee cannot skip a pending enemy turn. Combat rules remain provisional and results unsaved.

## Build and run

Install `requirements-web.txt` in `.venv`, then:

```sh
.venv/bin/python scripts/package_quest_web.py \
  --assets-dir "/path/to/installed/Quest" --output-dir dist/quest-web --apply
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist/quest-web
```

Open `http://127.0.0.1:8080/` and select Play solo. A private static host can serve the same package without Python at runtime. Keep original assets out of Git and do not publicly redistribute them without authorization.

## Verification and final state

- JavaScriptCore syntax, Python AST parsing and Git whitespace checks passed. No automated tests or browser playthrough were run.
- Generated `dist/quest-web` from the installed assets with the command above: HTML, JavaScript, CSS, Llirrem map, standard2 tilesheet, Slime portrait and extracted sprite bitmap. Confirmed packaged web files match the sources and the generated asset directory is ignored by Git.
- No local services were started and no character database or credentials were read or changed. The private package is ready for static hosting, but is not currently being served.

## Remaining work

Solo progress resets on reload and has no multiplayer chat. Original collision, battle protocol, authoritative combat, rewards and progression remain outside this change. Upstream main has separate server-progression work; it was inspected but not merged or rewritten.
