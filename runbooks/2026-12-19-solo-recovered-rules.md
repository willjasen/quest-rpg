# Solo recovered rules

## Objective and initial state

Apply recovered behavior to the existing JavaScript browser solo mode. Read the solo, attack, enemy-turn, progression and restart runbooks. Preserve connected behavior, paused Rust/WASM files, character data and local services.

## Implementation

Ported the normal-value subset of the [attack](2026-12-19-quest-attack-recovery.md), [enemy-turn](2026-12-19-quest-enemy-turn-recovery.md), [progression](2026-12-19-quest-progression-recovery.md) and [restart](2026-12-19-quest-restart-recovery.md) findings:

- Unarmed power `2.25 * DEX + 1.75 * STR`, scaled by capped current/max HP and floored. The Unarmed multiplier is one; equipment contributes zero. Preserve zero-to-one before the level/skill control check; compare its roll against three times the fixed skill.
- Enemy HP scaling, DEF/3 mitigation capped at 95%, nearest/even conversion and minimum before sequential miss/Dodge/Parry checks. No second minimum after quarter-damage Parry. Defensive skills stay fixed: incomplete training callbacks are not simulated.
- Original first-actor initiative condition, followed by a cancelable logical gauge scheduler. Native gauge thresholds and status-counter scheduling are not emulated; the 550ms enemy-presentation delay remains provisional.
- Conditional escape using the rounded single-precision DEX ratio and the cycling three-attempt counter. Failed escape gives the enemy a turn; Escape-key dismissal uses the same attempt and cannot bypass a pending enemy turn.
- XP/gold formulas and one-time victory credit. Preserve the second reward use in the level comparison, a single level increment, unchanged cumulative XP, and assignment of five points.
- Six allocation slots map to maximum HP, STR, DEF, DEX, INT and maximum MP. Add/remove controls enforce three per slot, refunds and a total of five. Movement, Escape and leaving are blocked until application; repeat submissions cannot apply stats again. Increasing maxima does not restore current HP/MP.
- Clear the allocation slots and initialize the inactive point pool on each encounter setup. Only a level increase exposes allocation controls.
- Defeat clears gold and applies the level-dependent XP penalty without reducing level. Leave Area restores current HP/MP to maxima; the existing provisional starting tile is retained because raw restart coordinate conversion remains unknown.

Added session stat display and an allocation form. Solo uses a separate browser-only character and opens no WebSocket. Connected mode retains fixed 2/1 damage, its existing flee/recovery behavior and no reward synchronization.

Provisional fixtures are HP 23/23, MP 0/23, attributes 1, Unarmed 1, Dodge/Parry 0 and Slime HP 5/power 1. JavaScript `Math.random`, double arithmetic and selected nearest/even/single-precision conversions are not a complete VB6 RNG/x87 implementation. Skill progression, critical weapon techniques, spells, named statuses and equipment are excluded rather than guessed.

## Verification and final state

JavaScriptCore's native syntax checker accepted the saved JavaScript without executing it. Git whitespace checks passed. No tests or game playthrough were run, per repository instructions.

Refreshed only `app.js`, `index.html` and `style.css` in the existing ignored `dist/quest-web` package:

```sh
cp web/app.js web/index.html web/style.css dist/quest-web/
curl --fail --max-time 5 -s http://127.0.0.1:8083/app.js | cmp web/app.js -
curl --fail --max-time 5 -s http://127.0.0.1:8083/ | cmp web/index.html -
curl --fail --max-time 5 -s http://127.0.0.1:8083/style.css | cmp web/style.css -
```

All three served files match the sources and remain ignored by Git. Existing assets were unchanged. Did not invoke locally modified paused packaging/WASM tooling, install dependencies, start/restart services, or touch the unrelated port 8080. The existing solo site is responsive on port 8083; reload to load the new rules, discarding previous unsaved browser state.

Only browser source and current documentation belong to this milestone. Preserved the paused Rust scaffold, package/gateway edits, original binaries, credentials and character data.

## Remaining work

Recover gauge thresholds, skill reset/training semantics, equipment and starter values, spells/statuses, restart map callbacks and full numeric compatibility. Durable browser saving is not introduced; all solo state resets on reload. Rust/WASM remains paused.
