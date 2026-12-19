# Web world entry

## Objective and initial state

Allow an existing local character such as LoopHero to sign in and see a browser-native world view. The [web prototype](2026-11-13-native-web-client.md) supported sign-in but only showed starter HP and chat. The existing Quest server uses the same character database as the Windows client. Its starter stats and world responses are placeholders; see the [world entry runbook](2026-11-13-quest-world-entry.md).

## Actions

- Added an optional `--assets-dir` gateway argument. It serves only `maps/llirrem.qmp` and `graphics/standard2.bmp` from an installed Quest directory; neither game asset is copied into Git.
- The browser loads those assets after successful sign-in, draws Llirrem on a canvas, and permits local exploration with arrow keys or on-screen controls. The dot and center-map starting position are provisional; movement is not persisted, collision is not implemented, and no movement packets are sent.
- The observed Llirrem file begins with a length-prefixed UTF-16LE tilesheet name and two little-endian 16-bit dimensions, followed by three-byte records. Rendering the second and third bytes as one-based tiles in the 32-pixel tilesheet produced a coherent map in the browser. The first record byte and trailing bytes remain unconfirmed; the renderer does not use them to infer collision or game state.

Run the gateway with the installed Quest path as described in the [README](../README.md#browser-prototype). It remains loopback-only; keep the game assets and credentials outside Git.

## Verification

- A disposable server and database, not the existing character database, accepted a synthetic character's browser sign-in. The browser displayed the server MOTD, HP, and Llirrem; clicking the right control updated the displayed local coordinates.
- Confirmed the live server's database contains LoopHero and a password record, without reading or changing the password.
- Python gateway syntax and Git whitespace checks passed. The original character's browser sign-in requires the user to enter its password; it was not attempted by the agent.

## Remaining work

Recover the actual spawn position, map record semantics, collision, original character sprites, movement and world synchronization, interactions, encounters, combat, and persistent progression. The map view is not yet a playable replacement for the Windows client. A remote deployment would also require a separate security design.
