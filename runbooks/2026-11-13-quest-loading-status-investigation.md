# Quest loading status investigation

## Objective and initial state

Investigate the persistent `Please wait...game is loading...` label shown in the user's Quest Beta 4.4.1 screenshot. The screenshot also shows Llirrem, the player sprite, and a functioning chat pane, so the rendered world is at least partly available. Work began from GitHub commit `0c315fe`; the task worktree now includes the newer `origin/main` command-map and playthrough updates through `d38e84a` on `codex/quest-loading-stall`. See the [world entry runbook](2026-11-13-quest-world-entry.md) for the prior CrossOver observation.

## Findings and changes

- Startup code dispatches client requests `otbag`, `lc`, `lbp`, `load_motd`, and `getweather`; the local server did not recognize `lc` and logged it as unsupported.
- The available notes and client traces do not establish an `lc` response format or prove that this command controls the loading label. Sending a speculative response could alter the client protocol, so this change only recognizes the request and sends no reply.
- Updated protocol notes and a focused synthetic test to preserve that evidence boundary.
- The 4.4.1 client disassembly confirms the login-success path sends `otbag`, `lc`, `lbp`, and `load_motd`, then proceeds to `getweather`. The `load_motd` receive branch opens the main form once and appends the MOTD to the chat log.
- The main-form resource contains the literal `Please wait...game is loading...` label and the screenshot shows its map and player rendered. No evidence ties this static label to `lc` or a server-side clearing command. The separate command `25` branch is combat text, not a world-ready signal.
- The user reports the label goes away after encountering a monster and fleeing. This points to an encounter-return transition as the trigger that refreshes the visible state. It is evidence from runtime observation, not proof that the server's encounter response itself clears the label; the flee exchange has not been captured.
- Reviewed the newly merged [client command map](../protocol/client-command-map.md) and [protocol playthrough](2026-11-13-quest-protocol-playthrough.md). They add `corpselist` as a map-load request with a client response handler, and list `126`, `79`, `56`, and `set_stats_run_battle` as unresolved combat-related tokens. `corpselist` is a possible world-refresh lead, while the combat tokens are possible flee-action leads; neither is yet tied to the label disappearing. The playthrough's capture recipe filters by the active client's loopback source port and keeps captures in `/tmp`.
- Pulled the newer `origin/main` state into this branch by merging it, preserving already-published task commits. The mainline now recognizes and logs `lc` as a probable clan-list request without replying; no guessed response was added.

## Verification and remaining work

- `python3 -m unittest discover -s scripts/tests` passed all 8 tests; Python compilation and `git diff --check` passed.
- A CrossOver restart with the updated listener and observation of the loading label: not performed. The user's running client/session was left untouched.
- Capture the loopback traffic from `95` encounter request through the flee action and return to the map. Correlate the first outgoing command after the user selects flee against the unresolved combat tokens and `corpselist`, and inspect the client parser branch before adding any response. No flee packet has been observed yet; do not invent one.
