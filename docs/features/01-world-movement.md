# F01: World movement and town safety

**Status:** Partial implementation; native coordinate/cadence recovery needed. [Roadmap](../README.md).

The implementation boundary is recorded in [F01 world movement and town-safety recovery](../../runbooks/2026-12-19-f01-world-movement-recovery.md).

Fresh [native movement decompilation](../../runbooks/2026-12-19-f01-native-movement-decompilation.md) identifies 32-unit tile dimensions, a four-iteration movement count at location-exit initialization, and the probe's row-major index calculation. Native code draws on every unblocked probe before checking encounter eligibility, while the browser draws only on eligible tiles. The user chose native ordering as the target once probe cadence is recovered. The movement caller is a `Timer3` event with a [20 ms design-time interval](../../runbooks/2026-12-19-f01-timer-interval.md); its [direct references](../../runbooks/2026-12-19-f01-timer-runtime.md) enable and disable it. [Input tracing](../../runbooks/2026-12-19-f01-movement-input-gates.md) identifies separate key polls and a trade-control visibility gate. The probe reads PictureBox [Width and Height](../../runbooks/2026-12-19-f01-buffer-properties.md), not ScaleWidth and ScaleHeight; [form activation](../../runbooks/2026-12-19-f01-form-activation.md) sets both. Actual getter values, indirect overrides, callback timing and browser coordinate conversion remain unresolved.

## Existing behavior and evidence

[World collision recovery](../../runbooks/2026-12-19-world-collision-recovery.md) establishes Standard2 blocking and encounter membership. Both movement inputs reject blocked destinations. Town grass 146 is safe. Native movement/probe entries are `0x4B6DC0` and `0x4B6FB0`; their slots were subsequently resolved in [service recovery](../../runbooks/2026-12-19-building-services-recovery.md).

## Coordinate and numeric contract

[Issue 80 coordinate contract](../../runbooks/2026-12-19-issue-80-coordinate-contract.md) records the native symbolic probe formula, 32-unit initialized dimensions, signed 16-bit `__vbaFpI2` conversion and per-map row-major indexing. Width and Height are PictureBox getters, but their runtime values and unit scaling are unverified. The browser currently uses zero-based integer tile indices and rejects out-of-range and blocked steps before animation. No verified conversion maps native raw X/Y to browser tiles, so the `(98,101)` browser start remains provisional.

The [RetDec coordinate follow-up](../../runbooks/2026-12-19-issue-80-retdec-coordinate-recovery.md) independently cross-checks the probe and activation instructions against the exact client extracted from the archived installer. The index has a signed-word multiply/sign-extension boundary, and activation assigns Width/Height values 539/854. Runtime getter values, array-edge behavior and raw-to-browser origin remain unverified; no native coordinate mapping is implemented.

## Objective and scope

Replace provisional raw-to-tile conversion and movement/encounter cadence with documented native behavior. Recover other map rules and geographic location semantics without imposing a guessed safe-town rectangle.

## Dependencies and unresolved decisions

- No prior feature is needed to research this. Share coordinate and numeric-width contracts with F04 and F02.
- Raw-to-browser conversion, callback timing, full movement-count lifecycle, bolas activation and non-Standard2 tables still need recovery. Town-distance display does not by itself prove encounter suppression. Implement native unblocked-probe RNG ordering only with a recovered probe cadence.

## Implementation plan

1. Trace prospective positions through map-record indexing and raw coordinate setters; document units, origins, rounding, bounds and map-specific dimensions.
2. Recover probe frequency, movement count and normal/bolas encounter conditions. Keep probability per native probe distinct from probability per browser animation.
3. Represent verified map-specific rules in `web/app.js` or a small shared world module only when needed. Keep blocking before mutation and the automatic/manual encounter guard consistent.
4. Replace provisional spawn/cadence only after evidence is sufficient; retain explicit limitations for unsupported maps. Update the UI terrain explanation and runbook.

## Acceptance criteria

- Blocked input never changes position or starts an encounter; keyboard and buttons agree.
- Encounters occur only on eligible, unblocked probes; random draws follow the recovered native order once probe cadence is established.
- Town safety claims match recovered rules, not artwork or an arbitrary coordinate box.
- Map edges, coordinates and movement cadence have an evidence-backed specification usable by F02 and F17.
