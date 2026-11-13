# Quest client protocol notes

For the action-to-command summary, confidence levels, and local server behavior, see the [client command map](client-command-map.md).

## Scope

Static analysis covers the recovered Quest Beta 4.3.0 client from the May 2006 full installer and the installed Beta 4.4.1 client. The installed client has been run in CrossOver for controlled loopback observations. Treat static-analysis conclusions as leads until confirmed from code or an authorized test server.

## Connection configuration

- The client has a `\config.ini` path and reads `qms_server` and `qms_port` under the `Game Server` section through its bundled `IniFile` class.
- The embedded value adjacent to `qms_port` in the VB6 string table is `161`. This indicates the configured default port value; the exact call path is unconfirmed, while loopback runtime testing confirms the observed connection uses TCP.
- Version history says the 4.3.0-era `qms_server` default is `homegrown.dhs.org`; this hostname is documented in the extracted version history, not independently confirmed as an embedded client default.
- The client uses the `SocketWrenchCtrl.Socket` ActiveX control (`CSWSK32.OCX`, Catalyst SocketWrench 3.60.3640). The PE imports only `MSVBVM60.DLL`; network functions are therefore mediated by the VB runtime/ActiveX control rather than obvious direct Winsock imports.
- The installed Beta 4.4.1 client embeds `depression.homeip.net` and port `161` in its VB6 string table; the bottle's `config.ini` has the same endpoint. The local probe used port `16161`.

## Code clues

- Retained VB6 module names include `modSocketParser` and `encryption`.
- Other retained UI/form names include `frmSignOn`, `frmNewUser`, `frmChat`, and `frmSettings`.
- The version history describes packet encryption. The 4.4.1 startup code uses byte inversion (XOR with `0xff`) on the framed request and decodes incoming bytes with the same transform before parsing.

## Version check

On two loopback TCP connections, Beta 4.4.1 sent `c6 cf c5 bf da cb cb ce c2 de d5 56` and waited for a reply. Inverting every byte produces `90:@%441=!*` followed by frame terminator `0xA9`. Command `90` carries the hardcoded release token `@%441=!*`. The same startup handler sends the request and then sets the window title to “server found. checking if your version is acceptable...”.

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

## World entry and encounters

After sign-in, the client requests `otbag`, `lc`, `lbp`, `load_motd`, and `getweather`. The `lc` request is observed, but its response contract remains unknown; the local server records receipt and sends no guessed reply. The local server uses `86:<race>:<gender>:0:`, `spritenum:1`, and the full `travelbag` record to set up a starter character, plus an empty `load_backpack` and clear weather. `load_motd:<message>` opens the main form, which loads the installed Llirrem map. The sprite is local; sending the index before the MOTD was verified to render it in CrossOver. The `86` placeholder does not contain the user's password.

Static analysis of the 4.4.1 client shows that the login-time `lc` request is followed in the receive parser by a `clanlist` handler that populates the `lstClans` UI list. This strongly suggests `lc` asks the server to load clan names. The pairing is an inference from request order and matching UI/parser code; the original server's `clanlist` payload format has not been recovered, and the local prototype does not yet answer `lc`.

The client also sends `corpselist` when loading a map. Its receive parser has a matching `corpselist` branch that processes a list and calls the corpse-rendering routine; separate `addcorpse` and `delcorpse` branches update corpse state. The client includes `corpse.bmp` and `corpsemask.bmp`. This establishes the corpse-list/update command family and its UI purpose, but not the original list payload schema or loot/removal exchange. The local prototype does not yet implement corpse replies.

A loopback capture during a LoopHero session recorded `39:-2890:-2922:0:1` repeatedly at approximately 10.5-second intervals while stationary. During controlled southward keyboard movement, the client sent the same command about every 0.4–0.56 seconds; captured frames included `39:-2918:-3050:0:1`, then progressively smaller Y values through `-3214`, while X remained `-2918`. The visible distance-from-town value increased from 29 to 180. This directly maps movement to command `39` coordinate updates, with a slower stationary heartbeat. The [static control trace](client-controls.md) identifies the final fields as client activity state and map ID, with 0 for the observed on-map state and 1 for Llirrem. The full state enumeration and original server handling are unknown. The local prototype recognizes command `39` and logs its name without interpreting the payload or replying.

The server log and screenshot show the client sends `quit` on exit, after its periodic `39` updates. The confirmation handler statically confirms a bare `quit` payload; original-server behavior remains unverified.

A level 1 forest encounter sends `95:<level>:<distance>`. The prototype replies `23:Slime:5:5:Local encounter:0:` only for a level 1 request with a valid distance. That exchange was verified in CrossOver. In the current playthrough, walking south through the grass to distance 538 opened the battle interface and produced `Encounter request outside the local level 1 prototype.` The user reported a non-Slime encounter; the available screenshot showed no identifiable monster sprite. The exact request fields were not present in the earlier log, so whether this was another level or a malformed field is not established. The current logger records validated level and distance values without logging the raw payload. Original server encounter selection and the rest of the battle exchange remain unresolved. See the [world entry runbook](../runbooks/2026-11-13-quest-world-entry.md) and [client command map](client-command-map.md).

## In-game chat

A loopback capture from the signed-in Beta 4.4.1 client recorded the outbound frame `1:hello again` after sending that message. The client displayed its own message locally as `<LoopHero> hello again`; that local echo does not establish server delivery. The prototype server now accepts command `1` from signed-in sessions and relays `1:<nickname>:<message>` to other signed-in local clients. Two synthetic TCP clients verified the relay framing and recipient behavior. The remote-message display path has not yet been verified in the running client, and the historical server's full chat features (including private messages) remain unknown. See the [chat relay runbook](../runbooks/2026-11-13-quest-chat-relay.md).

## Open questions

- Determine the historical server's version policy and whether other builds follow the same token format.
- Recover the original-server payload formats and behavior for `lc`/`clanlist`, `corpselist`, command `39` activity states, and `quit` server handling.
- Map reconnect behavior, remaining character and registration data, chat receive framing (including private messages), combat replies, and game state messages.

Wayback CDX lists two HTTP 404 captures for the advertised `clientdbg.zip` URL. No debug binary was recovered from those captures.

## Installed client socket-event disassembly

Read-only inspection of the installed Beta 4.4.1 client (`client.exe`, PE32 x86, SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`) and its installed `CSWSK32.OCX` (SHA-256 matches the archived control above) provides additional leads:

- The zero-argument native callback at RVA `0xE1FB0` sets the UI text `Quest <server found. checking if your version is acceptable...`. Its signature and behavior are consistent with a SocketWrench connect event. It does not itself send the observed initial request.
- The one-argument callback at RVA `0xE20D0` performs Variant/array conversions and iteration, and repeatedly calls a helper. It is a strong candidate for the data-arrival path, but the exact event name and parser path are not established.
- The three-argument callback at RVA `0xE3A60` selects between `server is offline. please try again later.` and a `Lost connection to server` message based on an internal state value, then calls a method on a control object. Its signature and behavior are consistent with an error event; the method's meaning and precise state transition remain unresolved.
- Strings in the matching SocketWrench control identify `Connect`, `RecvData`, `SendData`, `Disconnect`, `Connected`, `State`, and event fields including `Socket`, `ErrorCode`, `ErrorString`, and `DataLength`. These are control metadata, not proof that any specific method or event is used by the client.

These are static-analysis leads from a stripped native VB6 binary, not a recovered response contract. They narrow the callback locations but do not explain why the echoed 12-byte payload leaves the client waiting. See [the socket-event trace runbook](../runbooks/2026-11-13-quest-socket-event-trace.md) for the read-only commands used.
