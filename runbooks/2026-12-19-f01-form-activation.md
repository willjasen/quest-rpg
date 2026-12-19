# F01 form activation and buffer sizing

## Objective and initial state

Sync the F01 branch with `main` and continue the [buffer property investigation](2026-12-19-f01-buffer-properties.md). The probe reads PictureBox Width and Height, but serialized design-time bounds cannot establish values during play.

## Actions and findings

- Merged `origin/main`, retaining both sides of the runbook-index conflict and the incoming solo-only and forum changes.
- Statically decompiled native routine `0x4B1F00` and cross-checked its initial instructions. The main-form descriptor names `Form` and references the public `FormEvents` IID. Its event vtable at `0x411464` contains thunk `0x413614` in slot `0x34`, which the [VB6 object library](2026-12-19-f01-buffer-properties.md) identifies as `Activate`; the thunk targets `0x4B1F00`.
- The handler calls form slot `0x4FC`, previously inferred to be `pbDoubleBuffer`, and invokes the PictureBox Width and Height setters at `0x4B1F84` and `0x4B1FC9`. Their Single arguments are **539** and **854**, respectively. It immediately reads the Width getter and later reads ScaleHeight for layout calculations. Those assignments are not the serialized bounds and do not by themselves prove the values subsequently observed by a movement probe.
- Traversed the serialized main-form hierarchy: the `pbDoubleBuffer` record is a direct child of `frmMain`. The form's ScaleMode record at file offset `0x34F38` encodes user scale mode 0, origin `(0, 0)`, and approximately 15 and 8.481818 twips per horizontal and vertical unit. The public [scale decoder](https://github.com/ATRAPSLLC/visualbasic-rs/blob/8e93622c42f5550309523024a30821b016c6f9d2/src/vb/property.rs) describes this layout. A source-matched [compiled fixture](https://github.com/ATRAPSLLC/visualbasic-rs/tree/8e93622c42f5550309523024a30821b016c6f9d2/tests/fixtures/props) independently encodes `PUser`'s source origin `(-10, 20)` and scale factors 18 and 13.5, consistent with a 540-twip client area and its source's 30-by-40 user scale.
- Added `world_form_activate` to the local Ghidra export list. The inferred control-accessor mapping, display and runtime scaling, possible indirect setters and conversion edges still require care; do not treat assigned values or design-time scaling as observed probe values.

## Verification and remaining work

The updated exporter completed all 70 candidates in a read-only Ghidra session; its activation output matched the independently targeted export. The installed client SHA-256 remained unchanged. After the merge, the requested browser suite initially failed because the local environment lacked `aiohttp`. Installed the existing `requirements-web.txt` dependencies and reran it: all 12 checks passed. These checks cover browser behavior, not native fidelity. No Quest client execution, gameplay or network probe occurred.

Trace changes after activation, actual timing, VB conversion and map boundaries before changing provisional browser movement or random-draw cadence.
