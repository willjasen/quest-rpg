# F18 browser asset status

## Objective

Implement the first Issue #38 browser asset-coverage slice: expose the availability of required and optional supported assets while preserving gameplay fallbacks.

## Initial state

The solo browser loaded the Llirrem map, tilesheet, character sprite sheet and Slime portrait through relative static paths. Map failures opened a dialog, character artwork fell back to a dot, and missing portrait artwork set battle status text, but the UI did not show a consolidated asset-state view.

## Actions

- Added an asset-status section to the solo world view for the Llirrem map, character artwork and Slime portrait.
- Marked map and character status as available or unavailable when loading completes.
- Marked the Slime portrait as loading, available or unavailable for normal and restored battles.
- Kept character fallback rendering and battle controls independent of missing artwork.
- Added Playwright coverage for missing character and enemy artwork.

## Verification

- Targeted missing-character and missing-enemy Playwright tests: passed.
- Full suite: `python3 -m unittest discover -s web/tests -v` — 35 tests passed.
- Git whitespace: `git diff --check` — passed.

## Final state

Supported solo assets now have an explicit visible availability state. Missing map assets still block solo start and missing optional character or enemy art leaves the game usable with existing fallbacks.

## Remaining work

Authorized asset cataloging, complete supported-feature screens, and opt-in browser audio remain under Issue #38. Original Quest assets stay private unless redistribution is authorized.
