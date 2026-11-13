# Run Quest client in CrossOver

## Objective

Launch the archived Quest Online client in the user's existing CrossOver bottle and identify the compatibility fix needed for its SocketWrench ActiveX control.

## Initial state

- Existing bottle: `/Users/willjasen/.binds/sync/AppData/CrossOver/Bottles/Quest RPG`, Windows 7 64-bit (`WineArch = win64`).
- Client installed under `drive_c/Program Files (x86)/Quest`; its `client.exe` is PE32.
- `CSWSK32.OCX` was already present under `drive_c/windows/syswow64` and matched the archived file (SHA-256 `588d52fa78362728b2b7b9a0077e2e0c79be0741e4b83b88f963aafca76564bb`).
- The OCX imports `MFC42.DLL`; that dependency was absent. A registration attempt failed with “Failed to load DLL”.

## Actions

- Confirmed the current bottle uses a 64-bit Wine architecture. A new 32-bit bottle was unnecessary for this client.
- Installed CrossOver's **Microsoft Visual C++ 6.0 (4.2 & 6.0) Redistributable** recipe into the existing `Quest RPG` bottle. CrossOver describes this package as including `mfc42`, `mfc42u`, and `msvcp60`.
- Confirmed those runtime files appeared in `drive_c/windows/syswow64` and CrossOver listed the VC++ 6 runtime as installed.
- Launched the existing `Quest` entry. The client displayed its main menu and the status “server is offline. please try again later.”
- Left `config.ini` unchanged. It currently points to `depression.homeip.net`, port `161`; the game client reached its offline screen. No account credentials were entered.

## Result and remaining work

The client UI runs in the existing CrossOver bottle after installing the missing VC++ 6 runtime. The historical game server is unavailable, so online login/gameplay is not verified. The game did not require a new 32-bit bottle for startup. If server work proceeds, use a local/test endpoint in `config.ini` before attempting protocol development.

## Related context

- [Quest client reverse engineering](2026-11-13-quest-client-reverse-engineering.md)
