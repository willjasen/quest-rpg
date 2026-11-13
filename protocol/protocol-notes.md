# Quest client protocol notes

## Scope

Static analysis of the Quest Beta 4.3.0 and 4.4.1 clients recovered from archived installers, plus observations of 4.4.1 traffic on a loopback TCP connection.

## Connection configuration

- The client has a `\config.ini` path and reads `qms_server` and `qms_port` under the `Game Server` section through its bundled `IniFile` class.
- The embedded value adjacent to `qms_port` in the VB6 string table is `161`. The loopback capture below confirms TCP for the 4.4.1 version check.
- Version history says the 4.3.0-era `qms_server` default is `homegrown.dhs.org`; this hostname is documented in the extracted version history, not independently confirmed as an embedded client default.
- The client uses the `SocketWrenchCtrl.Socket` ActiveX control (`CSWSK32.OCX`, Catalyst SocketWrench 3.60.3640). The PE imports only `MSVBVM60.DLL`; network functions are therefore mediated by the VB runtime/ActiveX control rather than obvious direct Winsock imports.
- The installed Beta 4.4.1 client embeds `depression.homeip.net` and port `161` in its VB6 string table; the bottle's `config.ini` has the same endpoint. The local probe used port `16161`.

## Code clues

- Retained VB6 module names include `modSocketParser` and `encryption`.
- Other retained UI/form names include `frmSignOn`, `frmNewUser`, `frmChat`, and `frmSettings`.
- The version history describes packet encryption. The 4.4.1 startup code uses byte inversion (XOR with `0xff`) on the framed request and decodes incoming bytes with the same transform before parsing.

## Version check

On two loopback TCP connections, Beta 4.4.1 sent `c6 cf c5 bf da cb cb ce c2 de d5 56` and waited for a reply. Inverting every byte produces `90:@%441=!*\xa9`. Command `90` carries the hardcoded release token `@%441=!*`, followed by the frame terminator `0xA9` (`©`). The same startup handler sends the request and then sets the window title to “server found. checking if your version is acceptable...”.

The corresponding 4.3.0 handler builds `90:430#)@\xa9`. Both tokens contain the installer release digits, even though the clients' Windows file metadata differs. The meaning of the punctuation is unknown. See the [version handshake runbook](../runbooks/2026-11-13-quest-version-handshake.md) for installer recovery, disassembly addresses, and the comparison.

The 4.4.1 receive parser splits decoded frames on the first colon and handles these version replies:

| Decoded message | On-wire hex | Client branch |
| --- | --- | --- |
| `91:1©` | `c6 ce c5 ce 56` | Accept version |
| `91:0©` | `c6 ce c5 cf 56` | Version too old |
| `91:2©` | `c6 ce c5 cd 56` | Server full |
| `91:3©` | `c6 ce c5 cc 56` | Multiple clients |

A loopback probe sent `91:1©` to the running 4.4.1 client. The title changed to “quest master server is allowing your version...”, and the client sent no automatic follow-up during observation. The user confirmed that Create and Enter were clickable after acceptance. The other reply values come from static analysis. See the [loopback runbook](../runbooks/2026-11-13-quest-version-loopback.md).

The earlier loopback echo returned command `90` to the client. The “server found” title is set when the client sends its request, before it handles any version reply. The client sent no follow-up during that observation window.

## Character registration

The race list is built into the 4.4.1 client. Selecting a race sends `125:<race>`. Its reply has three groups containing a skipped field and two stats, ordered as defense/dexterity, max HP/intelligence, and max MP/strength, then skill name/value pairs.

The registration form sends `29:<nickname>:<email>:<gender>:<race>`. The loopback server saved the character to SQLite and replied with the standalone `newuser_success` frame. The client also handles `93:0` as a duplicate nickname, `93:1` as an email account limit, and `93:2` as an undeliverable password email. The local server handles password setup separately from registration. See the [registration runbook](../runbooks/2026-11-13-quest-local-registration.md).

## Sign-in

The manual sign-in form sends `88:<nickname>:<password>:<computer name>`. Auto login omits the computer name. The local server accepts both forms and replies with a standalone `correct_login` or `incorrect_login` frame. The success handler requests character and world data next. The replies have been verified with a synthetic loopback client. See the [local login runbook](../runbooks/2026-11-13-quest-local-login.md) for password setup and the remaining client checks.

## Open questions

- Determine the historical server's version policy and whether other builds follow the same token format.
- Map reconnect behavior, the post-login character data and remaining registration behavior, and the chat, movement, and game state messages.

Wayback CDX lists two HTTP 404 captures for the advertised `clientdbg.zip` URL. No debug binary was recovered from those captures.
