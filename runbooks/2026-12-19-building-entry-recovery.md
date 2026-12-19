# Building entry recovery

## Objective and initial state

Continue outstanding native recovery and address enterable buildings doing nothing in the browser. Read [world collision recovery](2026-12-19-world-collision-recovery.md). Solo currently has tile collision and encounter eligibility but no building/door dispatch. Rust/package/gateway edits remain paused and must be preserved; the existing solo site runs on loopback port 8083.

## Investigation and actions

`0x4B7480` dispatches tile 249 to Mining, tiles 119/120/143 to Armory, tile 329 to Witch and tile 330 to Barracks. Decoded the exact referenced literals (`0x415F74`, `0x41FA5C`, `0x42C384`, `0x41D864`) and cross-checked the conditional branches against bounded assembly. Tiles 23/33 on Llirrem enable a separate entrance-action control; their destinations remain unresolved. They must not be named Piggy's Pub by guesswork.

Added the native world/location-state routine at `0x4C1740` and location-exit routine at `0x4B31E0` to the exporter, plus building-name literal references. The former calculates map-specific distance from town and includes an Armory-specific movement guard. The latter resets movement/UI controls and chooses location-specific raw exit coordinates, including a Piggy's Pub branch. These are not yet a recovered geographic safe-town boundary or a verified browser tile-coordinate conversion. An earlier candidate at `0x4C11A0` was a drawing routine, so it was discarded.

Implemented only the understood entrance/UI subset in solo play: reaching a known trigger opens a named panel and stops held/queued movement before encounter checks. Unresolved entrance tiles expose a manual Open Building entrance action. Panels report missing services explicitly; no gold, stats or inventory change. Return to map/Escape closes the panel at the same entrance position, rather than applying guessed native teleport coordinates. All keyboard/button movement and encounter entry paths are guarded while the panel is open. Connected behavior is unchanged.

The native service calls at object slots `0x8E8`, `0x8EC`, `0x8F0` and `0x79C` are not fully mapped. Trading, training, Witch services, mining rewards, prices and interior maps remain unimplemented. Do not substitute invented transactions or free healing.

Read-only exports used a new private directory each time:

```sh
JAVA_HOME=/path/to/jdk "$GHIDRA_HOME/support/analyzeHeadless" \
  "$PWD/dist/quest-decompilation/projects" QuestClient \
  -process client.exe -noanalysis -readOnly -scriptPath "$PWD/scripts/ghidra" \
  -postScript QuestDecompile.java /new/private/output
```

For manual exploration after refreshing the existing solo site: the nearby Barracks entrance is `(94, 99)` and Armory entrances are `(101, 96)` / `(102, 96)`; Mining is `(69, 105)` and Witch is `(129, 169)`. These coordinates come from the installed Llirrem map, not an executed client or gameplay check.

## Verification and remaining work

The final read-only exporter compiled and completed all 58 candidates. JavaScriptCore accepted the final JavaScript without execution; static HTML inspection confirmed unique IDs and every new location selector. Git whitespace checks passed. The original client's SHA-256 is unchanged. No tests, gameplay, original-client execution or character-data access occurred.

Copied only `web/app.js` and `web/index.html` into the existing ignored `dist/quest-web/`. `curl --fail --silent http://127.0.0.1:8083/app.js | cmp web/app.js -` and equivalent HTML/CSS comparisons confirmed the running site serves the source files. No new server or Quest app was started. Paused changes and unrelated port 8080 were untouched.

Final state: entrance dispatch and explicit service limitations are served locally. Commit only the seven task-owned web/tooling/documentation files, push the existing feature branch and update the open PR; leave it unmerged. Original binaries and pseudocode remain private.

Remaining: identify native service handlers and transaction/training rules, resolve the generic entrance destinations, implement interior/map transitions where supported, and finish native raw-to-browser exit-coordinate recovery. Rust/WASM remains paused.
