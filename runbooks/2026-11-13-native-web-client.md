# Native web client prototype

## Objective and initial state

Begin a browser-native Quest client, not a streamed or emulated Windows client. Fast-forwarded the task worktree to GitHub main; the local server already supports character creation, sign-in, provisional world startup data, and a local chat relay. The original client is a VB6 executable; its map and sprite assets are outside Git. See the [world entry](2026-11-13-quest-world-entry.md) and [chat relay](2026-11-13-quest-chat-relay.md) runbooks.

## Implementation and operation

- Added static HTML, CSS, and JavaScript for character creation, sign-in, starter HP, and local chat. This is not a map or playable game yet. Registration uses the existing local protocol and discards a placeholder email; set a password separately using the existing server command.
- Added a Python `aiohttp` WebSocket gateway that serves only the included static files, validates the browser's loopback origin, and bridges each connection to the loopback Quest server using the existing framed, inverted Windows-1252 protocol. Neither endpoint can be configured to bind or connect outside IPv4 loopback. Access logging is disabled. Credentials and chat are not persisted by the gateway.
- Start the Quest server first, then install `requirements-web.txt` into a virtual environment and run `scripts/quest_web_gateway.py`. Open `http://127.0.0.1:8080/`; the root README has the commands. `--port` and `--quest-port` select alternate loopback ports. Ctrl+C stops the gateway without modifying the database.
- This is a local development prototype, not an internet service: the legacy protocol and local WebSocket are unencrypted. Do not expose it or reuse passwords. A production design would require authentication, TLS, authorization, and a security review.

## Remaining work for a playable port

1. Investigate map and sprite formats and licensing, then load user-supplied assets without committing archived binaries or graphics. Recreate map rendering, player movement, and input in the browser.
2. Recover and implement missing world state, movement synchronization, inventory, combat, and progression. Current starter stats and encounter data are placeholders, and the historical receive-side chat protocol is not confirmed.
3. Reproduce the original client experience and accessibility, then verify registration, login, world entry, multiplayer chat, and gameplay against the local server and known client behavior. The web prototype has not established parity with the Windows client.
4. If remote deployment is wanted, design a secure service and transport separately; do not extend the loopback prototype directly to the public internet.

## Verification and final state

Python gateway syntax compiled successfully. The new dependency installed in a Python 3.13 virtual environment, and the gateway's `--help` command completed. No automated or manual tests were run for this initial implementation. The browser flow and cross-client chat still require end-to-end verification.
