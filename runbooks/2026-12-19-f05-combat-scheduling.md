# F05 combat scheduling

## Objective

Replace the browser prototype's fixed 550ms alternation with one authoritative, cancelable combat turn scheduler while preserving recovered initiative and enemy-ready precedence.

## Initial state

Issue #23 called for a nonblocking browser phase/gauge state, canceled battle handling and one-owner turn dispatch. Existing enemy-turn recovery established the native gauge setup and scheduler, enemy tie priority and unresolved native control-property thresholds. The previous solo implementation used a fixed player/enemy phase alternation and could leave a pending timeout after a tab suspension or dismissal.

## Actions

- Added logical player and enemy gauge fields to solo battle state.
- Added a combat generation token and scheduled-actor state to invalidate stale timeout callbacks.
- Added enemy tie precedence to the readiness resolver.
- Kept initiative-based initial ownership.
- Moved player/enemy controls behind the active phase and disabled repeated input immediately.
- Added visibility handling that cancels the enemy presentation timeout while hidden and reschedules it on resume.
- Added dismissal handling that cancels pending enemy turns and preserves the canceled-turn status.
- Added scheduler cancellation at encounter entry and encounter-error setup boundaries.
- Kept native elapsed pacing separate from the provisional 550ms browser presentation delay.
- Updated the browser battle description, project status and roadmap language.

## Verification

Run the focused browser combat test and the complete browser suite:

```sh
.venv/bin/python -m unittest web.tests.test_movement_playwright.SoloMovementTests.test_solo_combat_rejects_extra_actions_and_cancels_pending_turn -v
.venv/bin/python -m unittest discover -s web/tests -v
```

The focused combat test and all 13 movement/encounter Playwright tests passed after the
post-rebase cancellation-lifecycle update.

Fresh Ghidra 12.2 headless verification also completed against the installed Beta 4.4.1
`client.exe` (SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`).
The macOS x86-64 native decompiler was built locally, and the read-only project export
completed for `gauge_setup` at `0x4D8250` and `turn_scheduler` at `0x4DD420`. The
export's pseudocode confirms readiness checks, player-gauge increment, enemy-gauge
counter suppression, enemy overwrite on a simultaneous ready state, timer disablement,
and final player/enemy dispatch. The native control-property values and elapsed pacing
remain unresolved; the browser 550ms delay remains explicitly provisional.

## Final state

The browser now has explicit logical scheduling and stale-callback cancellation. Native control-property thresholds, status-counter increment rules and exact elapsed timing remain unresolved and are not claimed.

## Remaining work

Recover native gauge thresholds and counter initialization, skill/status reset semantics and named effect scheduling. Apply native timing only after elapsed pacing is established.
