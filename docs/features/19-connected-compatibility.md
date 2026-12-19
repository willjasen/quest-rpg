# F19: Connected-mode gameplay compatibility

**Status:** Optional separate track; not a prerequisite for solo. [Roadmap](../README.md).

## Existing behavior and evidence

The [native web prototype](../../runbooks/2026-11-13-native-web-client.md) and [project README](../../README.md) provide loopback registration, sign-in and chat. Connected battles retain provisional fixed damage. Socket event mapping, authoritative world/combat data and complete gameplay report acceptance remain unresolved. Separate upstream progression work has not been merged into this branch.

## Objective and scope

Implement supported connected gameplay through verified local protocol/state adapters, preserving server authority and strict separation from solo.

## Dependencies and unresolved decisions

- Protocol research can proceed independently. Integrations need the relevant F03/F05/F06/F15 contracts, not F16 browser saves.
- Recover framing/messages, callback ordering, authoritative mutations, rejection and synchronization. Public/remote deployment is a separate project, not part of this plan.

## Implementation plan

1. Document verified protocol messages and unresolved event mappings with evidence limits; do not send new probe responses or execute the original client without authorization.
2. Define adapters for world, encounters, inventory/services and progression, identifying which side owns each mutation.
3. Replace only the supported connected placeholders and require explicit confirmation/rejection handling where the protocol provides it.
4. Handle disconnect/reconnect, duplicate/stale messages and pending actions without importing solo state or double-crediting server rewards. Preserve loopback-only gateway behavior.

## Acceptance criteria

- Solo never opens a protocol connection; connected mode never treats solo saves as authoritative characters.
- Server-owned outcomes are not overwritten by local rewards or service mutations.
- Failed/disconnected requests produce visible pending/error states rather than fabricated success.
- No remote exposure, forced history rewrite or automatic merge of separate upstream work is introduced.
