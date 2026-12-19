# F03 character and enemy decompilation evidence

## Objective and initial state

Determine what the Quest Beta 4.4.1 client decompilation establishes about character records and encounter data before claiming native fidelity. Browser starter and Slime records were already explicit provisional fixtures; the earlier F03 notes identified `0x483BB0` as a parser, not a starter-data source.

## Export method

A fresh local Ghidra 12.2 import/decompile used the reusable `scripts/ghidra/QuestDecompile.java` exporter on the hash-verified client, SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. The export summary contains 69 candidates and zero failures. The project and pseudocode remain private and outside this worktree/Git. Disassembly of the original binary was used to cross-check the key addresses below; no client was executed and no protocol behavior was changed.

## Verified behavior

- Character record handler `0x483BB0` parses delimited fields into client state. Stores include `0x484AB7 -> 0x4EF0B0`, `0x484AF8 -> 0x4EF124`, `0x484B38 -> 0x4EF128`, `0x484B78 -> 0x4EF130`, and `0x484EA7 -> 0x4EF326`. These establish parsing and destinations, not field names, initial values, or authoritative starter defaults.
- Encounter request handler `0x4D58D0` sends `95:<level>:<distance>`. The server chooses/returns encounter data; client code does not establish a server-side enemy catalog or selection policy.
- Encounter reply handler `0x4D6A10` (command 23) reads current HP into `0x4EF814` at `0x4D7358` and clamps it to at least 1 at `0x4D7375–0x4D737F`, then copies it to `0x4EF810`. It reads maximum HP into `0x4EF818` at `0x4D73AE` and clamps it to at least 1 at `0x4D73C3–0x4D73D5`.
- Later code derives a value from those HP values and constants, stores it at `0x4EF830` at `0x4D7C98`, and clamps it to at least 2 at `0x4D7C9F`. Its semantic name is unresolved; it is not evidence that the fixture's `power=1` is native.

## Limitations and remaining work

This is static client evidence, not server source or runtime proof. Decompiled pseudocode and global destinations do not by themselves identify all record fields or reveal locally initialized starter defaults. Existing fixture values remain provisional: starter 23 HP, 0 current MP / 23 max MP, attributes 1, Unarmed 1, Dodge/Parry 0; Slime 5 HP / power 1. These values remain explicit fixtures, not claims of recovered native defaults.

To establish server-selected encounter contents, selection defaults, and any missing initialization values, obtain independently supported server-side or authorized runtime evidence and document its provenance. Retain explicit unknowns until then.

## Verification and final state

The exported summary reported 69 rows and zero failures; the selected address interpretations were cross-checked against the original binary's x86 disassembly. The browser and loopback starter records now explicitly use 23 HP, 0 current MP / 23 maximum MP, attributes 1 and the Slime fixture 5 HP / power 1. The loopback character creation path consumes the shared starter record rather than duplicate literals.

`git diff --check` passed. The 12 registration-server unit tests and 3 targeted F03 Playwright cases passed. Decompilation evidence does not add native starter-default or enemy-catalog claims.
