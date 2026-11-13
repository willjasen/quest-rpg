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
- The archived 2006 download page advertises a debug client, but the original link is dead. The installed 4.4.1 binary is a GUI PE32 app; narrow printable-string inspection found no useful debug switch or log path. Archive CDX lookup timed out, so availability of a preserved debug binary remains unresolved.
- Next, recover the debug download URL from the archived HTML/source or locate another archived release, then establish a reliable client restart through CrossOver before retrying capture. Do not infer protocol from port 161 or strings alone.
