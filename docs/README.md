# Remaining features and implementation roadmap

For Quest-behavior research, use the [Quest decompilation guide](quest-decompilation-guide.md) alongside the relevant feature evidence. It documents the bounded static-analysis workflow and its provenance and fidelity limitations; it does not authorize client execution.

Planning baseline: 2026-12-19, source revision `b3af563`. These are plans, not implemented capabilities or recovered buildable native source.

## Goal and current state

Build a browser-native Quest client with useful server-free solo play. Do not stream or emulate the Windows client. Rust/WASM remains a requested but paused migration, not a requirement to replace working JavaScript immediately.

Already implemented: automatic static asset loading, Llirrem rendering and animated movement, Standard2 blocked-tile membership, solo encounter-tile guards, informational entrance panels, a recovered subset of Unarmed combat, defensive checks, initiative, fleeing, session rewards, capped allocation and defeat-exit HP/MP restoration. Connected registration, sign-in and chat remain a separate loopback prototype. Do not recreate these as new features.

Still provisional: starter character/skills, spawn, Slime data, native combat gauge thresholds and elapsed pacing, browser RNG/numeric equivalence and native movement cadence. The browser uses a separate 550ms presentation delay and a cancelable logical scheduler. Building services do not work and remaining tile actions are unresolved. Supported solo state autosaves locally; it is not a native save or cross-device backup. The exporter covers 86 candidates; successful export does not establish complete semantics.

This catalog covers the outstanding work evidenced by the current README and runbooks. It is not a claim that every feature of the historical game has been discovered.

## Feature catalog

Each link is a separate implementation plan. Dependencies refer to the needed contract or milestone, not necessarily completion of every part of the linked feature.

Each feature has an open tracking issue linking [PR #10](https://github.com/willjasen/quest-rpg/pull/10) and its implementation plan at the planning commit. Creating these issues does not resume paused work or approve unresolved adaptations.

| ID | Feature and plan | GitHub issue | Current gap / status | Required inputs |
| --- | --- | --- | --- | --- |
| F01 | [World movement and town safety](features/01-world-movement.md) | [#21](https://github.com/willjasen/quest-rpg/issues/21) | Native probe indexing and RNG order traced; browser conversion, cadence and other maps unresolved | Native movement/map evidence and probe cadence |
| F02 | [Entrances, interiors and exits](features/02-location-transitions.md) | [#22](https://github.com/willjasen/quest-rpg/issues/22) | Named/unresolved panels and browser return state exist; native exit raw-coordinate targets are partly recovered, but interior assets and browser conversion are unresolved | F01 coordinate contract; verified destination assets |
| F03 | [Character and enemy data](features/03-character-enemy-data.md) | [#25](https://github.com/willjasen/quest-rpg/issues/25) | Stable fixture records and supported selection exist; native starter, spawn and full enemy catalog remain unclaimed | Recovered initialization and encounter data |
| F04 | [Numeric and RNG compatibility](features/04-numeric-rng.md) | [#29](https://github.com/willjasen/quest-rpg/issues/29) | Only selected conversions match native behavior | Runtime arithmetic/RNG evidence |
| F05 | [Combat scheduling](features/05-combat-scheduling.md) | [#23](https://github.com/willjasen/quest-rpg/issues/23) | Initial initiative exists; ongoing turns are provisional | F03 actor state; F04 arithmetic/RNG contract |
| F06 | [Inventory and equipment](features/06-inventory-equipment.md) | [#24](https://github.com/willjasen/quest-rpg/issues/24) | Informational five-position display based on installed-client evidence; item model and equipment unavailable | F03 character schema; F04 numeric widths |
| F07 | [Armory trading](features/07-armory-trading.md) | [#26](https://github.com/willjasen/quest-rpg/issues/26) | Recovered category panel implemented; trading disabled pending stock, pricing and completion | F06; stock source and complete transaction rules |
| F08 | [Mining](features/08-mining.md) | [#27](https://github.com/willjasen/quest-rpg/issues/27) | The Mines setup/actions/resources absent | F06 resource storage; native mining rules |
| F09 | [Witch appearance changes](features/09-witch-appearance.md) | [#30](https://github.com/willjasen/quest-rpg/issues/30) | Eligibility, artwork and confirmation incomplete | F03 identity; F11 skill state; F18 appearance assets |
| F10 | [Barracks clan log](features/10-barracks-clan-log.md) | [#28](https://github.com/willjasen/quest-rpg/issues/28) | Native service identified; solo semantics conditional | Decision on server-dependent clan behavior; F19 for live clans |
| F11 | [Skill progression](features/11-skill-progression.md) | [#33](https://github.com/willjasen/quest-rpg/issues/33) | Defensive awards and cumulative fractional progress implemented; native initialization and weapon-critical integration remain | F03 skill initialization; F04 numeric contract |
| F12 | [Weapon and ranged combat](features/12-weapon-ranged-combat.md) | [#31](https://github.com/willjasen/quest-rpg/issues/31) | Only Unarmed subset implemented | F06 equipment; F11 callbacks; F05 turn state; F04 |
| F13 | [Spells](features/13-spells.md) | [#35](https://github.com/willjasen/quest-rpg/issues/35) | Spell catalog, MP costs and actions absent | F03 MP/INT; F05; F04; F14 for effect-bearing spells |
| F14 | [Status effects](features/14-status-effects.md) | [#36](https://github.com/willjasen/quest-rpg/issues/36) | Solo counter lifecycle model added; named effects and action hooks absent | F05 scheduling contract; #238 catalog; #239 secondary writer |
| F15 | [Progression, defeat and restart lifecycle](features/15-progression-restart.md) | [#37](https://github.com/willjasen/quest-rpg/issues/37) | Core subset exists; callbacks/exit/reset semantics incomplete | F02 map transitions; F05 combat boundaries; F04 |
| F16 | [Solo save/load](features/16-solo-save-load.md) | [#32](https://github.com/willjasen/quest-rpg/issues/32) | Browser-local autosave; slots, reset and migration remain | F03 schema; F15 snapshot boundary; F06/F11 adapters as added |
| F17 | [Rust/WASM engine migration](features/17-rust-wasm.md) | [#34](https://github.com/willjasen/quest-rpg/issues/34) | Paused scaffold; no active WASM gameplay | Explicit resumption; stable F04/F05/F15 engine contracts |
| F18 | [Browser UI, assets and audio](features/18-browser-ui-assets-audio.md) | [#38](https://github.com/willjasen/quest-rpg/issues/38) | Prototype UI, generic artwork and no native audio parity | Asset rights/formats; feature state contracts as integrated |
| F19 | [Connected-mode compatibility](features/19-connected-compatibility.md) | [#39](https://github.com/willjasen/quest-rpg/issues/39) | Optional parallel track; gameplay/server parity incomplete | Verified protocol and core state adapters; not needed by solo |

## Suggested delivery sequence

1. Recover and specify foundations: F01, F03 and F04; inventory/skill schemas from F06/F11 and asset needs from F18 can be investigated in parallel.
2. Make one building useful end-to-end, rather than adding more placeholder panels. Establish F02/F06, then choose Armory, Mining or Witch according to which native rules and data are actually available. Keep F10 behind its solo/server decision.
3. Complete combat fidelity incrementally: F05 and F11, then F12/F14/F13 and F15. Preserve the implemented normal-value subset while replacing only recovered gaps.
4. Extend F16 saves as features land, including deliberate reset, migrations and stronger multi-tab coordination. Finish the relevant F18 screens/assets/audio without blocking basic gameplay on cosmetic parity.
5. Resume F17 only after a bounded engine baseline is specified and resumption is approved. F19 can proceed independently where protocol evidence is sufficient; it must never become a solo runtime dependency.

These are proposed priorities, not dates or estimates. Recovery gates may change the sequence. Plan research can proceed before implementation dependencies are satisfied.

## Rules for executing and maintaining the plans

- Record evidence, missing evidence and browser-specific adaptations separately. Client requests do not establish server prices, authorization or acceptance. Never silently invent those rules.
- Keep native binaries, pseudocode, captures, credentials, character databases and original assets private and outside Git. Only summarize verified findings; preserve loopback-only probes and run one Quest app at a time.
- Keep solo offline from the game protocol. Static HTTP delivery is expected; no Quest server, gateway, account or asset file picker is required for solo play.
- Acceptance criteria describe future completion, not checks already run. Do not add/run tests or perform gameplay/native execution without the required user authorization. Documentation creation does not authorize resuming Rust, changing services or implementing any feature.
- Preserve unrelated paused edits. Implement each bounded change with its dated runbook, accurate README/index updates and task-owned commits. Leave PRs open unless merging is explicitly requested.
- When work lands, update this catalog and its feature plan: record the completed slice, evidence links and remaining gates. Do not modify older runbooks or mark an entire feature complete because its UI opens.

## Evidence

Start with the [project status](../README.md), [solo rules](../runbooks/2026-12-19-solo-recovered-rules.md), [world collision](../runbooks/2026-12-19-world-collision-recovery.md), [building services](../runbooks/2026-12-19-building-services-recovery.md), [attack recovery](../runbooks/2026-12-19-quest-attack-recovery.md), [enemy turns](../runbooks/2026-12-19-quest-enemy-turn-recovery.md), [progression](../runbooks/2026-12-19-quest-progression-recovery.md) and [restart recovery](../runbooks/2026-12-19-quest-restart-recovery.md). Newer findings supersede historical limitations; for example, service slots are now resolved even though the older world runbook records them as unresolved.
