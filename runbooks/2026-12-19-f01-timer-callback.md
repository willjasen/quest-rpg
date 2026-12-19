# F01 movement timer callback

## Objective and initial state

Continue the [native movement decompilation](2026-12-19-f01-native-movement-decompilation.md) to identify the movement callback and its cadence without running the client. The browser's tile timing and encounter random-state behavior remain provisional.

## Static investigation

- The main-form event table at `0x40FD78` points through thunk `0x4139C9` to callback `0x4C1740`. Its control descriptor `0x40C13C` names `Timer3`; its event-interface GUID identifies VB6 `TimerEvents`, whose event is `Timer`. This identifies the callback, not an observed delivery rate.
- The callback tests four movement keys. When at least one is active, it also requires both words at `0x4EF0D2` and `0x4EF0D0` to be zero, a control's `0x98` property to be zero, and a variant comparison involving `Armory` before calling movement slot `0x930`. The roles of these state values and the control property require further confirmation.
- A serialized `Timer3` record contains `03 14 00 00 00`, which could encode a 20 ms interval; a nearby `Timer2` record contains `03 e8 03 00 00`, potentially 1000 ms. The opcode/property mapping, record boundaries, and runtime overrides have not been independently established. These values are hypotheses, not a recovered timer interval.
- [VB6 file-format documentation](https://sandsprite.com/vbdec/VB6_FileFormat_Spec.html) describes type-specific serialized property opcodes. A nominal timer interval would still not prove actual elapsed callback or probe timing.

## Verification and remaining work

Cross-checked the callback thunk, event table and control metadata against the installed exact-SHA client and the callback's decompilation. No native client, gameplay or network probe was run. No browser behavior was changed.

Confirm the timer property encoding and runtime changes; trace the viewport control values, conversion and movement-state gates. Only then implement the selected native unblocked-probe RNG ordering at a supported cadence. The browser's current eligible-tile draw behavior is not native random-state parity.
