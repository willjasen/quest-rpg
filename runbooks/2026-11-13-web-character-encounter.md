# Web character and encounter

## Objective and initial state

Continue the browser-native client after the [web world entry](2026-11-13-web-world-entry.md) prototype. The world used a placeholder dot and had no way to request the existing local server's prototype encounter. LoopHero's live character database and credentials must remain unchanged.

## Actions

- Added the `pefile` dependency and extract bitmap resource 264 from the installed `client.exe` into memory, accepting only the observed 3168-by-256, 24-bit bitmap layout. The gateway never serves the executable or writes the sprite to Git. The browser removes the sheet's background color and displays the server's generic sprite index with directional frames. If the executable is absent, it reports the missing artwork and uses the existing dot.
- Added a button that sends the existing `95:1:0` request and displays the server's fixed `23` Slime reply. The optional portrait is loaded only from the installed Monster Pack's `graphics/monsters/level1/Slime.jpg`. Missing artwork is reported; unsupported encounter layouts are rejected. Closing the encounter changes only the browser view.
- The sprite, center-map starting position, and encounter remain provisional. Movement is not synchronized or saved; collision, attack actions, battle results, and progression are not implemented. See the [original world entry runbook](2026-11-13-quest-world-entry.md) for the observed client/server exchange and Monster Pack installation.

Install the updated `requirements-web.txt` before restarting the gateway. Use the same `--assets-dir` described in the root README.

## Verification

- Against a separate disposable server and character database, signed in from the browser, observed the extracted generic sprite on Llirrem, requested the Slime encounter, confirmed its 5/5 HP and portrait, closed it, and requested it again.
- Confirmed both optional asset endpoints responded with the installed client and Monster Pack. Python syntax and Git whitespace checks passed.
- LoopHero's live database and password were not changed. The live browser session was not used for the disposable verification.
- Left the existing gateway on port 8080 running to avoid disconnecting the signed-in user, and started the updated gateway on loopback port 8082 against the same Quest server. Each browser connection has its own unsaved map position.

## Remaining work

Recover the real spawn location, collision rules, movement synchronization and persistence, character-specific appearance, battle actions and results, and progression. This is not yet a playable replacement for the Windows client.
