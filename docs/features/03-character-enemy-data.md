# F03: Character initialization and enemy data

**Status:** Stable browser/server fixture records are implemented with explicit provenance; native values and a complete enemy catalog remain unclaimed. [Roadmap](../README.md).

## Existing behavior and evidence

The [solo rules](../../runbooks/2026-12-19-solo-recovered-rules.md) explicitly fix HP 23, MP 0, attributes 1, Unarmed 1, Dodge/Parry 0 and Slime HP 5/power 1. These remain provisional fixtures, not recovered native defaults.

A fresh local Ghidra 12.2 pass exported 69 candidate routines from the hash-verified Beta 4.4.1 client (SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`); all 69 exports completed. Character handler `0x483BB0` parses delimited record fields into client state, but does not establish starter defaults or field meanings. Encounter request handler `0x4D58D0` sends `95:<level>:<distance>`; the client asks for an encounter but does not reveal the server's catalog or selection defaults. Encounter reply handler `0x4D6A10` (command 23) reads current and maximum HP and clamps each to at least 1. A later derived value at `0x4EF830` is clamped to at least 2, but its exact meaning is unresolved and it is not established to be the fixture's `power`. The [decompilation follow-up](../../runbooks/2026-12-19-f03-decompilation-evidence.md) records the verified addresses and evidence limits. [Progression recovery](../../runbooks/2026-12-19-quest-progression-recovery.md) documents reward inputs, not a complete encounter catalog.

## Objective and scope

Define a supported solo character schema and replace fixtures with recovered initialization and encounter data, including identity, skills, stats, spawn and enemy selection.

## Dependencies and unresolved decisions

- Research can begin independently; share numeric fields with F04 and spawn with F01.
- Separate locally initialized values from original server-provided data. Missing server data is a recovery gate, not permission to invent a catalog.

## Implementation plan

1. Trace initialization, character-record fields and encounter request/reply handling; record field names, units, defaults and provenance.
2. Identify recoverable authorized data assets or documented sources for races, skills and enemies; retain explicit fixtures where evidence is absent.
3. Add validated character/enemy records and an encounter-selection boundary in the browser. Keep presentation names separate from stable IDs.
4. Feed the same records to combat, equipment, services and later saves; document supported content and any user-approved solo adaptations.

## Acceptance criteria

- Supported characters initialize consistently without account/database access.
- Supported encounters use documented stats and selection conditions, not silent Slime substitution.
- Unknown/missing data produces a visible limitation; rewards use the actual selected enemy's values.
- Schema and provenance are sufficient for F06/F11/F16 without claiming full native data recovery.
