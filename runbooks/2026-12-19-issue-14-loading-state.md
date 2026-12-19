# Issue 14 loading-state evidence boundary

## Objective

Start work on issue #14 without inventing a server response for the native Quest Beta 4.4.1 loading-label state.

## Initial state

The persistent `Please wait...game is loading...` label appears after world entry. The map and player are visible, and the label reportedly clears after an encounter and flee. The exact outgoing command and receive transition were not captured. Static evidence identified `corpselist` and unresolved combat tokens, but did not establish a response schema or clearing mechanism.

The local loopback server already identified `lc` and `corpselist` as observed but unresolved commands and sent no reply for either.

## Actions

- Reviewed the existing [Quest loading status investigation](2026-11-13-quest-loading-status-investigation.md).
- Confirmed `scripts/quest_registration_server.py` has explicit no-reply handling for `corpselist`.
- Added a focused unit test that proves `corpselist` remains recognized without a guessed reply.

## Verification

- Run `python3 -m unittest scripts.tests.test_quest_registration_server.RegistrationTests.test_corpselist_request_is_recognized_without_a_guessed_reply`.

## Final state

The repository now explicitly tests the no-reply behavior for `corpselist`. It does not claim that `corpselist` controls the loading label or that the native flee exchange has been captured.

## Remaining work

- Capture loopback traffic from an encounter through flee and return to the map.
- Correlate the first relevant flee command and receive transition against `corpselist`, `126`, `79`, `56`, and `set_stats_run_battle`.
- Inspect the client parser branch before implementing any response.
- Do not send a guessed reply or change protocol behavior.
