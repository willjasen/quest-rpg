# Issue #108 backpack identity and capacity recovery

## Objective and initial state

Investigate the archived Beta 4.4.1 backpack record contract for [issue #108](https://github.com/willjasen/quest-rpg/issues/108). The existing issue is unassigned and asks for stable item identity, field meanings, quantity/stacking and capacity evidence before issue #109 can implement inventory operations.

Issue #109 already established the five-record loader and renderer boundaries. This pass updates that evidence with a second RetDec decompilation and records what remains unsupported.

## Source and bounded analysis

- Archived installer: `archive/quest/quest-beta-4.4.1-full-installer.exe`
- Installer SHA-256: `423f7e3875b9777244c7c69bce54a82b7b6fe866dc31a4cd059b548c78d92a6c`
- Extracted client SHA-256: `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`
- RetDec: `/usr/local/bin/retdec-decompiler`
- Bounded ranges: `0x485800-0x486500`, `0x4673f0-0x467800`, `0x4e3c20-0x4e4800`
- Private output: session `files/issue-108/retdec-backpack.c`

The client was extracted without executing it. Ghidra was not installed or configured in this session, so Ghidra assembly cross-checking is not claimed here.

## Actions and findings

- `0x485BB0` loads five record indices with a `0x24` (36-byte) stride.
- It converts three string values and eight 16-bit values per record.
- `0x4863E0` is a backpack-picture/slot renderer; it updates UI controls but is not an add/remove or transaction handler.
- The bounded `0x4E3C20` receive path and existing `travelbag` evidence do not establish stable item IDs or a server-owned catalog.
- No empty/full capacity invariant, quantity or stacking rule, stable item identity, or field meaning was recovered in the bounded pass.
- A five-slot snapshot is client-layout evidence, not proof of a universal backpack capacity.

## Evidence limits

RetDec reported no Visual Basic 6 compiler plugins and emitted generic runtime/COM calls. The C output is structural evidence, not a complete semantic mapping or proof of VB6 field meanings. No client was run, no protocol response was sent, and no solo behavior was implemented.

The original server is inactive; server-owned catalog and mutation semantics remain outside an authorized static-client conclusion.

## Verification

- Installer SHA-256 matched the repository's archived source.
- Extracted client SHA-256 matched `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`.
- RetDec completed successfully and emitted the private bounded C output.
- Generated analysis artifacts remain outside Git.

## Final state and remaining work

Issue #108 remains open. Its current blocker is the lack of authoritative field semantics and item identity; issue #109 remains blocked from actionable inventory operations. Continue with #144 for client-side field/formula semantics and #143 for authoritative transaction outcomes when suitable evidence is available. Do not infer quantity semantics or capacity from slot count alone.
