# F01 timer interval and main sync

## Objective and initial state

Sync the F01 branch with `main` and continue the [timer callback investigation](2026-12-19-f01-timer-callback.md) without executing Quest. The earlier investigation identified `Timer3` but treated its serialized interval as a hypothesis.

## Actions and findings

- Fetched and merged `origin/main`, retaining both F01 findings and the incoming F02/F03 roadmap and runbook entries when resolving the two index conflicts.
- Inspected the installed exact-SHA client's serialized `Timer3` control at file offset `0x36E22`: its 33-byte record has control ID `0x31`, name `Timer3`, type `0x0B`, property bytes `02 00` and `03 14 00 00 00`, and a terminating `FF`.
- The public [VB6 control-property table](https://github.com/ATRAPSLLC/visualbasic-rs/blob/8e93622c42f5550309523024a30821b016c6f9d2/data/vb6_control_properties.csv) identifies Timer property 2 as Enabled and property 3 as Interval. Its [form parser](https://github.com/ATRAPSLLC/visualbasic-rs/blob/8e93622c42f5550309523024a30821b016c6f9d2/src/vb/formdata.rs) and [property decoder](https://github.com/ATRAPSLLC/visualbasic-rs/blob/8e93622c42f5550309523024a30821b016c6f9d2/src/vb/property.rs) describe the record layout and value types.
- Independently compared the public compiled [PTimer fixture](https://github.com/ATRAPSLLC/visualbasic-rs/blob/8e93622c42f5550309523024a30821b016c6f9d2/tests/fixtures/props/Props.frm), whose source specifies Enabled 0 and Interval 250, with its compiled `props.exe`: the corresponding bytes are `02 00 03 fa 00 00 00`. A second public [Ticker fixture](https://github.com/ATRAPSLLC/visualbasic-rs/blob/8e93622c42f5550309523024a30821b016c6f9d2/tests/fixtures/geometry/Layout.frm) specifies Interval 1000 and its compiled bytes begin `03 e8 03 00 00`.
- The evidence supports a **20 ms design-time Interval and disabled initial state** for `Timer3`. It does not establish runtime overrides, actual timer delivery, or uninterrupted movement probes. The movement count is initialized to four; each invocation can execute up to that count of one-unit probes, subject to state gates and blocking.
- A candidate accessor mapping, `0x2F8 + 4 * control ID`, associates the probe's form slot `0x4FC` with picture control `pbDoubleBuffer` and slot `0x3BC` with `Timer3`. It also associates `0x3A8` with `tileset`, consistent with rendering use. This pattern needs independent verification before using it as a coordinate contract.

## Verification and remaining work

Compared the fixture source and compiled bytes without running either executable. The eight Playwright browser checks passed after the main sync using the existing local Python environment and Chromium; they verify the browser, not native fidelity. No Quest client, gameplay or network probe was run; browser behavior was not changed. Continue tracing Timer3 runtime properties, the accessor mapping, viewport dimensions and coordinate conversion before implementing native probe-order behavior in the browser.
