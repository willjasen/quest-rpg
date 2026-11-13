# Quest loading status investigation

## Objective and initial state

Investigate the persistent `Please wait...game is loading...` label shown in the user's Quest Beta 4.4.1 screenshot. The screenshot also shows Llirrem, the player sprite, and a functioning chat pane, so the rendered world is at least partly available. Work is based on GitHub `origin/main` commit `0c315fe` in an isolated `codex/quest-loading-stall` worktree. See the [world entry runbook](2026-11-13-quest-world-entry.md) for the prior CrossOver observation.

## Findings and changes

- Startup code dispatches client requests `otbag`, `lc`, `lbp`, `load_motd`, and `getweather`; the local server did not recognize `lc` and logged it as unsupported.
- The available notes and client traces do not establish an `lc` response format or prove that this command controls the loading label. Sending a speculative response could alter the client protocol, so this change only recognizes the request and sends no reply.
- Updated protocol notes and a focused synthetic test to preserve that evidence boundary.
- The 4.4.1 client disassembly confirms the login-success path sends `otbag`, `lc`, `lbp`, and `load_motd`, then proceeds to `getweather`. The `load_motd` receive branch opens the main form once and appends the MOTD to the chat log.
- The main-form resource contains the literal `Please wait...game is loading...` label and the screenshot shows its map and player rendered. No evidence ties this static label to `lc` or a server-side clearing command. The separate command `25` branch is combat text, not a world-ready signal.
- The user reports the label goes away after encountering a monster and fleeing. This points to an encounter-return transition as the trigger that refreshes the visible state. It is evidence from runtime observation, not proof that the server's encounter response itself clears the label; the flee exchange has not been captured.

## Verification and remaining work

- `python3 -m unittest discover -s scripts/tests` passed all 8 tests; Python compilation and `git diff --check` passed.
- A CrossOver restart with the updated listener and observation of the loading label: not performed. The user's running client/session was left untouched.
- The current level 1 encounter prototype can trigger this UI transition without implementing combat completion. Capture the loopback traffic from encounter through flee to identify the exact client request and server response associated with the label disappearing. No flee packet has been observed yet; do not invent one.
