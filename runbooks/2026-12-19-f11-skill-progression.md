# F11 skill progression

## Objective and initial state

Implement only the supported solo skill progression behavior for [issue #33](https://github.com/willjasen/quest-rpg/issues/33), using bounded decompilation evidence rather than inferring mechanics from the feature plan. The isolated issue branch initially started at `origin/main` commit `0fffea1378650a422d57ec72c4913d7abc2579e1`. Before finalizing, fetched the newer `origin/main` at `8bd65f6f09a4ce8582225f9b75cba05ffc01ca91` and synchronized the task branch with it.

Read `AGENTS.md`, the [Quest decompilation guide](../docs/quest-decompilation-guide.md), and current [F11 evidence](../docs/features/11-skill-progression.md). Issue #33 remains open. Existing open issues #25, #31 and #32 already track native character initialization, weapon-critical integration and save/load work; no duplicate follow-up issue was needed.

## Source and bounded analysis

- Archived installer: `archive/quest/quest-beta-4.4.1-full-installer.exe`, SHA-256 `423f7e3875b9777244c7c69bce54a82b7b6fe866dc31a4cd059b548c78d92a6c`.
- Extracted client: 4,521,984-byte PE32 x86, SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. The installer and client were not executed.
- RetDec 5.0, commit `53e55b4b26e9b843787f0e06d867441e32b1604e`; private source, outputs and logs are under `~/.copilot/session-state/a28c842f-1426-439f-8efd-d7eee263a422/files/f11-retdec-20261219/`.
- Bounded command from the repository root (with `PRIVATE_ROOT` set to the session's private files directory):

  ```sh
  retdec-decompiler --timeout 300 --max-memory 4294967296 \
    --select-ranges 0x486ec0-0x487ce0,0x4d8a60-0x4d9320,0x4daa40-0x4daef0,0x4dd8d0-0x4ddd33 \
    --output "$PRIVATE_ROOT/f11-retdec-20261219/skill-routines.c" \
    "$PRIVATE_ROOT/f11-retdec-20261219/client.exe"
  ```

RetDec reported that no matching Visual Basic 6 plugin was found and emitted control-flow graph warnings. Its recovered handlers and calls were therefore checked against the corresponding native instructions; the analysis is bounded code evidence, not proof of server-side behavior.

## Recovered behavior and limits

- `0x487080` adds points to the selected skill's cumulative counter and compares it with `(skill + 3) ** 2 * (skill + 2)`, calculated at `0x487050`. On qualification it calls `0x487BB0` once. That handler adds approximately `0.2` and rounds the skill to one decimal. No counter reset appears in the bounded handlers.
- The enemy-defense miss path awards five points each to Dodge and Parry before continuing to the defensive roll. Successful Dodge awards `trunc((level + 120) / 20)`; successful Parry awards `trunc((level + 120) / 40)`. Updates remain in native order so an earlier award can affect a later comparison.
- Native starter skill values and verified training handlers/costs remain unresolved. The Barracks handler opens the clan log; this does not establish a training service. Do not invent training actions, costs, caps or passive gains.

## Implementation and verification

- Added shared bounded progress/increase logic, integrated the recovered defensive awards in action order, and displayed supported Unarmed, Dodge and Parry skill values and counters.
- Persisted counters in the existing v1 browser save shape; legacy saves without counters initialize them to zero. Save validation accepts finite nonnegative fractional skill values so the recovered one-decimal increases survive reloads.
- Added Playwright coverage for action ordering, increases, reload persistence and legacy-save compatibility.
- The first focused test attempt exposed that fractional skill values were rejected by integer-only save validation. Updated validation and reran successfully:

  ```sh
  .venv/bin/python -m unittest \
    web.tests.test_movement_playwright.SoloMovementTests.test_defensive_skill_progress_increases_in_action_order_and_persists \
    web.tests.test_movement_playwright.SoloMovementTests.test_legacy_solo_save_defaults_missing_skill_counters
  .venv/bin/python web/tests/test_movement_playwright.py
  git diff --check
  ```

Both focused Playwright tests passed. The complete movement Playwright suite passed all 26 tests; `git diff --check` passed.

## Final state and remaining work

The recovered solo defensive award paths are implemented, but F11 is not complete for native initialization, training or weapon-critical callbacks. Keep those boundaries explicit and continue through the existing related issues: [#25](https://github.com/willjasen/quest-rpg/issues/25), [#31](https://github.com/willjasen/quest-rpg/issues/31) and [#32](https://github.com/willjasen/quest-rpg/issues/32). Private binaries and analysis outputs remain outside Git.
