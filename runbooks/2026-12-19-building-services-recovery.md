# Building services recovery

## Objective and initial state

Continue [building entry recovery](2026-12-19-building-entry-recovery.md) beyond placeholder panels. Preserve the paused Rust/package/gateway edits and existing solo site. Do not invent prices, training rules or rewards; keep the original executable and pseudocode private.

## Investigation and actions

1. Read the exact-SHA client's VB6 object metadata without running or patching it. The main form has 212 procedures. Public names survive; null name entries identify private procedures, including event handlers.
2. Diagnose the earlier failed thunk enumeration: the first procedure does not fit the remaining 13-byte thunks. Exclude it explicitly from native-target decoding, rather than treating a partial instruction as a function entry. Filtering out event thunks also gives incorrect private-slot ordinals.
3. Resolve public offsets from function prototypes and compact all private procedure indices after the public table. The private base is `0x7E8`. Movement probe `0x934 -> 0x4B6FB0`, tile dispatch `0x938 -> 0x4B7480`, blocking `0xA60 -> 0x4CBEC0` and encounter membership `0xA64 -> 0x4CBF40` independently match the derived ordering.
4. Add `main_method_slots.tsv` to the exact-SHA exporter with those four cross-checks, strict ordinary-thunk validation and an explicit unresolved first stub. An initial export failed because the actual public-prototype pointer is at private-descriptor offset `0x18`, not the previously assumed `0x14`; correct it against bounded binary reads. Keep the first failure and later reports private.
5. Expand from 58 to 69 candidates. Define an analysis-only boundary for the short Mining wrapper after checking its direct call target; otherwise Ghidra has no containing function there. Existing tile-predicate boundaries remain unchanged.
6. Correct the solo location descriptions: Barracks is routed to the clan log, Witch offers appearance changes, and Mining opens The Mines. Do not add fictitious training, free healing, stock, appearance changes or rewards.

## Native service findings

| Entrance | Slot and native entry | Supported interpretation |
| --- | --- | --- |
| Armory | `0x8E8 -> 0x4AC0F0` | Shows the store UI and passes `open_store` to the existing outbound routine. |
| Mining | `0x8EC -> 0x4AC560` | Calls module entry `0x4E5110`, which sets up The Mines and calls further initialization helpers. The wrapper is not a no-op. |
| Witch | `0x8F0 -> 0x4AC570` | Shows appearance-selection UI and invokes public `WitchPopulateAvailableSprites` at `0x4ADAE0`. This is not evidence for a spell shop. |
| Barracks | `0x79C -> 0x4AE2A0` | Public name `MakeClanLogVisible`, supported by the actual `open_clanlog` outbound literal and clan-log panel setup; no recovered training action here. |

The store loader at `0x4AE6E0` consumes a delimited argument and distributes supplied stock into category controls; it is not a recovered fixed-price catalog. The Witch selection event at `0x49B920` sends `witchchange:` plus a one-based appearance ID and disables selection controls. `WitchChangeSpriteSuccess` at `0x4AD890` re-enables them and updates the current-appearance slot. The separate `0x4AD660` routine exits the Witch view; it is not the change request.

Assembly confirms an initial appearance entry of 12 and a level-50 branch before additional race/skill-related choices. Complete eligibility, available artwork, server acceptance and any price remain unresolved; do not turn the client-side gate or success callback into an invented solo purchase rule.

## Useful commands and references

Use the [existing Ghidra invocation](2026-12-19-quest-combat-decompilation.md) with `-process client.exe -noanalysis -readOnly`, this exporter and a **new private output directory**. The final local set is named `services-complete`; no pseudocode or original assets are staged.

Use `objdump -d --start-address=... --stop-address=... client.exe` for bounded instruction cross-checks. Map PE sections to bounded reads for metadata/BSTR literals; do not dump the resource section or read live character data. Generic [VB6 structure documentation](https://sandsprite.com/vbdec/VB6_FileFormat_Spec.html) is a reference, not proof of offsets in this binary.

## Verification and remaining work

All 69 final candidates completed; the 212-row method report accounts for 211 checked ordinary thunks and one explicitly unresolved first stub. Cross-check the three private entrance handlers, the public Barracks method and all four world-method anchors against the report. The original executable's SHA-256 remains `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`.

JavaScriptCore accepted the saved JavaScript without executing gameplay. `node` was unavailable, so use the native framework syntax checker rather than installing a runtime. Git whitespace checks passed. The existing ignored package matched the previous committed JavaScript before copying the changed `web/app.js`; the file served on loopback port 8083 now matches the source. No original-client execution, gameplay or tests were performed.

The browser still has informational entrance panels, not functioning services. Remaining work includes Mines initialization/actions/rewards, inventory and store purchase/sale rules, clan data, complete appearance eligibility/artwork/confirmation, unresolved entrances and native exit-coordinate conversion. Preserve the paused Rust/WASM work and unrelated package/gateway edits.
