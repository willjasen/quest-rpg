# F02 chest control recovery

## Objective and initial state

Continue [map transition recovery](2026-12-19-f02-map-transition-recovery.md) without running the client. Tiles 23/33 enabled an unidentified control; the browser displayed an explicitly provisional notice. The task branch started clean.

## Investigation

The exact Beta 4.4.1 client's `frmMain` ObjectInfo at `0x40B20C` has 224 control records at `0x40B28C`. The VB6 control index is at record offset `0x0C`, and the name pointer is at `0x20`; form control getter slots use `0x2F8 + 4 * index` ([ControlInfo format](https://docs.rs/visualbasic/latest/visualbasic/vb/control/struct.ControlInfo.html), [form vtable reference](https://github.com/VBGAMER45/Semi-VB-Decompiler/blob/master/Semi%20VB%20Decompiler/UNKVCALL_frmClient_ANALYSIS.md)). The computed mappings `0x500` to `pbScreen` and `0x570` to `pbMine` agree with the previously decompiled mining setup. The relevant records map:

| Getter | Index | Control |
| --- | ---: | --- |
| `0x3DC` | 57 | `pbChest` |
| `0x400` | 66 | `lstChest` |
| `0x404` | 67 | `lblChestGold` |

To reproduce the metadata mapping without modifying the executable, substitute the local client path below. The script checks the exact hash and reads only the PE sections and these control records; it emits no asset or credential data.

```sh
python3 - /path/to/client.exe <<'PY'
import hashlib, struct, sys
d = open(sys.argv[1], "rb").read()
assert hashlib.sha256(d).hexdigest() == "2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c"
pe = struct.unpack_from("<I", d, 0x3c)[0]
opt = pe + 24
base = struct.unpack_from("<I", d, opt + 28)[0]
table = opt + struct.unpack_from("<H", d, pe + 20)[0]
sections = [struct.unpack_from("<IIII", d, table + i * 40 + 8)
            for i in range(struct.unpack_from("<H", d, pe + 6)[0])]
def off(va):
    for _, rva, size, raw in sections:
        if base + rva <= va < base + rva + size:
            return raw + va - base - rva
    raise ValueError(f"unmapped VA {va:#x}")
def u32(va): return struct.unpack_from("<I", d, off(va))[0]
def u16(va): return struct.unpack_from("<H", d, off(va))[0]
optional = 0x40b20c + 0x38
count, controls = u32(optional + 0x20), u32(optional + 0x24)
assert (count, controls) == (224, 0x40b28c)
for i in range(count):
    record = controls + i * 0x28
    index = u16(record + 0x0c)
    if index in (57, 66, 67, 130, 158):
        name = off(u32(record + 0x20))
        print(hex(0x2f8 + index * 4), index, d[name:name + 64].split(b"\0")[0].decode("ascii"))
PY
```

In the previously assembly-cross-checked tile branch `0x4B7480`, tiles 23 or 33 outside native region 4 set two properties on `pbChest` to true, pass `lstChest` and `lblChestGold` to `0x486770`, then reset the skill menu through `0x49AA00`. The newly decompiled helper populates six list entries through another helper and assigns a `Gold: ` label. This corrects the earlier description of the list/label operation as a copy. The native `pbChest` event sink has no non-null event entries; this is a panel, not evidence of an independent click handler.

The event records for `cmdChestEquip`, `CmdChestPut` and `cmdChestTake` lead through checked `sub [esp+4], imm32; jmp rel32` thunks to `0x495260`, `0x495410` and `0x495590`; their decompilations call separate helpers and, on success, refresh the same list and label. `lstChest` has two event thunks to `0x4B9BD0` and `0x4B9C40`. These control names and call paths support a chest-related UI, but do not by themselves establish complete storage rules, persistence, network semantics or a building destination.

Added six candidates to the existing exact-hash exporter. Run the [previous read-only Ghidra command](2026-12-19-f02-map-transition-recovery.md) with a new private output directory. Generated output remains outside Git; VB6 signatures and conversions still require assembly cross-checks.

## Verification and remaining work

All 77 candidates completed in the read-only export, the client hash was unchanged, and the documented metadata probe returned all five expected mappings. Updated the browser's manual notice to identify the chest-related evidence and explicitly state storage is unavailable; this notice is not the native chest UI and the browser does not implement the region condition. Two focused Playwright tests passed, exercising both tiles and the existing Mining transition. `git diff --check` passed.

Recover storage operation and persistence rules, native region mapping and the F01 raw-coordinate conversion before implementing chest storage or native transitions. Do not equate this evidence with Piggy's Pub or claim native parity for the notice.
