# Local Quest server prototype

## Objective

Work toward a simple local server for the installed Quest Beta 4.4.1 client, starting with a loopback-only capture of its first packets. Do not contact the configured historical host or expose a listener on the network.

## Initial state

- The client runs in `/Users/willjasen/.binds/sync/AppData/CrossOver/Bottles/Quest RPG` and reports the game server offline.
- Its `config.ini` points at `depression.homeip.net:161`; auto-login username and password are empty.
- The local client binary embeds the same hostname and port. Port 161 is an SNMP registration, but Quest transport remains unknown.
- User requested a local implementation on a port other than 161; choose `127.0.0.1:16161`.

## Actions

- Added `scripts/quest_local_server_probe.py`: dry-run by default, loopback-only TCP and UDP packet capture when explicitly started with `--listen`, and no protocol replies.
- Preserve the original bottle `config.ini` to a sibling backup before changing only `qms_server` and `qms_port` to `127.0.0.1` and `16161`.
- Start the probe before restarting Quest. Capture and inspect the first client packet without entering account credentials.

## Verification and limits

- Run the script's `--help` and dry-run modes; confirm these do not open listeners. Verify `--listen` binds only to loopback and reports TCP/UDP payloads in hex.
- Restart the client and record which transport sends data and the exact first packet. This probe intentionally sends no replies, so it cannot yet authenticate or enter the game.
- The first server response and application protocol remain unknown until packet capture and VB6 static analysis establish them.

## Recovery

Restore the saved `config.ini` backup to return the client to its previous `depression.homeip.net:161` endpoint. Stop the probe with Ctrl+C; it does not persist data or alter the bottle.

## Follow-up: initial launch capture

- The first listener run exposed and fixed a probe selector metadata unpacking bug. The follow-up listener then ran for 120 seconds with no captured payloads.
- CrossOver's app launcher remained at a busy progress screen and the client process had no TCP/UDP socket. It did not reach the Quest UI during this attempt, so it is not evidence that the modified endpoint is ignored.
- A direct Wine launch against the bottle path also remained in the launcher state; the bottle is outside CrossOver's default paths but was passed by absolute path. The listener saw no packets during a second 45-second capture.
- The archived 2006 and 2007 download pages advertise `clientdbg.zip`. Wayback CDX confirms both captures of this exact URL are HTTP 404 HTML, so no archived debug ZIP is available at those timestamps.
- A repeatable CrossOver command launch with Winsock tracing reached `connect(127.0.0.1:16161)` over TCP. The first client instance connected from ephemeral port 60306 and sent a 12-byte payload: `c6 cf c5 bf da cb cb ce c2 de d5 56`. After stopping that one client, starting the listener, and launching exactly one replacement instance, it connected from ephemeral port 60717 and sent the identical 12-byte payload. The probe sends no reply; the client keeps the connection open waiting for the server. This confirms the observed initial request is stable across these two launches. This is opaque binary data and appears encoded/encrypted; framing and algorithm remain unknown.
- The installed 4.4.1 and recovered 4.3.0 standard clients contain the same network strings and SocketWrench references. Both also contain a `Quest Free RPG On-line Debug Error` message string, but neither exposes a useful debug switch through simple printable-string inspection.
- The client permits only one running instance; each repeat capture stopped the old process and verified it was gone before starting exactly one replacement.
- Next, trace the client's VB6 SocketWrench event handlers and parser/encryption routines to identify the first response contract. Do not infer the protocol from port 161 or strings alone.

## Experimental response probe

To test whether the client advances after any structurally similar response, `quest_local_server_probe.py` now accepts an explicit `--reply-hex` TCP payload. The default remains capture-only. This mode is exploratory; an echoed request is not considered a protocol implementation. The echo experiment below checked whether the client sent another message, closed, or remained waiting.

- Tested the opt-in experimental `--reply-hex` mode by echoing the client’s stable 12-byte request. CrossOver’s Winsock trace showed a receive, while `lsof` showed both endpoints remained `ESTABLISHED`. The client sent no second request during the observation window. Echo is therefore only a transport test and is not a valid handshake response.
- The Quest client enforces a single instance. Each controlled retry stopped that instance first, verified it exited, started the listener, then launched one replacement.
