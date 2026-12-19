# Quest combat decompilation

## Objective and initial state

Continue the [local decompilation assessment](2026-12-19-quest-decompilation.md) before resuming the Rust/WASM port. The original Beta 4.4.1 executable is already analyzed in an ignored Ghidra project. Preserve the paused Rust scaffold, the JavaScript solo site on port 8083, and all character data. Read the prior assessment and existing [world-entry research](2026-11-13-quest-world-entry.md).

## Actions and reproducible commands

Expanded `scripts/ghidra/QuestDecompile.java` from eight to 24 candidates, following incoming references from escape and action handlers into numeric helpers, gauges, character-record parsing, melee/ranged actions and a skill-multiplier candidate. Added `references.tsv`, assembly-backed numeric calling signatures, an exact executable SHA-256 guard, and warnings about incorrect numeric pseudocode. Candidate labels are research descriptions, not original symbols.

With the existing Ghidra installation and a compatible JDK, export to a new private local directory:

```sh
"$GHIDRA_HOME/support/analyzeHeadless" \
  "$PWD/dist/quest-decompilation/projects" QuestClient \
  -process client.exe -noanalysis -readOnly \
  -scriptPath "$PWD/scripts/ghidra" \
  -postScript QuestDecompile.java "$OUTPUT"
```

`OUTPUT` must not exist. The guard requires SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. Read-only processing discards signature annotations afterward. Keep the executable, project, logs, TSV reports and pseudocode out of Git.

For native cross-checks, set `CLIENT` to the installed executable, not a running process:

```sh
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4805d0 --stop-address=0x48077e "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4dc15c --stop-address=0x4dc212 "$CLIENT"
```

Start at known instruction boundaries; a range beginning inside an instruction produces misleading initial disassembly.

## Recovered evidence and limits

| Area | Evidence | Interpretation and remaining uncertainty |
| --- | --- | --- |
| Integer random helper | `0x461331`-`0x46134F`; final EAX load at `0x461377` | Computes `Int((maximum - minimum + 1) * Rnd()) + minimum`. RNG seeding/state is not recovered. |
| Ratio helper | `0x4805D0`; default arithmetic at `0x480618`-`0x480683`, clamps at `0x480696`-`0x4806C4` | For a negative first override, uses word `0x4EF326` and player-level word `0x4EF0B0`: `((value + 1) / (player_level * 0.85)) ** 0.6`, VB-rounded to three decimals, stored as single precision and clamped to 0..2. The explicit nonnegative-override branch has no equivalent visible clamp. |
| Character attribute mapping | Record parser stores the second consecutive base attribute at `0x484EA7` into `0x4EF326` | This is a player attribute, not an encounter level. Existing travelbag construction identifies that slot as dexterity; independent original-UI confirmation remains outstanding. Do not interpret the ratio as monster-level scaling. |
| Escape counter | Encounter request resets byte `0x4EF860` at `0x4D59EB`; escape increments and wraps at `0x4DC15C`-`0x4DC16C` | The counter cycles 1, 2, 0 from the encounter reset; zero is a success condition. This supplies a third-attempt escape path, not unconditional escape. |
| Escape decision | `0x4DC18F` calls the ratio; `0x4DC1A1` rolls 1..200; OR conditions at `0x4DC1D0`-`0x4DC20C` | Success if the player-attribute word exceeds player level, status word `0x4EF836` is positive, the counter is zero, or the roll is at most ratio times 100. Otherwise branches to failed escape at `0x4DC3A6`. Preserve VB rounding, single-precision storage and comparison semantics in a port; the status meaning is unresolved. |
| Player gauge update | `0x4D8990` writes sign-extended input to `0x4EF418` and updates a control | This is not a damage-dispatch helper, correcting an intermediate candidate label. |
| Turn scheduling | `0x4DD420` increments player gauge `0x4EF418` and conditionally enemy gauge `0x4EF83C`, compares control thresholds, and calls `0x4D8570` | Separate gauges drive action eligibility. Status counters delay enemy increments. Full timing, threshold origins and simultaneous-ready ordering still need assembly checks; do not replace this with claimed faithful fixed alternation. |
| Enemy action dispatch | `0x4D8570` selects `0x4D8A60` for flag -1 and `0x4D87A0` for the player-action path | The previously labeled enemy-turn helper is a scheduler, not the damage calculation itself. |
| Attack/action candidates | `0x4D9E20`, `0x4DAA40`, `0x4DB100`, `0x4DD8D0` | Spell/action requirements, melee/ranged damage paths and skill-dependent multipliers are identified. Arithmetic remains incomplete in pseudocode; no attack formula is ready to port. |
| Consumable candidates | `0x4DB9C0` and `0x4DBDA0` compare current/max HP and MP respectively | Consistent with flask actions; quantities and complete arithmetic remain unresolved. |

The ratio description above is for normal positive player levels and representable attribute values. Invalid inputs, signed-word overflow and VB runtime error behavior are not characterized.

## Problems and resolutions

Successful Ghidra export does not establish correct behavior. Numeric pseudocode omits calculations and clamps even after signature annotations. Native VB6 uses pushed continuation addresses and shared `ret` sequences: random returns through `0x461373` to `0x461374`, while the ratio returns through `0x480767` to `0x480768`. Ghidra's inferred returns miss the actual EAX/x87 epilogues. Use assembly as evidence rather than implementing the misleading C output; no executable bytes were patched.

Intermediate helper labels confused gauge updates with damage and treated an attribute-to-level ratio too generically. Character-record assignments and native reads corrected that interpretation. Unknown globals and exact damage formulas remain explicitly unresolved.

## Verification, final state and remaining work

The saved exporter compiled and ran through Ghidra on the existing project. All 24 candidates emitted pseudocode; `summary.tsv` and `references.tsv` were produced. Native disassembly cross-checked the random arithmetic, ratio/default clamp, escape branches, encounter counter reset and character-attribute assignment. Git whitespace checks passed. No tests or game playthrough were run; wrong-binary and existing-output rejection paths were not exercised.

Only summarized evidence and reusable tooling are committed. Private analysis output is retained locally. The client was not executed, the solo site was not restarted or replaced, and no character database, credentials, live protocol or paused Rust files were changed by this research.

Next, independently confirm the attribute labels and status counters, verify melee/ranged damage and skill multipliers against assembly, and recover gauge timing/thresholds. Then translate verified rules into Rust/WASM with unresolved server behavior kept separate. The current browser still runs provisional JavaScript combat, not recovered original mechanics.
