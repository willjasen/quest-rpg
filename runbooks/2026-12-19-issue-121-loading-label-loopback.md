# Issue 121 loading-label loopback capture

## Objective

Capture a Beta 4.4.1 encounter through flee and return to the map, then identify the first native receive or outgoing transition that clears `Please wait...game is loading...`.

Related work: [issue #14](https://github.com/willjasen/quest-rpg/issues/14).

## Initial state

- Issue #121 was open and unassigned.
- No Docker container was returned by `docker ps`.
- `lsof -nP -iTCP:16161 -sTCP:ESTABLISHED` returned no established connection.
- Process inspection found no active Quest, Wine, or wineserver process.
- Existing static evidence identifies `corpselist` and unresolved combat tokens, but does not prove which transition controls label visibility.

## Actions

1. Consulted the [Quest decompilation and evidence guide](../docs/quest-decompilation-guide.md).
2. Reviewed the existing [loading-status investigation](2026-11-13-quest-loading-status-investigation.md), [protocol playthrough](2026-11-13-quest-protocol-playthrough.md), and issue #14 evidence boundary.
3. Checked Docker, loopback port 16161, and active process state without starting another Quest app or changing protocol behavior.
4. Assigned issue #121 and recorded the live-capture blocker.

## Verification

- Loopback listener preflight: no established TCP client on port 16161.
- Container preflight: no active Quest server container.
- Active-client preflight: no Quest/Wine process found.
- No capture was created.
- No raw packet, character data, credentials, or executable material was written to the repository.

## Final state

Issue #121 remains blocked by the absence of an authorized live Quest client/session. No protocol response or solo behavior was implemented because the receive contract and label-clearing transition are not established.

Continue by launching or reconnecting exactly one loopback-configured Quest client to the existing local server, then capturing only that client's ephemeral source port. Filter the encounter request, flee action, and map-return exchange before tracing or implementing a response. Record the client SHA-256, source port, capture method, redacted packet summary, and limitations in a private capture location.
