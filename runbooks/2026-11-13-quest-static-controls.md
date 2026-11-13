# Trace Quest client controls in the binary

The objective was to extend the outbound command map from the 4.4.1 binary alone. The [world-entry trace](2026-11-13-quest-world-entry.md) located the forest encounter code, and the [playthrough](2026-11-13-quest-protocol-playthrough.md) supplied movement context and previously unmapped tokens.

- Used the recovered PE32 client matching the documented SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. Used pefile and Capstone in x86/32-bit mode to map the PE, annotate VB runtime calls and length-prefixed UTF-16 literals, and follow the control-flow branches and global references.
- Enumerated calls to the common sender at `0x478FA0`, then inspected the branch and string concatenation at each relevant site. The skill update branches converge on a single sender call, so searching only immediately before sender calls initially missed `79` and `56`.
- Cross-referenced the battle configuration loader, key dispatch, action list, and battle result routines. Followed the position builder's trailing fields back to map and activity writes, and followed private chat from its parser branch to its send.
- Recorded addresses and evidence limits in the [static control trace](../protocol/client-controls.md) and updated the command map. No Quest process, network probe, server code, or configuration was touched. No tests ran. Original server replies, full combat report schemas, spell sends, and remaining world controls are open.
