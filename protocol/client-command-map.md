# Quest Beta 4.4.1 client command map

This map lists commands observed in the installed client or identified in its parser. It is a working map, not a complete protocol specification. “Observed” means seen on the loopback connection or in a controlled game session; static client strings and parser branches are identified separately. Unknown payload fields and original-server behavior remain unresolved.

See the [static control trace](client-controls.md) for default battle keys, native call sites, and the distinction between actions and their resulting packets.

## Client to server

| Client action or state | Command | Current mapping | Evidence and limits |
| --- | --- | --- | --- |
| Version check on connect | `90:<release-token>` | Version request; the 4.4.1 token is `@%441=!*`. | Captured from the installed client. The punctuation's meaning is unknown. |
| Choose a race in registration | `125:<race>` | Race preview request. | Observed in client code and answered by the local prototype; returned stats are placeholders. |
| Submit registration | `29:<nickname>:<email>:<gender>:<race>` | New-character registration. | Observed in the local registration flow; the local prototype stores a character and returns `newuser_success`. |
| Sign in | `88:<nickname>:<password>:<computer-name>` | Login request. | Captured and verified against the local database. Auto-login may omit the computer name. |
| Open world after login | `otbag`, `lbp`, `load_motd`, `getweather` | Requests character bag data, backpack data, the message of the day, and weather. | Observed in the post-login sequence. The local prototype replies with placeholder character/inventory/weather data. |
| Open world after login | `lc` | Probable clan-list request. | Client sends `lc`; the parser has a `clanlist` response handler that fills the clan list. Pairing and payload format are not recovered. |
| Load a map | `corpselist` | Corpse-list request. | Sent during map loading; a matching response handler renders corpses. List format and corpse interactions are unknown. |
| Move or remain in the world | `39:<x>:<y>:<activity-state>:<map-id>` | Player position update, sent more often during movement and periodically while stationary. | Controlled movement and loopback capture correlate changed coordinates with movement. Static code identifies the trailing state and map ID; the full state enumeration and coordinate units remain unresolved. The server omits the payload in logs. |
| Enter an encounter | `95:<level>:<distance>` | Encounter request. | Observed during movement through grass; the local server parses level and distance. A recent request was outside the local level 1 scope, so it received no encounter response. The request's parsed values are timestamped in the local log; the full payload is not logged. |
| Resolve a forest battle turn | `126:hand`, `126:armor` | Hand and armor updates from shared turn routines. | Exact literals recovered statically; the server-side effect is unknown. |
| Gain combat skill progress | `79:<delta>`, `56:<delta>` | Parry and dodge progress respectively. | Static skill update branches send the delta added to the local accumulator. |
| Successfully flee forest battle | `set_stats_run_battle:<hp>:<flask-string>:<flask-value>` | Reports HP and flask state on successful escape. | Static trace; exact flask encoding and server response remain unknown. |
| Send private chat | `2:<recipient>:<message>` | Outbound `/msg` path. | Static trace; original receive and routing behavior unverified. |
| Exit the client | `quit` | Exit notification. | Seen when the client exits; the confirmation handler sends a bare token. Server-side handling remains unknown. |
| Send in-game chat | `1:<message>` | Chat message. | Captured after sending chat; local prototype relays it between signed-in test clients. Private chat uses a separate command. |

The request/reply pairings and remaining startup details are expanded in [protocol notes](protocol-notes.md). The dated [playthrough runbook](../runbooks/2026-11-13-quest-protocol-playthrough.md) records the controlled movement trace and deployment history.

## Server to client

| Message | Current mapping | Evidence and limits |
| --- | --- | --- |
| `91:1` | Accept version. | Reply bytes and the client's acceptance title were verified on loopback. |
| `correct_login` / `incorrect_login` | Login result. | Both paths are handled by the client; local sign-in success was observed. |
| `86:<race>:<gender>:...` | Character summary used during world entry. | Local prototype sends a placeholder record; original-server values are not established. |
| `spritenum:<index>` | Player sprite index. | Index 1 renders the local placeholder character sprite. |
| `travelbag:<fields>` | Character statistics and equipment record. | Parsed by the client; local values are placeholders. |
| `load_backpack:<fields>` | Inventory contents. | Local prototype sends an empty backpack record. |
| `load_motd:<message>` | Message-of-the-day panel. | Opens the world form; the player clicks the blue panel to dismiss it. |
| `rain:<value>`, `snow:<value>`, `night:<value>` | Weather flags. | These values are sent by the local prototype; historical semantics have not been independently recovered. |
| `23:<name>:<hp>:<max-hp>:<label>:<variant>...` | Encounter/monster record. | Client rendering path was inspected. The local prototype sends one fixed level 1 Slime only when the `95` request passes its local level 1 check. Original monster selection and battle resolution are unknown. |
| `newuser_success`, `93:<status>` | Registration result. | Observed or identified in the client handlers; see the registration notes and runbook. |

## Logging policy

The local server prefixes every application log line with an ISO-8601 UTC timestamp. It names recognized commands and omits raw payloads. For `95`, only validated `level` and `distance` fields are included because they are needed to explain whether the local level 1 encounter path applies. Unmapped commands remain visible by token with their payload omitted.
