# Character stats layout

## Objective and initial state

Replace the browser solo view's dense one-line character stats with a readable layout while preserving all current values, progression and saved-game behavior. The resources, attributes and skills were concatenated into `#stats` and `#skill-progress`.

## Actions

- Group level, HP, MP, XP and gold into labeled resource cards; show HP/MP and skill progress indicators.
- Present STR, DEF, DEX and INT as attribute cards, and Unarmed, Dodge and Parry as separate skill cards.
- Use responsive CSS grids and update text and progress values from the existing character model.
- Add Playwright assertions for initial values, awarded rewards, skill progress after combat/save restore, and a narrow viewport.

## Verification and final state

Six focused Playwright cases passed: initial values and narrow layout, rewards, defensive skill progression and reload, battle/allocation restoration, legacy-save defaults, and unchanged stats in the Armory. The existing pinned Playwright dependency was installed in `/tmp/quest-rpg-playwright-venv`; Chromium was installed with `--only-shell`. The test command was:

```sh
/tmp/quest-rpg-playwright-venv/bin/python -m unittest \
  web.tests.test_movement_playwright.SoloMovementTests.test_solo_starter_and_slime_use_documented_fixture_values \
  web.tests.test_movement_playwright.SoloMovementTests.test_solo_rewards_use_the_selected_enemy_record_values \
  web.tests.test_movement_playwright.SoloMovementTests.test_defensive_skill_progress_increases_in_action_order_and_persists \
  web.tests.test_movement_playwright.SoloMovementTests.test_reload_restores_battle_rewards_and_partial_allocation \
  web.tests.test_movement_playwright.SoloMovementTests.test_legacy_solo_save_defaults_missing_skill_counters \
  web.tests.test_movement_playwright.SoloMovementTests.test_armory_categories_keep_unrecovered_trading_unavailable
```

`git diff --check` passed.

The reload test now waits for the world to finish restoring before comparing the rendered stats, avoiding a pre-existing startup timing race. No game rules, save fields, or project dependencies changed.

## Remaining work

None.
