# F04: Numeric and RNG compatibility

**Status:** Selected native conversions implemented; full compatibility unresolved. [Roadmap](../README.md).

## Existing behavior and evidence

[Attack](../../runbooks/2026-12-19-quest-attack-recovery.md), [enemy-turn](../../runbooks/2026-12-19-quest-enemy-turn-recovery.md) and [progression](../../runbooks/2026-12-19-quest-progression-recovery.md) distinguish floors, nearest/even conversion, signed words, single/x87 boundaries and fixed-point Currency. Solo still uses `Math.random`, JavaScript doubles and selected conversion helpers.

## Objective and scope

Specify and implement the arithmetic and random behavior actually required by supported rules. Do not equate generic host casts or a seeded modern RNG with VB6 compatibility.

## Dependencies and unresolved decisions

- No prior feature is needed. Other features can use a documented normal-value contract before the full compatibility slice is complete.
- Recover RNG state/seed behavior, draw consumption, overflow/error semantics and alternate compatibility paths. Document any precision behavior a target cannot reproduce.

## Implementation plan

1. Record each operation's input/output width, rounding mode, precision boundary and error behavior against native/runtime instructions.
2. Trace native random generation and call order, including failed control/defense checks. Define a replaceable RNG interface and replay-state contract without asserting parity prematurely.
3. Implement focused numeric helpers and fixed-point money where needed; migrate callers incrementally while preserving established floor/minimum ordering.
4. Supply the same contracts to the future Rust engine and saves. Keep unknown compatibility paths explicitly unsupported.

## Acceptance criteria

- Boundary/tie/negative/overflow cases have documented expected behavior for the supported range.
- Draw order and seed/state semantics are specified; browser RNG is not advertised as native-equivalent without evidence.
- Monetary changes cannot lose precision through unrestricted floating-point storage.
- Any remaining mismatch is recorded rather than hidden behind a generic conversion or fallback.
