# F01 world movement and town-safety recovery

## Objective and initial state

Continue the F01 recovery for native world movement and town safety. Preserve the existing Standard2 collision, encounter guards and paused migration work. The issue authorizes static recovery and implementation but not native execution or tests.

## Evidence and implementation boundary

The browser now has the verified Standard2 map behavior from the world-collision runbook:

- Movement and both input surfaces reject blocked destination tiles before position mutation or animation.
- Completed steps share the recovered solo encounter eligibility and 1-in-90 branch.
- Manual encounters use the same tile and blocking guard in solo play.
- Town grass tile 146 and paving tile 4 are not encounter terrain; they are not used to infer a geographic town rectangle.
- Map-record decoding uses the observed `byte0 * 255 + byte1` tile-index extension.

Native evidence also recovers raw restart coordinates `-2890, -3036`, but it does not establish a verified conversion to browser tile coordinates or a native spawn contract. The browser therefore retains its visually aligned provisional `(98, 101)` view and labels defeated-exit recovery explicitly provisional.

The 180 ms browser step, alternating 550 ms combat pacing and JavaScript random branch remain browser adaptations. Native packet cadence measures network updates, not movement distance or frame cadence. It does not prove native movement-count or probe-frequency semantics.

No bolas item state or normal/bolas encounter divisor has been implemented in the browser. Static evidence supports native divisors of 90 and 45, but the browser has no recovered bolas inventory or activation contract.

## Verification

Static source review confirms that blocked input returns before `walking` mutation and that automatic and manual solo encounters call the same `soloEncounterTerrainReady()` membership guard. The code status is unverified by native gameplay or automated tests because those actions are excluded by the issue.

No native client was executed, no packet probe or gameplay test was run, and no paused Rust/WASM or service work was changed.

## Final state

F01 remains partially complete. Verified Standard2 blocking and encounter membership are implemented; raw-to-tile conversion, native movement/probe cadence, bolas state, non-Standard2 maps and geographic location semantics remain unresolved. Documentation must describe these items separately rather than presenting the browser adapter as native parity.
