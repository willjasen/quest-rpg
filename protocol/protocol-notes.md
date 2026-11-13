# Quest client protocol notes

## Scope

Static analysis of the recovered Quest Beta 4.3.0 client from the May 2006 full installer. The installer and game client have not been executed. Treat findings as leads until confirmed from code or an authorized test server.

## Connection configuration

- The client has a `\config.ini` path and reads `qms_server` and `qms_port` under the `Game Server` section through its bundled `IniFile` class.
- The embedded value adjacent to `qms_port` in the VB6 string table is `161`. This indicates the configured default port value, but the exact call path and transport behavior have not yet been confirmed.
- Version history says the 4.3.0-era `qms_server` default is `homegrown.dhs.org`; this hostname is documented in the extracted version history, not independently confirmed as an embedded client default.
- The client uses the `SocketWrenchCtrl.Socket` ActiveX control (`CSWSK32.OCX`, Catalyst SocketWrench 3.60.3640). The PE imports only `MSVBVM60.DLL`; network functions are therefore mediated by the VB runtime/ActiveX control rather than obvious direct Winsock imports.

## Code clues

- Retained VB6 module names include `modSocketParser` and `encryption`.
- Other retained UI/form names include `frmSignOn`, `frmNewUser`, `frmChat`, and `frmSettings`.
- Error and status strings mention the Quest Master Server, version acceptance, capacity, login/register outcomes, and single-client restrictions. These identify likely protocol operations but do not reveal their packet encoding.
- The version history says client/server packets had been encrypted since 2000. The cipher, keying, framing, and integrity checks remain unknown.

## Unknowns and next analysis

- Whether the client uses TCP or UDP, beyond the SocketWrench control association.
- Exact connect flow, timeout/reconnect behavior, and any master-server versus game-server roles.
- Packet boundaries, message identifiers, field encoding, character encoding, and checksums.
- Encryption algorithm, key material, initialization, and whether encryption is applied before or after framing.
- Login, registration, chat, movement, and game-state request/response schemas.

Next, map code references around the `modSocketParser` and `encryption` VB project metadata, then trace callers and SocketWrench event/property access in a disassembler suited to native VB6. Do not infer a server implementation contract from strings alone.
