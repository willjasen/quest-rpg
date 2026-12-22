# Remaining verified Quest client assets

## Objective and initial state

Add useful assets from the installed Quest Beta 4.4.1 client that were not in the browser package. The existing web package contained bitmap resource ID 264 as its sprite sheet, along with the previously cataloged 144 Monster Pack portraits and 20 standalone installer illustrations. The original installer and extracted executable remain private; only selected media is checked in.

Related history: [monster portrait and client artwork galleries](2026-12-19-monster-portrait-gallery.md), [static solo package](2026-12-19-browser-solo-play.md), and [game asset packaging](2026-12-19-netlify-game-assets.md).

## Inventory and actions

The exact-hash Beta 4.4.1 `client.exe` has 239 RT_BITMAP resources. Resource ID 264 is already published; the other 238 are now extracted into `web/game-assets/client-resources/bitmaps/` and cataloged by numeric ID, dimensions and bit depth. The reusable `scripts/extract_quest_bitmap_resources.py` verifies the source file size and SHA-256, validates uncompressed DIB metadata, defaults to preview mode and requires `--apply` plus a new output directory to write.

Five additional QMP maps (`PKmap`, `Rothar`, `dungeon`, `noslin`, `velgrad`) and eight original MIDI tracks are included in `web/game-assets/maps/` and `web/game-assets/music/`. The browser gallery labels the bitmap IDs without guessing their meaning and exposes maps/MIDI as downloads only. No executable, character data, or runtime support was added; these map files do not add playable locations and MIDI playback is not implemented.

The gateway serves allowlisted files from an installed asset directory. Static packaging copies the checked-in catalogs and previews and verifies that map/music catalogs match their allowlists. The artwork panel displays lazy-loaded bitmap previews and exact-name download links.

## Verification

- Extractor preview reported 238 bitmap files plus a catalog; the explicit apply generated 238 BMPs and `bitmaps.json`.
- Focused browser test verifies all 238 images decode, all five map and eight MIDI links load, and the gallery counts match.
- Static package preview, script unit tests, syntax checks, and `git diff --check` are recorded in this task's completion update.

## Final state and remaining limits

Assets are available in the browser gallery and static package. Exact semantic identification of numeric bitmap resources, gameplay for additional maps, and browser MIDI playback remain unresolved and were not inferred from the resource inventory.
