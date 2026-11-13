# Quest protocol playthrough and command tracing

## Objective

Correlate LoopHero's loopback messages with player movement and the Beta 4.4.1 client's static receive handlers. Record command meanings with explicit evidence limits and avoid guessing server responses.

## Initial state

- The active Quest Beta 4.4.1 bottle already points at `127.0.0.1:16161`.
- OrbStack's `quest-server` was running the local prototype; LoopHero exists in its mounted SQLite database.
- The protocol notes already document `otbag`, `lbp`, `load_motd`, `getweather`, and the earlier login request sequence. See [local login](2026-11-13-quest-local-login.md), [world entry](2026-11-13-quest-world-entry.md), and [socket event trace](2026-11-13-quest-socket-event-trace.md).

## Actions and findings

- Inspected the installed client read-only with `objdump`, UTF-16 string extraction, and narrow loopback packet captures. Captures were written to `/tmp`, decoded locally, and removed after extracting the relevant frames.
- A repeated outbound frame decoded as `39:-2890:-2922:0:1`. It appeared about every 10.5 seconds. In the next movement window, the first two fields changed to `-2882:-2907`; repeated frames with those values stayed unchanged while the character was stationary. This establishes periodic position-bearing updates; the exact coordinate system and the meanings of `0:1` remain unresolved.
- Controlled keyboard movement south from LoopHero's current location produced `39` updates every 0.40–0.56 seconds, with X fixed at `-2918` and Y progressing from `-3050` to `-3214`. The UI's distance-from-town value increased from 29 to 180. This confirms command `39` is emitted in response to movement and carries changing map coordinates; standing still produced only the slower ~10.5-second heartbeat. The controls were issued through the Quest app and traffic capture was filtered to its loopback source port.
- Login code sends `lc` between `otbag` and `lbp`. The receive parser has a `clanlist` branch that clears and populates the `lstClans` control. This strongly suggests `lc` requests clan names, but the precise request/response pairing and clan-list payload format are not established.
- The client sends `corpselist` while loading the map. Its receive parser handles a `corpselist` response and calls the corpse rendering routine; it also has `addcorpse` and `delcorpse` handlers. The client contains `corpse.bmp` and `corpsemask.bmp`. The corpse-list/update family is established, but the record schema and loot exchange remain unknown.
- The screenshot/log shows `quit` after the repeated `39` updates when the client exits. It is likely an exit notification; its payload and server-side effect were not recovered.
- During the restarted live session, the OrbStack logs also showed unsupported tokens `126`, `79`, `56`, and `set_stats_run_battle` around a local level 1 encounter. They are recorded as observed only; no command meanings are assigned until correlated with controlled UI actions and client code.
- No guessed reply or protocol behavior was added to the local server.

## Useful commands

Use an existing local client connection and identify its ephemeral source port before capturing. Filter to that one connection to avoid capturing unrelated local sign-in traffic:

```sh
lsof -nP -iTCP:16161 -sTCP:ESTABLISHED
dumpcap -i lo0 -f 'tcp src port CLIENT_PORT and dst port 16161' -a duration:30 -w /tmp/quest-client.pcapng
tshark -r /tmp/quest-client.pcapng -n -T fields -e frame.time_relative -e tcp.payload
```

Decode the client's byte-inverted frame locally, removing the inverted `0xA9` terminator. Keep captures outside the repository and remove them when the needed frames have been extracted. Do not send guessed replies during a protocol trace.

Static inspection examples:

```sh
objdump -d -Mintel --start-address=0x46d908 --stop-address=0x46d9c0 "$CLIENT"
objdump -d -Mintel --start-address=0x471928 --stop-address=0x471a20 "$CLIENT"
objdump -d -Mintel --start-address=0x47653c --stop-address=0x476740 "$CLIENT"
```

## Verification and limits

- Verified the local client process connected to the OrbStack server over loopback and the server logged the same unsupported requests shown in the user's screenshot.
- The controlled capture correlated movement with changed fields in command `39`; it did not establish the trailing fields' semantics or original-server behavior.
- The clan-list pairing is a static-analysis inference. The `corpselist` UI path is directly present in the client, but the server record format is still unknown.
- After the user's earlier app restart, Quest reconnected as LoopHero and reached the map. The later container recreation ended that live connection, as noted below. No reply behavior or database changes were introduced by the protocol investigation.
- The accessibility tree exposed only the game window, but the app accepted arrow-key input. A click into the rendered map was unavailable, so movement was driven by repeated Down key presses.
- Rebuilt `quest-rpg-docker-quest-server:latest` from this worktree and recreated only `quest-server` through the existing Compose project, explicitly preserving its UID/GID and `/Users/willjasen/Library/Application Support/Quest RPG Local` database mount. `docker inspect` confirmed the container is running on `127.0.0.1:16161` with the same mount and command.
- The server recognizes command `39` as a position update and logs that name without interpreting its payload or replying. Other unknown tokens are logged by name with payloads omitted.
- Confirmed the server's startup lines begin with ISO-8601 UTC timestamps via `docker logs quest-server`; both emitted application lines matched the UTC prefix. Rebuilt and recreated the service again after adding command `39` to the known-command path.
- Recreating the container closed LoopHero's existing TCP session. The client window still displays its last map state, but it is no longer connected; sign in again to resume live command correlation. No database rows were changed.

## Final state and remaining work

The protocol notes now identify movement-driven position updates, the corpse command family, and a likely clan-list request. The local server is deployed with timestamped logs that expose command tokens without payloads. Next, reconnect LoopHero and correlate controlled battle actions with the observed `126`, `79`, `56`, and `set_stats_run_battle` tokens; then trace `addcorpse`, `delcorpse`, and the clan-list record parser before implementing any server responses.
