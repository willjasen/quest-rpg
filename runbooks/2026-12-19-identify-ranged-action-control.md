# Identify the ranged-action control and property

## Objective

Identify the main-form control at vtable getter offsets `0x5EC` and `0x5F0`, identify the property accessor at setter offset `0x8C`, and trace whether the setter affects input only or also visibility, rendering, timers or battle state.

This continues [issue #95](https://github.com/willjasen/quest-rpg/issues/95) and [issue #103](https://github.com/willjasen/quest-rpg/issues/103). The historical evidence is static; it does not authorize client execution or protocol observation.

## Initial state

The repository branch was clean at the start of the task. The existing [ranged-attack recovery](2026-12-19-quest-ranged-recovery.md) records the relevant routine observations:

- The ranged handler obtains a control through main-form vtable getter `0x5EC` and calls setter `0x8C` with false.
- Routine `0x4D87A0` obtains that control and a neighboring control through `0x5F0`, then calls the same setter with true for both.
- The exact control names and property name remain unresolved.
- A damage-local overwrite makes the ordinary-path reachability of the later missed-message branch uncertain, and this sequence alone does not establish damage effects.

The installed client associated with prior exports is SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. Its equivalence to the archived Beta 4.4.1 installer is unverified by issue #100.

## Actions and reproducible commands

Checked the worktree and linked issue state. Confirmed no existing private Ghidra project or exact-hash client copy was available in the repository or common private locations checked in this session:

```sh
git --no-pager status --short --branch
test -d dist/quest-decompilation/projects
test -f /private/quest-source/client.exe
test -f "$HOME/quest-source/client.exe"
test -f "$HOME/.copilot/session-state/b9e329cc-4399-4d77-a59c-b4a06c448686/files/client.exe"
```

The repository's Ghidra source and guide were reviewed before analysis. The existing exporter has main-form metadata but does not expand control identities or resolve the `0x8C` property by name.

Once an exact-hash client and Ghidra project are available, the bounded follow-up is:

1. Confirm the executable SHA-256 and existing project program name without executing or patching the client.
2. Run `QuestDecompile.java` with a fresh private output directory and `-readOnly`.
3. Inspect `main_method_slots.tsv` for procedure naming only as a vtable cross-check; do not infer control names from public method names.
4. Use the VB6 class metadata, COM dispatch table or native control object layout to resolve getter targets `0x5EC` and `0x5F0`.
5. Resolve setter offset `0x8C` against the recovered control interface and, if available, a native implementation or metadata-dispatch entry.
6. Trace direct writes and call sites from the setter, then cross-check bounded native instructions around `0x4DB100` and `0x4D87A0`.
7. Record separate observations for input, visibility, rendering, timer and battle-state effects; do not claim effects that lack a direct trace or runtime evidence.

Keep the executable, Ghidra project, generated reports and disassembly outside Git.

## Problems and resolution

No private source or project was found in this worktree session, so the control/property mapping could not be completed. The missing evidence is not a reason to infer names from UI screenshots or formula behavior; such evidence could identify plausible controls but would not establish the exact COM property.

No repository files or local Quest app state were changed during this investigation. No client was executed, no binary was copied or analyzed, and no protocol traffic was sent.

## Verification and remaining work

Verified from existing repository evidence:

- Issue #103 is open and names the accepted control/property mapping work.
- Issue #95 connects the same control sequence to the ranged miss path.
- The existing ranged runbook explicitly marks control identity and runtime side effects unresolved.
- The exact installed-client hash and the archive-provenance gap are documented in the decompilation guide.

Remaining work requires a separately supplied exact-hash client and existing Ghidra project, or equivalent VB6/COM metadata. Once available, update this runbook with the verified control names, setter property, side-effect trace and evidence limits, then attach the durable finding to issue #95/#103 without committing private reports or binaries.
