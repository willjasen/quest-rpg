# F01 timer runtime references

## Objective and initial state

Continue the [timer interval investigation](2026-12-19-f01-timer-interval.md) and sync the F01 branch with the latest `main`. The serialized `Timer3` interval is 20 ms, but its runtime lifecycle and the control-accessor mapping needed corroboration.

## Actions and findings

- Merged `origin/main`, then synced again after the forum homepage change landed. Resolved runbook-index conflicts by retaining both F01 and incoming entries.
- Statically compared a public native-compiled [VB6 timer example](https://github.com/MorganNotFound/vbtraffic1Timer/tree/f1be62cc9556f45042d3618578a2a1dcc2eb67f8) with its source. Its `Timer1` has control ID 3; form slot `0x304` returns it, consistent with `0x2F8 + 4 * ID`. The source's Enabled assignments use timer-interface slot `0x5C`; its Interval assignments use slot `0x64`.
- In the Quest client, the same candidate mapping gives `Timer3` (control ID `0x31`) form slot `0x3BC`. The control descriptor and callback event identify it as a timer. The two direct calls to this slot found in the native code range set timer-interface slot `0x5C` to false at `0x4B41BB` and true at `0x4B63F5`, respectively. The second occurs in the routine exported as `world_render`.
- Neither of those two direct references writes the timer Interval. This is not proof that the interval can never be changed through an alias, indirect access, or unexamined runtime behavior; actual callback delivery remains unmeasured.
- The same candidate form-slot mapping associates the probe's control at `0x4FC` with `pbDoubleBuffer` (ID `0x81`). Its exact runtime dimensions, the properties used by the probe, numeric conversion, and browser coordinate correspondence remain unresolved.

## Verification and remaining work

Compared the public example's source and bounded native disassembly without executing it or Quest. After the final sync, the existing local Playwright suite passed all 10 checks; these verify browser behavior, not native fidelity. No Quest gameplay, network probe, or browser behavior change was performed during this investigation. Trace the buffer properties and mapping, then implement the selected unblocked-probe RNG ordering only when the cadence and coordinate contract are sufficiently established.
