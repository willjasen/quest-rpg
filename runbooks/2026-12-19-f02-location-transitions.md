# F02: Location transitions

## Objective

Extend the existing solo entrance panels so every verified or unresolved entrance has an explicit browser transition lifecycle, while preserving movement and encounter guards and not claiming native interior or exit parity.

## Initial state

Issue #22 listed named entrances for Mining 249, Armory 119/120/143, Witch 329 and Barracks 330. Tiles 23/33 remained unresolved. Existing code opened named or unresolved panels but did not keep an explicit transition state or destination/return context.

## Actions

- Catalog verified destinations in `web/app.js`: Mining to The Mines, Armory to the Armory service view, Witch to the appearance service and Barracks to the clan log.
- Keep tiles 23/33 under an unresolved destination entry.
- Add `idle`, `entering`, `open` and `exiting` location-transition state.
- Retain the browser return position and tile in a context object; on close, clear held/queued movement and restore map focus.
- Show the destination and transition state in the location dialog. The UI explicitly labels the browser return position as a placeholder.
- Preserve existing input and encounter guards while the dialog is open; no gold, inventory, stats or appearance state changes.

## Verification

- Static review confirms the location dialog has a destination, transition status and no recovered-state mutation.
- The existing movement guard prevents automatic/manual encounters while `locationDialog.open`.
- The close/cancel path requires the dialog to be open and in `open` state before closing.
- `git diff --check` should be used for whitespace validation.

No native client or gameplay was run, and no tests or asset files were added.

## Final state

The browser now has explicit entrance-panel transition state and honest unresolved-destination handling. Named locations remain service/interior placeholders; native interior maps, transactions, Witch changes, clan data, mining outcomes and raw-to-browser exit-coordinate conversion remain out of scope.
