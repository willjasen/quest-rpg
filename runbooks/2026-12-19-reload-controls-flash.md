# Saved-game reload controls flash

## Objective and initial state

Fix [issue #197](https://github.com/willjasen/quest-rpg/issues/197): About,
Forum Archive and Attribution appeared during a saved-game reload. The
[previous homepage flash fix](2026-12-19-refresh-homepage-flash.md) hid the
solo entry but not these controls. This is a browser UI change, not native
gameplay behavior.

## Actions

- Extended the delayed-reload Playwright case to sample both the solo entry
  and controls before the world appears. It reproduced visible controls.
- Initially hide the controls, then reveal them once startup resolves,
  preserving their normal location and access on restoration errors.

## Verification and final state

Five focused Chromium Playwright cases passed with
`/tmp/quest-rpg-playwright-venv/bin/python -m unittest -v`, covering delayed
reload, failed restore, corrupt save, homepage controls and popup interaction.
The delayed-reload case failed before the fix because the controls were visible.
The user's deployed browser tab was not accessible for direct verification.
