# Quest in-game chat relay

## Objective and initial state

Make Quest Beta 4.4.1 chat work with the local server. The server supported registration, sign-in, world startup, and encounters, but treated chat as unsupported. See the [local login](2026-11-13-quest-local-login.md) and [world entry](2026-11-13-quest-world-entry.md) runbooks for the existing client setup.

The client was connected to `127.0.0.1:16161` and signed in as the local character. The chat pane rendered the sender's message locally, but the server sent no chat response.

## Client observation

Captured loopback TCP traffic with:

```sh
dumpcap -i lo0 -f 'tcp port 16161' -a duration:60 -w /tmp/quest-chat-traffic.pcapng
tshark -r /tmp/quest-chat-traffic.pcapng -n -T fields \
  -e frame.number -e ip.src -e tcp.srcport -e ip.dst -e tcp.dstport -e tcp.len -e tcp.payload
```

Inverting the captured payload bytes and removing the `0xA9` frame terminator decoded the client's message to `1:hello again`. The client displayed `<LoopHero> hello again` locally. That proves the send action and local echo, not the server receive path or remote display format.

## Implementation

- Made the local listener handle simultaneous client sessions. SQLite access is shared across worker threads under a lock.
- After successful sign-in, command `1` is treated as a public chat message and relayed as `1:<nickname>:<message>` to other signed-in clients. The sender is excluded because the client already echoes its own message.
- Chat text is bounded to 512 characters, control characters are discarded, and outgoing frames support Windows-1252 text. Message contents are not logged.
- The relay only operates on the existing loopback listener. Private messages and historical server behavior remain unknown.

## Verification and remaining work

- All seven script tests pass. The loopback integration test signs two clients in, sends command `1` from one client, and verifies the framed relay reaches the other client without a duplicate echo to the sender.
- Python compilation and `git diff --check` pass.
- The actual client rendered its local `hello again` echo, but the packet capture was made while the previous server was running. The connected client was not signed out or disconnected to swap that server process. Verify remote display in CrossOver after restarting the local server with this version.
