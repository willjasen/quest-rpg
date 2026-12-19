# Quest enemy-turn recovery

## Objective and initial state

Continue the [attack recovery](2026-12-19-quest-attack-recovery.md) and [combat recovery](2026-12-19-quest-combat-decompilation.md), concentrating on enemy retaliation, initiative and turn timing. The saved exporter covered 31 candidates; enemy arithmetic was partly omitted because `__vbaFpI2` lacked an x87 signature. Preserve the paused Rust scaffold, JavaScript solo site on port 8083, original executable and character data.

## Actions and reproducible commands

Compared bounded native instructions with private Ghidra output. Decoded only referenced PE constants, defensive-skill labels, timing-setting labels and the DLL-call descriptor. Inspected the installed VB runtime without executing it. Expanded the exporter to 36 candidates: enemy-gauge update, battle-message update, the Sleep thunk and two timing writers. Added `global_references.tsv` for selected timing/gauge/status/one-shot-flag addresses; it reports direct references, not complete indirect or overlapping writes.

Added `__vbaFpI2` to the saved custom x87 annotations, with ST0 input and signed AX output. The script now requires four expected conversion imports. The installed runtime uses `frndint`, word conversion and exception checks; under its recorded default control word this is nearest/even rounding, unlike the floor-based attack conversion. Improved exports expose enemy damage and Parry arithmetic; other VB6 signatures and return paths remain unreliable.

Use the existing analyzed project, compatible JDK, and a new private `OUTPUT` directory:

```sh
"$GHIDRA_HOME/support/analyzeHeadless" \
  "$PWD/dist/quest-decompilation/projects" QuestClient \
  -process client.exe -noanalysis -readOnly \
  -scriptPath "$PWD/scripts/ghidra" \
  -postScript QuestDecompile.java "$OUTPUT"
```

With `CLIENT` and `DLL` pointing to the installed Beta 4.4.1 executable and VB runtime:

```sh
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4d8a60 --stop-address=0x4d9320 "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4dd420 --stop-address=0x4dd7b0 "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4d8250 --stop-address=0x4d8570 "$CLIENT"
objdump -d --x86-asm-syntax=intel --disassemble-symbols=__vbaFpI2 "$DLL"
```

Keep binaries, projects, pseudocode, native captures and logs outside Git. Analysis annotations are discarded by read-only processing.

## Enemy damage and defenses

These findings describe `0x4D8A60` for normal valid values and the observed non-compatibility arithmetic path, not all combat/control states.

| Evidence | Recovered behavior |
| --- | --- |
| `0x4D8AE0` onward; `0x480360` | Mitigation `M = DEF / 3 + armor_value + equipment_defense / 3`. Armor value is the signed word at `0x4EF440`; the equipment helper contributes signed AX. Individual equipment-field meanings remain unresolved. |
| Native mitigation comparisons/divisions | Zero mitigation uses unmitigated power. Otherwise use `(enemy_hp / enemy_max_hp) * enemy_power * (1 - min(M, 95) / 100)`. There is no lower mitigation clamp in this path. Injured enemies deal less damage. Zero maximum enemy HP exits before this calculation. |
| `0x4D8E8B`-`0x4D8E9E` | Convert damage with `__vbaFpI2`, then raise values below one to one. This minimum precedes defensive checks; it is not a minimum on the final damage. |
| `0x4D8EA0` onward; write at `0x4DB3CB` | A one-shot flag set by the ranged-attack candidate is cleared and selects roll 1..6; otherwise roll 1..9. A roll of one sets damage to zero and awards five points each to Dodge and Parry. The subsequent defensive draws still occur. |
| `0x486EC0`; literals `0x4240DC`, `0x4240F8` | Confirms Parry name/value at `0x4EF648`/`0x4EF650`, and Dodge at `0x4EF658`/`0x4EF660`. |
| `0x4D9060`-`0x4D90E8` | With default dexterity ratio `r`, draw an integer from `VB_I4(-r * 10)` through `VB_I4(abs(2.5 - r) * 1000)`, then draw selector 1..3. The native code calls the ratio helper twice; preserve RNG order and conversions. |
| `0x4D90EE`-`0x4D9194` | Selector one tries Dodge: the signed-word roll must be strictly below Dodge skill. Success makes damage zero and awards integer-truncated `(level + 120) / 20` points. |
| `0x4D9199`-`0x4D924C` | Other selectors try Parry: the signed-word roll must be strictly below Parry skill. Success replaces damage with `VB_I2(damage * 0.25)` and awards integer-truncated `(level + 120) / 40` points. There is no second minimum adjustment, so Parry can reduce small hits to zero. |
| `0x4D9275`-`0x4D9289` | Subtracts final signed-word damage from player HP, then enters defeat handling if HP is below one. |

`VB_I2` and `VB_I4` above refer to the observed runtime conversions, not generic host-language casts. Preserve signed-word truncation, single/x87 precision boundaries and callbacks: an earlier miss award can alter skills before the later defensive comparison. Full defeat penalties/recovery, overflow/error handling and compatibility arithmetic are not yet specifications.

Referenced constants were decoded using their native operand widths: doubles `0x401558=3`, `0x401958=0`, `0x401918=95`, `0x401910=100`, `0x401950=1`, `0x402448=2.5`, `0x404700=1000`, `0x402628=0.25`; float `0x401700=10`. Initial partial-float interpretations of double constants produced misleading zeros and were rejected.

## Initiative and gauge scheduling

Initial setup `0x4D8250` draws `A` from 2..4 and `B` from 4..9, then calculates the default dexterity ratio. The enemy starts when `DEX < enemy_power / A` and `ratio <= B * 0.1`; `0x404690` is a double 0.1. Native comparisons use x87 values, so the pseudocode's apparent float casts are not an exact precision specification.

The selected actor's initial gauge is `VB_I2(control_property_1 - 1)`, not the full threshold: the float at `0x4019F4` is one. The other gauge uses `VB_I4(control_property_1)` followed by integer division by two. Enemy-start setup immediately calls enemy damage; player-start setup enables actions. Actual control-property values and their initialization remain unresolved.

Scheduler `0x4DD420` pumps UI events and loops until it selects an actor:

1. Before readiness checks, when the player gauge is divisible by five, calls the thunk at `0x416E20` with the sign-extended timing word `0x4EF0B8`. The descriptor at `0x416E08` names `kernel32` and `Sleep`, confirming a requested delay in milliseconds.
2. Checks the player gauge against control property one minus two, then checks the enemy similarly. Enemy readiness overwrites player readiness at `0x4DD6CB`, so the enemy wins a simultaneous-ready tie.
3. Even after selecting an actor, increments the player gauge. Positive counter `0x4EF836` is decremented and skips the enemy increment. Otherwise positive `0x4EF838` skips/decrements on every third local iteration; other iterations increment the enemy. These counters suppress increments, not the earlier readiness check. Exact status names remain unresolved.
4. On the next loop boundary, disables battle timers and dispatches player flag zero or enemy flag minus one.

Timing references identify a `config.ini` lookup in `0x455B20`: section `Misc`, key `battledelay`, default string `2`, converted to a signed word at `0x45651F`. No configuration file was opened. A separate non-`hero` statistics path at `0x4E7920` also writes two at `0x4E7B25`; this is not unconditional encounter initialization. Requested Sleep durations do not establish actual wall-clock pacing, which also includes UI work, OS scheduling and unresolved gauge values.

## Verification and final state

Ghidra compiled and ran the final saved exporter read-only; all 36 candidates completed and all three TSV reports were emitted. Cross-checked damage, defensive draws/reduction, initiative, readiness precedence, status-counter ordering and timing references against native instructions. Confirmed the Sleep descriptor and installed runtime conversion. The original executable retains SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. Git whitespace checks passed. No tests or game playthrough were run; rejection paths were not exercised.

Only reusable tooling and summarized findings belong to this milestone. The browser's provisional combat is unchanged, Rust/WASM remains paused, and no environments were started/stopped. Character data, credentials, original binary bytes and live protocol were untouched.

## Remaining work

Recover gauge-control values/initialization, remaining timer/input transitions and named status effects. Complete ranged/spell actions, equipment meanings, starter skills, defeat/progression persistence, and numeric overflow/compatibility behavior before replacing prototype rules or resuming the Rust port.
