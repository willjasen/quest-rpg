# Diagnose unsupported client message logs

## Objective

Identify which Quest command reaches the server's unsupported-message handler while keeping message payloads out of logs.

## Initial state

- The Docker server prints `Received an unsupported client message (payload omitted).` for any decoded frame that does not match a supported command and session state.
- The handler did not log the command token, so existing logs cannot identify the source.
- Known post-login startup commands and the level 1 encounter request are documented in the [protocol notes](../protocol/protocol-notes.md).

## Actions

- Change the diagnostic to include only the command token before the first colon. Do not log the payload, which can contain credentials or user text.
- Rebuild and recreate the Compose service after updating the checkout: `docker compose up --build -d`.
- Inspect subsequent output with `docker compose logs --since 10m quest-server` and note the unsupported command token. Interpret it against the protocol notes and session state before adding support.

## Verification and limits

- Reviewed the updated handler: it prints the command token only; the payload remains omitted.
- No live Docker service was inspected or changed for this task. Existing log lines cannot be attributed retroactively; the new diagnostic applies after rebuilding and restarting the service.
- A command token identifies the protocol operation but not the omitted payload or why that operation was unsupported.

## Final state

The handler now identifies unsupported command tokens without recording payloads. Rebuild and restart the Compose service for the diagnostic to take effect.
