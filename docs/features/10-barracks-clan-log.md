# F10: Barracks clan-log service

**Status:** Conditional feature; native service identified, solo policy undecided. [Roadmap](../README.md).

## Existing behavior and evidence

[Service recovery](../../runbooks/2026-12-19-building-services-recovery.md) maps Barracks to public `MakeClanLogVisible` at `0x4AE2A0`, which sends `open_clanlog`. The current solo panel states this limitation. No training action or training price has been recovered from this entrance.

## Objective and scope

Represent the actual clan-log service faithfully. Determine whether any meaningful portion is available without a server before proposing solo clan functionality.

## Dependencies and unresolved decisions

- Research has no feature prerequisite. Live clan data/actions require the optional F19 connected track.
- Recover the clan-log response, displayed fields and available actions. Decide whether solo should expose a supported local record, an explicitly approved adaptation, or an unavailable-service explanation. Do not fabricate other players or membership.

## Implementation plan

1. Trace the clan-log view, request/response parser and action handlers, separating confirmed display behavior from server-owned state.
2. Document the solo/server capability boundary and obtain a decision before implementing an offline substitute.
3. Implement only the chosen supported solo behavior; add connected data loading/actions separately when the protocol is established.
4. Handle absent data, denial and return-to-map explicitly. Do not add training, recruitment or other inferred actions without evidence.

## Acceptance criteria

- Barracks never advertises unsupported training as native behavior.
- Clan information has a real documented source; no invented membership or log entries appear.
- Solo remains server-free and clearly explains unavailable server-only functionality.
- Connected requests, if implemented, cannot silently appear successful when rejected.
