# Ranged control identity and miss verification

## Objective

Advance issue #95 by independently cross-checking the `0x4DB100` ranged handler, the control obtained through main-form vtable offset `0x5EC`, and the miss-message/HP-subtraction flow. The target evidence is native instructions plus client metadata; static pseudocode alone is not sufficient.

## Evidence from the parent ranged recovery

The parent PR established a static and bounded-instruction baseline:

- `0x4DB100` is reached from UI paths at `0x4B2C81` and `0x4CD619`.
- It derives ranged damage from STR, weapon value `0x4EF488`, the equipment aggregate and capped current/max HP.
- Throw/Bowshot rolls compare against three times the selected skill after converting `0.75 * level`.
- A control miss writes zero to an intermediate damage local.
- Instructions `0x4DB3C9`-`0x4DB3DF` overwrite that local and force zero to one.
- Instructions `0x4DB3E2`-`0x4DB3F8` subtract the rewritten value from enemy HP at `0x4EF810`.
- The later `"You missed"` branch appears to test the rewritten local, making ordinary reachability questionable.
- The handler writes byte `0x4EF861`; enemy handler `0x4D8A60` uses that flag to choose a smaller 1..6 damage draw.
- The control setter is reached through main-form vtable offset `0x5EC`; its setter method is offset `0x8C` and receives false.
- `0x4D87A0` reaches the same control and a neighboring control at `0x5F0`, then passes true to the same setter for both.

The native ranges and private Ghidra pseudocode agree on the final overwrite and setter call sequence. They do not establish the control's VB6 name or COM property name.

## Independent identity cross-check

The local recovery exporter records public and private main-form procedure slots. Control offset `0x5EC` must be mapped against that exported metadata and the installed executable's object/property registration tables before it can be named safely. The following evidence is still required:

1. The procedure or property name associated with slot `0x5EC`.
2. The names and vtable slots of the neighboring `0x5F0` control.
3. The native implementation or metadata at setter offset `0x8C`.
4. Whether the setter's side effect only disables input or also changes visibility, rendering, timers or battle state.

Until those records exist, the existing "UI action disable/re-enable" interpretation remains provisional.

## Miss and runtime verification

The local static/assembly record supports this result: the intermediate miss zero is overwritten before enemy HP subtraction in the ordinary-looking native path. It does not prove an observable player outcome, because the control setter or VB runtime could alter control flow or message rendering.

Safe runtime verification requires a separate loopback or isolated local setup where a control miss can be forced without changing client/server protocol. Record at minimum:

- technique and current skill values,
- player level and the fixed control-roll result,
- enemy HP before and after,
- visible battle text,
- control state before, during and after the action.

No character database, private capture, credentials or live protocol data should be copied into the repository.

## Verification and blockers

No installed Quest `client.exe`, Ghidra installation or existing analyzed Ghidra project was available in this worktree, so runtime confirmation and metadata-backed control naming could not be completed here. The archived installer also could not yield `client.exe` with the available extractor because of decompression failures.

This is a blocker, not evidence of native runtime success. The issue's conservative result is:

- The miss-zero overwrite is supported by independently compared native instruction ranges.
- The `You missed` branch is not established as reachable on the ordinary ranged path.
- The control identity and property name are unresolved.
- Enemy HP/runtime messages and setter side effects remain unverified.
