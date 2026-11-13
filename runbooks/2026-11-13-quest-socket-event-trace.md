# Quest socket-event trace

## Objective

Narrow the installed Quest client’s connection and receive-data callbacks without modifying the client, CrossOver bottle, or network protocol.

## Initial state

- The local probe has captured the same 12-byte TCP request on two launches; echoing it delivered data but did not advance the client.
- The installed Beta 4.4.1 `client.exe` and matching `CSWSK32.OCX` are available in the existing CrossOver bottle, outside the repository.
- The client is a stripped 32-bit VB6 native executable; no source or debug symbols are in the repository.

## Actions

- Inspected the client and OCX read-only with `file`, `shasum -a 256`, and `objdump`.
- Extracted ASCII and UTF-16 strings from the client and OCX, then disassembled the client routines referencing the server-status messages.
- Confirmed the installed OCX hash matches the archived control documented in the registration runbook.

Useful read-only commands, with `CLIENT` and `OCX` set to the paths inside the active bottle:

```sh
file "$CLIENT" "$OCX"
shasum -a 256 "$CLIENT" "$OCX"
objdump -x "$CLIENT"
objdump -d -Mintel --start-address=0x4e1fb0 --stop-address=0x4e20c3 "$CLIENT"
objdump -d -Mintel --start-address=0x4e20d0 --stop-address=0x4e2800 "$CLIENT"
objdump -d -Mintel --start-address=0x4e3a60 --stop-address=0x4e3c18 "$CLIENT"
```

## Findings and limits

- RVA `0xE1FB0` sets the UI status `Quest <server found. checking if your version is acceptable...`; its zero-argument signature is consistent with the SocketWrench connect event.
- RVA `0xE20D0` handles Variant/array-shaped data and loops over it; it is a strong candidate for the data-arrival callback, but its event name and parser path are unconfirmed.
- RVA `0xE3A60` selects the offline or lost-connection message based on internal state, then calls a method on a control object; its three-argument signature is consistent with a SocketWrench error event, but the method's meaning is unresolved.
- The OCX contains metadata strings for `Connect`, `RecvData`, `SendData`, `Disconnect`, `Connected`, `State`, and event fields such as `DataLength`; this does not prove which members the client invokes.
- No tests were run. No executable code, bottle settings, or client/server traffic were changed.

The valid initial response and exact SocketWrench event mapping remain unknown. Continue with event-interface mapping and static tracing into `modSocketParser` and `encryption`; keep packet experiments loopback-only and do not send guessed replies.
