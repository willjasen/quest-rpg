# Quest progression recovery

## Objective and initial state

Continue the [enemy-turn recovery](2026-12-19-quest-enemy-turn-recovery.md) for the eventual solo-mode update. Recover victory rewards, level thresholds, allocation and defeat penalties without changing provisional browser gameplay. The saved exporter covered 36 candidates. Preserve the paused Rust scaffold, solo site, original binaries and character data.

## Actions and reproducible commands

Cross-checked private pseudocode with bounded native instructions. Decoded only referenced constants, power exponents and runtime conversion/control-word values. Expanded the exporter to 45 candidates, adding experience, post-victory controls, coordinate setters, allocation increase/decrease/apply/display and battle UI cleanup. Extended direct-reference reporting to progression, position and the allocation-array pointer.

Added signatures for `__vbaPowerR8` (two stack doubles, callee pops 16 bytes), `__vbaR8IntI4` (ST0 to EAX, floor first), and `__vbaFpCy` (ST0 to signed fixed-point EDX:EAX). Currency conversion loads the runtime default control word, multiplies by 10000 and converts to a signed 64-bit integer. Added explicit ST0 return storage for the experience helper; an initial dynamic 80-bit return annotation incorrectly introduced a hidden return pointer and was replaced. Compatibility-division signatures specify ST0 input/output and callee-popped double/integer denominators; they improve stack tracking, not a complete compatibility implementation.

Use a compatible JDK, the existing analyzed project, and a new private `OUTPUT` directory:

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
  --start-address=0x45e320 --stop-address=0x45e3a0 "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4dc6b0 --stop-address=0x4dd420 "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4d7c43 --stop-address=0x4d7ca9 "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4d928f --stop-address=0x4d954b "$CLIENT"
objdump -d --x86-asm-syntax=intel \
  --start-address=0x4cdd00 --stop-address=0x4ce550 "$CLIENT"
objdump -d --x86-asm-syntax=intel --disassemble-symbols=__vbaFpCy "$DLL"
objdump -d --x86-asm-syntax=intel --disassemble-symbols=__vbaR8IntI4 "$DLL"
```

Keep executables, Ghidra projects, pseudocode, native captures and logs outside Git. Read-only processing discards analysis annotations.

## Victory rewards and level thresholds

These formulas describe normal valid values on the observed arithmetic path. Let `A` be enemy power at `0x4EF818`, `H` maximum enemy HP at `0x4EF814`, and `L` the current player level.

| Evidence | Recovered behavior |
| --- | --- |
| Encounter reply `0x4D7C43`-`0x4D7CA9` | XP reward is `max(2, floor((A / 4) ** 0.97 + H * 0.25))`, stored at `0x4EF830`. Both `A` and `H` are clamped to at least one earlier in the reply. |
| Victory `0x4DC8FD`-`0x4DC93B` | Adds that XP reward to the double at `0x4EF130` and floors the result; later clamps negative accumulated XP to zero. Increments two counters at `0x4EF124` and `0x4EF128`; their exact labels remain unresolved. |
| `0x4DC941`-`0x4DC99E` | Gold reward is `floor((trunc(A / 4) + H * 0.45) ** 0.9)`, with zero changed to one. The division of power is integer division, unlike the XP formula. |
| `0x4DC99E`-`0x4DC9CB` | Converts the gold reward to VB Currency and adds it to the fixed-point wallet at `0x4EF420`/`0x4EF424` with native add/carry instructions. |
| Experience helper `0x45E320`-`0x45E397` | Threshold `T(L) = 2 * L * (L + 3) ** 2`. A zero short override uses current player level; other overrides use the supplied short. |
| `0x4DC9F8`-`0x4DCA28` | Compares already-updated XP plus the same XP reward against `T(L)`, then increments level once if at least the threshold. This is a second use of the reward in the comparison, not a second XP credit. Do not silently normalize it. |
| `0x4DCA28`-`0x4DCA50` | Increments level once and assigns five allocation points at `0x4EF840`; this handler does not loop through multiple levels or subtract the threshold from XP. |

The former `battle_control_setup` candidate at `0x4DE4C0` enables the allocation controls following level-up; it is now labeled `allocation_control_setup`. `0x4DE6A0` disables the same control groups on the non-level-up path. These are analysis labels, not recovered original names.

Referenced doubles are `0x404668=4`, `0x402628=0.25`, `0x4047C8=0.45`, `0x4047D0=50`, `0x4046F8=0.95`; native pushed doubles supply exponents 0.97 and 0.9. Signed widths, x87/double boundaries and floor order remain relevant.

## Allocation follow-through

The available-points references identify increase `0x4CDD00`, decrease `0x4CDE60`, and apply `0x4CDFC0`. Native `0x4CDD59`-`0x4CDD76` permits an increase only when the selected signed-word allocation is below three and available points are positive; it transfers one point from the pool into that slot. `0x4CDEB9`-`0x4CDECC` refunds one only when the slot is positive. Slots are word-sized with a native two-byte stride; an apparent typed-pointer multiplication in pseudocode is not a source-level indexing specification.

Application checks that the six signed-word allocations sum to five at `0x4CE0C4`, then updates:

| Slot | Native destination | Increase per allocated point |
| --- | --- | --- |
| 0 | Maximum HP, `0x4EF31E` | 1 |
| 1 | STR, `0x4EF32A` | 1 |
| 2 | DEF, `0x4EF324` | 1 |
| 3 | DEX, `0x4EF326` | 1 |
| 4 | INT, `0x4EF328` | 1 |
| 5 | Maximum MP, `0x4EF322` | 1 |

The additions are signed-word operations at `0x4CE0CE`-`0x4CE10B`. Current HP and MP are not increased by those additions. Application constructs an `lup:` report, calls `0x478FA0`, disables allocation controls and follows battle UI cleanup. Transport/server-side application is not verified. `0x4DF4F0` displays the six allocations. Cleanup at `0x4DE880` clears battle UI and selects `OnMap`; it is not an allocation-array reset or a verified HP-restoration routine. Complete later reset/persistence behavior remains unresolved.

## Defeat penalties and restart

Native `0x4D928F`-`0x4D9312` clears the fixed-point wallet and updates XP:

- Through level 50: `floor(XP * 0.95)`.
- Above level 50: `floor(XP - (T(L) - T(L - 1)))`.

This branch does not decrement level. It then uses coordinate setters at `0x486B10` and `0x486B40`, storing raw single-precision X=-2890 and Y=-3036 and clearing their associated movement words. The native restart sequence selects `RestartNearTown` and requests `llirrem`. Tile-coordinate conversion, the restart callback, HP restoration and final persistence remain unresolved; do not equate this with the browser's current full-HP reset.

## Verification and final state

The final saved 45-candidate exporter compiled and ran read-only; all candidates completed and all three TSV reports were emitted. Corrected the hidden-return-pointer annotation and confirmed output exposes experience arithmetic, the XP-generation exponent, and currency conversion. Native instructions independently confirm reward/threshold ordering, allocation caps/destination fields and defeat penalties. The original executable retains its documented SHA-256. Git whitespace checks passed; wrong-binary/output-rejection paths were not exercised.

No tests or game playthrough were run. No original executable was executed or patched, no character data/configuration/credentials were opened, and no environments were started/stopped. Browser gameplay is unchanged; Rust/WASM remains paused.

## Remaining work

Recover restart/HP restoration and save behavior, including later allocation-array resets and confirmation handling. Gauge-control values, named statuses, complete ranged/spell actions, equipment meanings, starter values, numeric overflow and compatibility behavior still need recovery before replacing provisional solo rules.
