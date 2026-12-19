# World collision and encounter terrain recovery

## Objective and initial state

Continue decompilation and address walking over buildings and monsters appearing in town. Read the [world-entry](2026-11-13-web-world-entry.md) and [town-reference](2026-11-13-web-town-reference.md) runbooks. Initially the browser bounded movement but had no terrain collision, treated grass tile 146 as encounter terrain, and allowed manual encounters anywhere. Preserve paused Rust/package/gateway edits and the existing solo site.

## Investigation

The installed Llirrem map contains 180 by 180 three-byte tile records and an eight-byte trailer. The third byte is zero throughout the observed records; it is not evidence of a per-cell collision flag.

Native position update `0x4B6DC0` calls object slot `0x934` before changing raw X/Y, stopping on VB True. The adjacent movement probe `0x4B6FB0` computes the destination record, calls separate slots `0xA60` and `0xA64`, and suppresses encounters when movement is blocked. Its normal random branch selects one result in 90; a bolas check changes the divisor to 45. Tile triggers at `0x4B7480` handle doors and map transitions, not a generic collision flag.

Two compact membership routines, `0x4CBEC0` and `0x4CBF40`, scan the short arrays at `0x4EF264` and `0x4EF268`. Map setup `0x4B4270` initializes them for `standard2.bmp`: 243 blocked slots, parsed from the numeric literal at `0x42C4A8`, and 27 encounter entries. The literal contains 240 values (239 distinct); the remaining empty numeric tokens yield zero, so the browser also blocks blank tile 0. The latter includes exterior grass 5/6 but excludes town grass 146 and paving 4. Some eligible IDs also occur in the blocked list; blocking takes precedence. Dungeon rules differ and are not implemented.

Pointer searches did not resolve dynamically built VB method tables. Arithmetic assuming every thunk maps to a consecutive public slot produced unrelated routines and was rejected. Predicate semantics are supported by array initialization, compact membership assembly and the movement-probe call shape; exact slot-to-entry metadata remains unresolved. No geographic town boundary has been recovered. Nearby town-edge cells include tile 5, so the native tile rules do not establish a blanket no-encounter rectangle.

## Actions and useful commands

Expanded the exact-SHA exporter from 50 to 56 candidates and added map/tile-array direct-reference reporting. Kept pseudocode and bounded assembly private. Repeated exports used new output directories:

```sh
JAVA_HOME=/path/to/jdk "$GHIDRA_HOME/support/analyzeHeadless" \
  "$PWD/dist/quest-decompilation/projects" QuestClient \
  -process client.exe -noanalysis -readOnly -scriptPath "$PWD/scripts/ghidra" \
  -postScript QuestDecompile.java /new/private/output
```

Added Standard2 blocking to shared keyboard/button movement before animation. Blocked steps clear a queued direction and cannot trigger a completed-step encounter. Solo automatic/manual encounters now share the native tile-eligibility guard and the normal 1-in-90 chance per completed browser tile; the map reports safe/encounter terrain. Native movement cadence and exact RNG equivalence remain unresolved. Connected encounter behavior and solo combat/progression remain unchanged. No arbitrary building-artwork or town-coordinate allowlist was introduced.

## Verification and remaining work

The initial final export could not identify the two leaf membership routines. Added analysis-only function boundaries at their assembly-confirmed entries; the next read-only export compiled and completed all 56 candidates. JavaScriptCore accepted the final JavaScript without execution. Static data cross-checks matched the blocked literal and all 27 encounter entries; blank tile 0 is included for the native empty-token padding. Git whitespace checks passed. The original client SHA-256 remained unchanged.

Copied only `web/app.js` and `web/index.html` into the existing ignored `dist/quest-web/`. `curl --fail --silent http://127.0.0.1:8083/app.js | cmp web/app.js -` and equivalent HTML/CSS comparisons confirmed the running site serves the source files. No original client execution, tests or gameplay were performed. No assets, character data or credentials were uploaded or changed. Paused edits and unrelated port 8080 were untouched.

Final state: recovered tile rules are implemented and served locally. Stage only the seven task-owned web/tooling/documentation paths, commit with the Copilot trailer, push the existing feature branch and update the open PR; leave it unmerged.

Remaining: recover exact VB slot metadata, geographic location semantics, doors/map transitions and native coordinate conversion. The browser applies recovered tile membership, not every native world behavior. Rust/WASM remains paused.
