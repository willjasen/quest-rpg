# Quest loading status investigation

## Objective and initial state

Investigate the persistent `Please wait...game is loading...` label shown in the user's Quest Beta 4.4.1 screenshot. The screenshot also shows Llirrem, the player sprite, and a functioning chat pane, so the rendered world is at least partly available. Work is based on GitHub `origin/main` commit `0c315fe` in an isolated `codex/quest-loading-stall` worktree. See the [world entry runbook](2026-11-13-quest-world-entry.md) for the prior CrossOver observation.

## Findings and changes

- Startup code dispatches client requests `otbag`, `lc`, `lbp`, `load_motd`, and `getweather`; the local server did not recognize `lc` and logged it as unsupported.
- The available notes and client traces do not establish an `lc` response format or prove that this command controls the loading label. Sending a speculative response could alter the client protocol, so this change only recognizes the request and sends no reply.
- Updated protocol notes and a focused synthetic test to preserve that evidence boundary.
- Static string search confirmed the loading label and repair warning exist in the archived client binary, but no callback mapping was established from that search. The label's cause remains unconfirmed.

## Verification and remaining work

- `python3 -m unittest discover -s scripts/tests` passed all 8 tests; Python compilation and `git diff --check` passed.
- A CrossOver restart with the updated listener and observation of the loading label: not performed. The user's running client/session was left untouched.
- Continue static tracing or perform an authorized loopback capture to determine the `lc` contract and the label's state transition before implementing a response.
