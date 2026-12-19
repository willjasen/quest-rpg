# F17: Rust/WASM engine migration

**Status:** Paused; this plan does not resume or build the existing scaffold. [Roadmap](../README.md).

## Existing behavior and evidence

The browser currently runs JavaScript/Canvas with no WASM. The user requested Rust compiled to WASM, then prioritized decompilation. The paused `engine/`, WASM build script and package/gateway edits must be preserved. The [solo rules](../../runbooks/2026-12-19-solo-recovered-rules.md) provide a bounded implemented baseline, not a complete native specification.

## Objective and scope

Move a specified gameplay core to Rust/WASM while retaining browser-native rendering/input and server-free solo play. Do not execute/emulate the Windows binary or treat WASM as a substitute for recovering game rules.

## Dependencies and unresolved decisions

- Requires explicit resumption and stable F04/F05/F15 contracts for the chosen initial slice.
- Choose a bounded migration surface and JavaScript/Rust ownership boundary before implementation. Full historical-source recovery is not required, but unresolved behavior must not be disguised as parity.

## Implementation plan

1. Inventory the paused scaffold without overwriting it; specify typed engine inputs, state snapshots, actions and emitted events.
2. Port the supported deterministic rules and numeric/RNG behavior first. Keep DOM, Canvas, asset loading and browser scheduling in JavaScript unless a specific need justifies moving them.
3. Add an explicit WASM initialization/error path and package the module for static/subdirectory hosting; do not fall back silently to incompatible rules.
4. Migrate one slice at a time against the documented JavaScript baseline, then extend inventory/services/saves through versioned contracts. Update build dependencies and script documentation only when this work is authorized.

## Acceptance criteria

- Solo runs the chosen Rust core in a browser without a Quest server or Windows runtime.
- JavaScript and Rust do not both mutate the same authoritative game state.
- The supported rule slice has documented equivalence and explicit remaining numeric limits.
- Missing/failed WASM initialization is visible; packaging and later saves identify the engine/schema version.
