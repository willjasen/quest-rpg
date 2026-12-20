# F18: Browser UI, asset coverage and audio

**Status:** Functional prototype presentation; native-experience parity incomplete. [Roadmap](../README.md).

## Existing behavior and evidence

[Solo packaging](../../runbooks/2026-12-19-browser-solo-play.md) loads the authorized map/tilesheet/generic sprite and optional Slime portrait automatically through static paths. The [asset galleries](../../runbooks/2026-12-19-monster-portrait-gallery.md) show 144 Monster Pack portraits, 20 installer illustrations and 238 ID-labeled embedded bitmap resources. Five additional map files and eight MIDI tracks are downloadable; their gameplay/audio behavior is not implemented. Solo combat still supports only the Slime record, and the illustrations do not implement original screens.

## Objective and scope

Extend asset coverage and usable browser screens for supported features, then recover/implement justified audio behavior. Do not recreate completed basic packaging or redistribute original assets without authorization.

## Dependencies and unresolved decisions

- Asset research has no prior feature prerequisite; screen integration consumes the relevant F02/F06-F15 state contracts.
- Recover artwork/animation formats, appearance mapping, UI behavior and music/effect triggers. Determine licensing and browser MIDI/decoder capability before choosing an audio path.

## Implementation plan

1. Catalog and package verified visual and media resources; maintain explicit download-only status for maps and MIDI until their behavior and playback are supported. Exclude executables and character data.
2. Provide world/battle/inventory/service views driven by actual state, with keyboard access, clear focus, modal cancellation rules and reduced-motion support.
3. Separate appearance preview from committed artwork, and report missing assets rather than silently substituting unrelated content.
4. Add opt-in/muteable browser audio after a supported playback method is established, respecting autoplay restrictions and user volume preferences. Document any replacement/transcoding as an approved adaptation.

## Acceptance criteria

- Supported assets load automatically under static and subdirectory hosting; no asset picker or game backend is required.
- Controls remain usable by keyboard and do not bypass game-state guards.
- Missing assets/audio fail visibly without changing gameplay state.
- Original assets remain private unless redistribution is authorized; audio starts only through permitted user interaction.
