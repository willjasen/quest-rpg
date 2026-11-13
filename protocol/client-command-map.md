# Quest Beta 4.4.1 client command map

This map lists commands observed in the installed client or identified in its parser. It is a working map, not a complete protocol specification. “Observed” means seen on the loopback connection or in a controlled game session; static client strings and parser branches are identified separately. Unknown payload fields and original-server behavior remain unresolved.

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
| Move or remain in the world | `39:<x>:<y>:<field>:<field>` | Player position update, sent more often during movement and periodically while stationary. | Controlled movement and loopback capture correlate changed coordinates with movement. Trailing fields and coordinate units are unresolved. The server omits the payload in logs. |
| Enter an encounter | `95:<level>:<distance>` | Encounter request. | Observed during movement through grass; the local server parses level and distance. The local server checks that the request level matches the saved character level and has a corresponding portrait pool. The request's parsed values are timestamped in the local log; the full payload is not logged. |
| Win a forest fight | `battle_won:<gold-delta>:<hp>:<xp-delta>:<flask-string>:<flask-value>` | Save victory and rewards. | The client builds the report at `0x4DD0DE–0x4DD1A7`. |
| Level up after a win | `lup:<gold-delta>:<hp>:<xp-delta>:<flask-value>:<max-hp-delta>:<def-delta>:<str-delta>:<dex-delta>:<int-delta>:<max-mp-delta>` | Save victory and the five allocated attribute points. | The client sends this after allocation from `0x4CE112–0x4CE2E3`. |
| Update vitals | `24:<hp>`, `35:<mp>` | Save the reported current HP or MP. | The client serializes the corresponding globals. |
| Skill or spell mastery progress | e.g. `79:<delta>`, `56:<delta>`, `63:0.2`, `64:<delta>` | Save rank and usage separately. | The first two are parry and dodge usage. The latter pair are fire mastery rank and usage. |
| Exit the client | `quit` | Observed exit message; exact effect unknown. | Seen when the client exits. Its payload and server-side meaning are unresolved. |
| Send in-game chat | `1:<message>` | Chat message. | Captured after sending chat; local prototype relays it between signed-in test clients. Private-message behavior is unknown. |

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
| `23:<name>:<hp>:<max-hp>:<label>:<variant>...` | Encounter/monster record. | The client takes the first field as the monster name and loads `graphics/monsters/level<character level>/<name>.jpg`. The local server chooses a name from the corresponding archive folder. Original monster selection and battle resolution are unknown. |
| `newuser_success`, `93:<status>` | Registration result. | Observed or identified in the client handlers; see the registration notes and runbook. |

## Logging policy

The local server prefixes every application log line with an ISO-8601 UTC timestamp. It names recognized commands and omits raw payloads. For `95`, only validated `level` and `distance` fields are included because they are needed to explain whether the local encounter path applies. Unmapped commands remain visible by token with their payload omitted.
