# Grass Slime battles

## Objective and initial state

Add a playable Slime encounter when walking in grass. The [browser encounter preview](2026-11-13-web-character-encounter.md) only displayed the server's fixed Slime; [walking](2026-11-13-smooth-browser-movement.md) was already animated and local-only. Preserve the existing character database and keep the original battle protocol distinction clear.

## Actions

- Inspected the installed `standard2.bmp` and map records. One-based tiles 5, 6, and 146 look like grass; tile 146 occurs near the provisional starting view. Tile 242 is cobblestone, not grass. These visual classifications are provisional, not recovered encounter-zone rules.
- At each completed step onto those tiles, choose a 12% chance to send the existing `95:1:0` request. The manual encounter button remains available when stationary. Clear held and queued input, block movement while waiting or fighting, and ignore unsolicited responses.
- Use a modal local-only battle: each attack deals 2 HP, surviving Slimes retaliate for 1 HP, and fleeing preserves current local HP. On defeat, restore local HP and return to the provisional starting view. No rewards or battle state are sent to the server or saved. On timeout or unsupported responses, disable encounters until reload to avoid attributing a late response to a new request.

## Verification and final state

- JavaScript syntax and Git whitespace checks are recorded in the pull request. No automated or manual tests were run for this task.
- The running gateway serves the changed browser files without a server restart. Reloading creates a new connection and discards the current browser's unsaved position and HP; the character database is unchanged.

## Remaining work

Recover the original battle protocol, encounter zones and rates, collision rules, server-authoritative health, rewards, progression, synchronization, and persistent movement.
