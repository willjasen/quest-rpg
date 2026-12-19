# F01 movement input gates

## Objective and initial state

Continue the [Timer3 callback](2026-12-19-f01-timer-callback.md) and [native movement](2026-12-19-f01-native-movement-decompilation.md) traces without executing Quest. The callback's visibility gate, key-state helper and multiple-key handling were unresolved.

## Findings

- The callback calls form slot `0x474` at `0x4C245F`, then reads PictureBox slot `0x98` at `0x4C247C`. The [VB6 object library](2026-12-19-f01-buffer-properties.md) identifies that interface slot as the `Visible` getter. The previously corroborated control-ID mapping associates form slot `0x474` with ID `0x5F`; the serialized PictureBox record at file offset `0x37820` names that control `pbTRADE`. This name-to-slot association remains inferred.
- After detecting a key, the callback calls movement only when the two words at `0x4EF0D2` and `0x4EF0D0` are zero, this visibility getter returns zero, and the Variant comparison with `Armory` is not equal. The words' meanings and the compared Variant's complete lifecycle remain unresolved. The condition concerns the control's `Visible` property, not independently established trade protocol state.
- Both the callback and movement routine call helper `0x467E30`. Its delayed-import metadata names `user32` and `GetKeyState`; the assembly compares the returned signed low word with `-127` and `-128` and returns a true VB Boolean only for those values. Do not substitute a generic key-state predicate without establishing platform and VB declaration behavior.
- Configuration routine `0x455B20` reads `HotKeys` entries `Up`, `Down`, `Left`, and `Right` from `config.ini` via a wrapper around `GetPrivateProfileStringA`, then converts them into the four globals. The source defaults are the corresponding uppercase names; current user settings and conversion behavior are not established.
- The callback polls all four configured key values at `0x4EF1B8`, `0x4EF1B4`, `0x4EF1C0`, and `0x4EF1BC`. If movement is called, the movement routine polls again in the priority order `0x4EF1BC` (Up), `0x4EF1B8` (Right), `0x4EF1C0` (Down), `0x4EF1B4` (Left); the first positive check determines raw deltas `(0, +1)`, `(-1, 0)`, `(0, -1)`, `(+1, 0)` respectively. The names identify configuration entries; these deltas are not verified browser coordinates.
- If all four checks inside the movement routine are false, its initialized deltas remain zero and it can still enter the bounded probe loop. This is a static path, not evidence that a specific key transition or encounter actually occurred. It matters because unblocked probes consume randomness even without a position change.
- Added `movement_key_state` to the Ghidra export list. Continue to treat movement cadence and browser mapping as provisional.

## Verification and remaining work

The updated exporter completed all 71 candidates in a read-only Ghidra session; its key-helper output matched the independently targeted export. A second decompile of the configuration routine initially encountered the project's exclusive lock while the exporter ran; rerunning it after export succeeded. Cross-checked the helper, callback gate and delayed-import names against bounded assembly and the static type library. No native client execution, gameplay, network probe, browser behavior change or browser test occurred. Trace key conversion, scale changes, rounding and elapsed callback timing before implementing native cadence.
