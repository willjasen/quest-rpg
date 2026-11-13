# CrossOver Quest client OCX registration

## Objective

Diagnose the CrossOver startup error `Run-time error '339': Component 'CSWSK32.OCX' or one of its dependencies not correctly registered` shown when launching the Quest client.

## Initial state and evidence

- The affected CrossOver bottle is named `Quest RPG` and uses Windows 7 (from the user's screenshot).
- The error is VB6 runtime error 339, which indicates a required ActiveX control is absent or not registered.
- The archived Quest Beta 4.4.1 installer at `/tmp/questfullrt-20070315194123.exe` has a valid NSIS CRC and lists `CSWSK32.OCX` (107,784 bytes, SHA-256 `588d52fa78362728b2b7b9a0077e2e0c79be0741e4b83b88f963aafca76564bb`). The matching Beta 4.3.0 payload also contains this control.
- Static analysis previously identified it as Catalyst SocketWrench Control 3.60.3640.
- The 4.4.1 `client.exe` payload is not currently decodable by the repository's legacy NSIS extractor. The user's installed client and OCX were subsequently inspected directly in the CrossOver bottle.

## Recommended repair

Use CrossOver's **Run Command** for the existing `Quest RPG` bottle and run its bundled 32-bit `regsvr32.exe` against the installed copy of `CSWSK32.OCX`:

```text
C:\windows\syswow64\regsvr32.exe C:\windows\syswow64\CSWSK32.OCX
```

On a 32-bit bottle, use `C:\windows\system32\regsvr32.exe`. If the OCX is not present, use CrossOver **Open C: Drive** to locate the Quest install directory, then install the control from the same archived Quest package into that bottle before registering it. Keep the file in the bottle; do not copy it into macOS system directories or download an unrelated OCX build.

## Verification and recovery

1. Confirm the target OCX exists in the Quest install directory inside the bottle.
2. Run the architecture-matched `regsvr32.exe` and confirm Windows reports registration success.
3. Launch the `Quest` entry again. If error 339 persists, capture the exact message and check whether another named control is reported; this may expose a second missing dependency.
4. If registration fails, retain the error text and inspect whether the OCX is blocked, corrupt, or missing a dependency. Do not change bottle architecture or overwrite controls from other applications without evidence.

The repair is limited to the CrossOver bottle. Registration has not yet succeeded; a `regsvr32: Failed to load DLL` dialog appeared after the user entered a command targeting `C:\windows\syswow64\CSWSK32.OCX`. The installed file exists and matches the archived package, so the dialog's cause remains undetermined.

## Bottle inspection update (2026-11-13)

- The user's active bottle is `/Users/willjasen/.binds/sync/AppData/CrossOver/Bottles/Quest RPG` (not under the default `~/Library/Application Support/CrossOver/Bottles` location).
- `drive_c/Program Files (x86)/Quest` contains `client.exe`, assets, docs, and `config.ini`; `drive_c/windows/syswow64/CSWSK32.OCX` exists and is 107,784 bytes.
- The installed OCX is a 32-bit PE and its SHA-256 matches the archived Beta 4.4.1 package. The client is also a 32-bit PE. `cxbottle.conf` specifies `Template = win7_64`.
- An earlier attempt used a placeholder path, then a later screenshot showed a command targeting `C:\windows\syswow64\CSWSK32.OCX`; it still reported `Failed to load DLL`. The Run Command field is truncated in the screenshot, so the full command cannot be confirmed.
- A direct CrossOver CLI attempt could not find the bottle because it resides in the custom synced location rather than CrossOver's default bottle directories. No bottle files or registry settings were modified during inspection.

## Related context

- [Quest client reverse engineering](2026-11-13-quest-client-reverse-engineering.md)
