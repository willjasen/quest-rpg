# F01 native movement decompilation

## Objective and initial state

Decompile the Quest 4.4.1 world movement routines to improve F01 fidelity, following the user's request. The browser has tile-based movement and provisional encounter cadence; the earlier [F01 boundary](2026-12-19-f01-world-movement-recovery.md) records the gaps. Read the [decompilation](2026-12-19-quest-decompilation.md), [world collision](2026-12-19-world-collision-recovery.md) and [building services](2026-12-19-building-services-recovery.md) runbooks. The prior PR is merged; F01 remains open.

## Method

Imported the installed exact-SHA Beta 4.4.1 executable into a new private Ghidra project and ran the existing exporter. The installed client was not executed or modified. Outputs, project and bounded disassembly stay local and outside Git. All 69 exporter candidates completed; the four movement/map exports matched the previous private export. Cross-checked the movement loop, probe, initialization and literal values against native instructions.

## Findings

- Location-exit initialization `0x4B33B5` and `0x4B3447` sets both tile-dimension fields to 32 and movement-count word `0x4EF6FE` to 4. The only direct code references to that word found in the native code range were that initialization and the read in `0x4B6DC0`; indirect writes are not excluded.
- When enabled, `0x4B6DC0` copies that count and calls probe slot `0x934` once per iteration, stopping on blocking. Each unblocked iteration adds the selected signed direction to the two single-precision raw coordinates. The method itself enters the loop with zero deltas if none of its four key checks succeeds. Its caller `0x4C1740` checks for at least one movement key and additional state conditions before invoking it at `0x4C2524`; scheduling and the complete meaning of those conditions remain unresolved. Four iterations are **not** evidence of four browser tiles or of a wall-clock interval.
- Probe `0x4B6FB0` computes a row-major record index as the converted X component plus map width times the converted Y component. It converts the control's `0x80` value divided by 2 and its `0x88` value divided by 4, then converts `(-rawX + convertedFirst - deltaX + 16) / tileWidth` and `(-rawY + convertedSecond - deltaY + 16) / tileHeight` through `__vbaFpI2`. The initialized dimensions are 32; the runtime control values, conversion/error edge cases and exact browser mapping remain unresolved. Map loading reads width and height and fills its VB array in row-major order starting at index 1, decoding each tile as `firstByte * 255 + secondByte`; the third byte is also read.
- After checking blocking, the probe calls VB `Rnd` **before** its encounter-tile predicate on every unblocked probe, including non-encounter tiles (`0x4B732F`–`0x4B737A`). A blocked probe skips the draw. Only a successful roll **and** encounter-tile membership call the encounter routine. This conflicts with issue #21's acceptance wording that encounter draws occur only at eligible boundaries; the browser currently follows that wording and does not consume randomness on safe tiles. The user chose native unblocked-probe ordering as the target once cadence is recovered. Do not silently call the current browser random-state behavior native parity.
- The probe sets its divisor to 90 and changes it to 45 if its scanned entries match `bolas`; the roll uses `Int(divisor * Rnd + 1) == 1`. Entry ownership/activation semantics and VB random-state equivalence remain unresolved.
- Llirrem's distance display uses offsets 2890 and 3036; the known restart raw coordinates are their negatives. This establishes a displayed distance origin, not a town-safety region or a confirmed browser spawn tile.

## Verification and remaining work

The fresh export reported all candidates complete, and the client SHA-256 was unchanged after analysis. No native client execution, gameplay, network probe, browser-code change or tests occurred. A successful export is not proof of correct decompiler control flow; the key findings above were cross-checked against bounded assembly.

Recover control-property values, actual movement-callback cadence, map boundaries, bolas state and numeric behavior before replacing the browser's provisional tile cadence or spawn and implementing the chosen native probe order. Native distance display is not evidence of geographic encounter suppression.
