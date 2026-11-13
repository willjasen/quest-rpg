# Runbooks

- [Run Quest server with Docker Compose](2026-11-13-docker-compose-server.md) — Build and run the local Quest server with persistent SQLite storage and loopback-only host publication by default.
- [Codex worktree and pull request workflow](2026-11-13-codex-worktree-pr-workflow.md) — Define Codex's isolated-branch, commit, push, and reviewable pull request workflow.
- [Quest client reverse engineering](2026-11-13-quest-client-reverse-engineering.md) — Recover and analyze archived Quest Online client releases to inform a compatible server implementation.
- [CrossOver Quest client OCX registration](2026-11-13-crossover-ocx-registration.md) — Diagnose and register the Quest client's bundled SocketWrench ActiveX control in a CrossOver bottle.
- [Run Quest client in CrossOver](2026-11-13-run-quest-client-in-crossover.md) — Install its missing VC++ 6 runtime dependency and confirm the client reaches its main menu.
- [Local Quest server prototype](2026-11-13-local-quest-server-prototype.md) — Configure the client for a loopback-only endpoint, capture its initial TCP handshake, and trace the protocol.
- [Quest version handshake](2026-11-13-quest-version-handshake.md) — Recover the 4.4.1 client payload, decode its opening version request, and trace the client's reply parser.
- [Quest version check on loopback](2026-11-13-quest-version-loopback.md) — Verify that the running 4.4.1 client accepts the decoded version reply.
- [Quest local character registration](2026-11-13-quest-local-registration.md) — Trace and verify local character creation with a loopback server and SQLite storage.
- [Quest socket-event trace](2026-11-13-quest-socket-event-trace.md) — Statically inspect the installed client and SocketWrench control to narrow connection-state and receive-data callbacks.
- [Quest local login](2026-11-13-quest-local-login.md) — Set a local password for an existing character and trace the Quest sign-in exchange.
- [Quest in-game chat relay](2026-11-13-quest-chat-relay.md) — Capture the Quest chat send frame and relay it between signed-in local clients.
- [Quest music and audio troubleshooting](2026-11-13-quest-music-audio-troubleshooting.md) — Check the installed MIDI tracks, game sound setting, and CrossOver audio path.
- [Enable Quest music](2026-11-13-enable-quest-music.md) — Back up the client config and enable the game's sound setting.
- [Quest world entry and first encounter](2026-11-13-quest-world-entry.md) — Load Llirrem and the player sprite after sign-in, install the archived Monster Pack, and verify a local Slime encounter.
- [Quest protocol playthrough](2026-11-13-quest-protocol-playthrough.md) — Correlate LoopHero's local Quest traffic with movement and static receive handlers; document command meanings and unresolved payload fields.
- [Quest loading status investigation](2026-11-13-quest-loading-status-investigation.md) — Investigate the persistent loading label and follow the encounter-return refresh clue without guessing a protocol reply.
- [Save local Quest battle progress](2026-11-13-quest-battle-saves.md) — Trace character updates, persist supported stats and mastery, and recover the visible stats from the pre-upgrade session.
