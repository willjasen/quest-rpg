# Quest attack recovery

## Objective and initial state

Continue the [combat recovery](2026-12-19-quest-combat-decompilation.md) by tracing standard attacks and skill effects into native instructions. The Ghidra exporter covered 24 candidates but omitted numeric calculations and return epilogues. Read that runbook and the [initial assessment](2026-12-19-quest-decompilation.md) first. Preserve the paused Rust scaffold, JavaScript solo site on port 8083, and all character data.

## Actions and reproducible commands

Expanded the exporter to 31 candidates, adding equipment attack/defense aggregates, an intelligence-ratio candidate, skill names, progression, threshold and increase helpers. Compared bounded disassembly with private pseudocode, decoded only referenced constants/short labels from the installed PE, and inspected three numeric helpers in the installed VB runtime without executing it.

Use the existing analyzed project, a compatible JDK and a new private `OUTPUT` directory:

```sh
"$GHIDRA_HOME/support/analyzeHeadless" \
  "$PWD/dist/quest-decompilation/projects" QuestClient \
  -process client.exe -noanalysis -readOnly \
  -scriptPath "$PWD/scripts/ghidra" \
  -postScript QuestDecompile.java "$OUTPUT"
```

With `CLIENT` set to the installed Beta 4.4.1 executable:

```sh
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4daa40 --stop-address=0x4daed6 "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4dd8d0 --stop-address=0x4ddd33 "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x487050 --stop-address=0x487080 "$CLIENT"
```

The exporter still requires the documented exact SHA-256 and refuses existing output. Keep binaries, projects, pseudocode, disassembly and logs out of Git.

## Numeric decompilation improvement

The random and dexterity helpers use pushed continuation addresses followed by shared `ret` instructions. Added analysis-only branch references and function-body epilogues for `0x461373` to `0x461374`, and `0x480767` to `0x480768`. The script verifies the expected `ret` and pushed continuation before annotation.

Added custom x87 input signatures for `__vbaFPInt`, `__vbaFpI4` and `__vbaR8IntI2`, with returns in ST0, EAX and AX respectively. The installed runtime confirms these are register-based conversions, not ordinary stack-argument calls. The exported random helper now retains `Int((maximum - minimum + 1) * Rnd()) + minimum` and returns the saved integer; the dexterity export retains its default clamps.

A broader private flow-annotation experiment still produced a spurious indirect jump in the critical-hit handler. Only the two successfully cross-checked numeric return flows were promoted. Other pseudocode is not automatically trustworthy; no executable bytes were patched, and read-only processing discarded analysis changes.

## Standard attack findings

The following applies to handler `0x4DAA40`, normal valid character values and the observed non-compatibility x87 arithmetic path. It is not a complete combat specification.

| Evidence | Recovered behavior |
| --- | --- |
| Original display at `0x452F82`, `0x452FC6`, `0x45300C`; labels `0x419DEC`, `0x419DFC`, `0x419E0C` | Independently confirms `0x4EF326` is DEX, `0x4EF328` is INT, and `0x4EF32A` is STR. This resolves the prior attribute-label uncertainty. |
| Skill initialization `0x486EC0` | Names are Slash, Unarmed, Stab, Crush, Bowshot and Throw. Unarmed is the special technique at `0x4EF638`; weapon-class literal `bow` uses the Bowshot value at `0x4EF630`. |
| `0x4DAB10`-`0x4DAB25`, `0x4DAB70`-`0x4DAC05` | Current HP is capped to maximum HP, then `current_hp / maximum_hp` scales attack power. Injured characters deal less damage. |
| Unarmed branch `0x4DAB45`-`0x4DABAD` | Attack power is `equipment_attack + 2.25 * DEX + 1.75 * STR`; coefficients are doubles at `0x404748` and `0x404740`. |
| Other-technique branch `0x4DABAF`-`0x4DABFA` | Attack power uses the signed-word sum of `equipment_attack + weapon_value + STR`, with weapon value at `0x4EF488`. |
| Aggregate helper `0x480380` | Adds equipment contributions at `0x4EF47C`, `0x4EF458`, and `0x4EF4A0`; callers use signed AX. Preserve the native widths rather than treating its full EAX as an unrestricted integer. Individual equipment-field meanings still need confirmation. |
| `0x4DABFD`-`0x4DAC16` | Floors HP-scaled power, multiplies by the skill-hit multiplier, floors again into a signed word, then changes zero damage to one. This is not round-to-nearest damage. |
| `0x4DAC1D`-`0x4DAED3` | If level exceeds `3 * technique_skill`, performs a weapon-control roll from 1 through the VB integer conversion of `0.75 * level`; damage becomes zero when the roll exceeds the final skill threshold. The control check happens after the minimum-damage adjustment. |
| Throw branch `0x4DADF7`-`0x4DAE52` | Gates on Throw skill but its final roll comparison loads Slash skill. Preserve this observed discrepancy in any faithful port; do not silently normalize it. |
| `0x4DAED6`-`0x4DAEE9` | Subtracts the final signed-word damage from enemy HP at `0x4EF810`, including zero on a miss. Victory/report handling is separate. |

The two floors are independently confirmed in the installed runtime: `__vbaR8IntI2` calls `__vbaFPInt` before converting to a word. `__vbaFPInt` temporarily loads rounding-control mode 1 (toward negative infinity) and restores mode 0. `__vbaFpI4` instead uses `frndint` under the current control word; the recorded runtime default is nearest/even. Do not substitute a generic rounding function for all three helpers.

## Skill-hit multipliers and progression

Handler `0x4DD8D0` starts at multiplier 1.0. Recognized weapon techniques perform two sequential, independent random draws:

| Technique / skill | First roll, for 1.5x | Second roll, for 2x |
| --- | --- | --- |
| Slash, Stab, Crush, bow/Bowshot | 2..225 | 30..1000 |
| Throw | 2..150 | 30..650 |

Each succeeds when its integer roll is at most the corresponding skill value. First success sets 1.5 and calls the skill-progress helper with 10 points. Second success sets 2.0 and calls it with 15 points, overriding 1.5 rather than stacking to 3.0. Both calls can occur; the second comparison sees any skill change caused by the first. Unarmed does not match these critical branches and retains 1.0.

The progression helper `0x487080` updates the selected skill's counter and compares it with `0x487050`, which computes `(skill + 3) ** 2 * (skill + 2)`. An eligible increase at `0x487BB0` adds approximately 0.2 and VB-rounds to one decimal; Slash's native update is at `0x487C62`-`0x487C9D`. This confirms the critical callbacks have real state effects, not just cosmetic feedback. Complete counter/reset, notification and persistence semantics remain to be recovered.

## Verification and final state

Ghidra compiled and executed the saved exporter read-only. All 31 candidate exports completed and both TSV reports were emitted. Cross-checked the restored random arithmetic and dexterity clamps, standard attack arithmetic/control checks, technique initialization, critical-roll ranges/order, progression threshold and fractional increase against native instructions. Inspected VB runtime conversion instructions and control-word constants. Git whitespace checks passed; no tests or game playthrough were run.

Committed only reusable tooling and summarized findings. The original executable retains its documented SHA-256; private analysis evidence remains local. The solo site was not restarted or replaced, paused Rust files were not staged, and no character database, credentials or live protocol were changed.

## Remaining work

Recover the separate ranged handler, enemy damage, gauge thresholds/timing and status effects. Confirm equipment fields, original starter skills and progression persistence; current server placeholders are not authoritative. A port must preserve signed-word arithmetic, floor order, RNG consumption and x87/single-precision boundaries, with invalid-input/overflow and compatibility paths still explicit. Browser gameplay remains provisional JavaScript; this task does not resume or deploy Rust/WASM.
