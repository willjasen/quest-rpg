# F01 buffer properties and bounds

## Objective and initial state

Continue the [native movement](2026-12-19-f01-native-movement-decompilation.md) and [timer runtime](2026-12-19-f01-timer-runtime.md) investigations without running Quest. The probe reads two unidentified PictureBox properties; the form-slot mapping associates the control with `pbDoubleBuffer`, but its runtime dimensions and coordinate units remain unknown.

## Actions and findings

- Read the public [VB6 object library](https://github.com/pmachapman/semi-vb-decompiler/blob/92d8b4f35dea9f390861aff4d15f812ea6f7f63c/VB6.OLB) statically with `pycomtypelib` 0.1.0. The private download's SHA-256 is `4109ee488c9e930f8884280526b4c36ffc7cee03329cac6a9b8f5864b15c8453`.
- Its `_PictureBox` interface has the same IID as the probe's error-check metadata, `33ad4ed1-6699-11cf-b70c-00aa0060d393`. The typelib records identify `0x80` as the **Width getter** and `0x88` as the **Height getter**, each returning a Single by reference. `ScaleWidth` and `ScaleHeight` getters are instead `0x108` and `0x110`. The rendering export reads those latter slots; they must not be substituted into the movement formula.
- As a cross-check on the decoder, the same library's `_Timer` interface matches the previously source-correlated Enabled and Interval setters at `0x5C` and `0x64`.
- In the exact-SHA Quest client, the `pbDoubleBuffer` PictureBox record at file offset `0x3845C` has ID `0x81` and serialized Bounds bytes `05 6d 0b 87 00 60 18 07 17`. The [VB6 property table](https://github.com/ATRAPSLLC/visualbasic-rs/blob/8e93622c42f5550309523024a30821b016c6f9d2/data/vb6_control_properties.csv) and [bounds decoder](https://github.com/ATRAPSLLC/visualbasic-rs/blob/8e93622c42f5550309523024a30821b016c6f9d2/src/vb/property.rs) interpret these as design-time Left 2925, Top 135, Width 6240 and Height 5895 twips.
- Independently compared the same encoding in the public compiled [geometry fixture](https://github.com/ATRAPSLLC/visualbasic-rs/tree/8e93622c42f5550309523024a30821b016c6f9d2/tests/fixtures/geometry): its `Holder` record decodes to 120, 2400, 2175, 1215, matching its source. Neither fixture was executed.
- The `0x4FC` accessor-to-`pbDoubleBuffer` identification remains inferred from the corroborated control-ID mapping. The serialized bounds are not proof of the getter values during play: parent scale, display environment and possible runtime property changes need tracing. Do not equate the twips values with pixels or browser tiles.

For reproducibility, load the pinned OLB with `pycomtypelib.load_typelib_file`, find `_PictureBox` by name and IID, and inspect each function's `name`, `invkind` and `vtable_offset`. For bounds, locate the named control's size-prefixed record and decode opcode 5's four little-endian signed 16-bit values; use the documented extended form when its first word is `0x8000`.

## Verification and remaining work

The public library and source-matched fixture were inspected without execution; the installed Quest client was not run or modified. No browser behavior was changed. Trace the parent scale and runtime writes, numeric rounding and raw-to-browser mapping before replacing provisional movement or changing the probe's random-draw cadence.
