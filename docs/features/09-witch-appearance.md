# F09: Witch appearance selection

**Status:** Native selection/request/callback identified; solo action absent. [Roadmap](../README.md).

## Existing behavior and evidence

[Service recovery](../../runbooks/2026-12-19-building-services-recovery.md) resolves the Witch view `0x4AC570`, available appearances `0x4ADAE0`, selection event `0x49B920`, success callback `0x4AD890` and exit `0x4AD660`. Selection sends `witchchange:` with a one-based ID. The initial available-array entry is 12; a level-50 branch precedes additional choices. This is not a spell shop.

## Objective and scope

Provide supported appearance choices and apply a confirmed change consistently to world and battle rendering.

## Dependencies and unresolved decisions

- Requires F03 identity, F11's initialized skill state for eligibility, and the appearance-asset subset of F18.
- Recover race/skill gates, page/index mapping, artwork availability, confirmation/rejection and any server-side price. Do not confuse an array/asset index with the wire ID or interpret the level gate as a price.

## Implementation plan

1. Trace all availability predicates and selection/confirmation state, keeping partially recovered choices disabled.
2. Map supported appearance IDs to authorized assets and previews; document missing artwork instead of silently using an unrelated sprite.
3. Implement preview/select/pending/confirmed states and a local solo policy only where recovered or explicitly approved. Do not apply an invented charge.
4. Update both renderers only on a valid committed selection; preserve cancel/return behavior and provide F16's appearance snapshot field.

## Acceptance criteria

- Only supported eligible appearances can be selected.
- Preview and cancellation do not change the current appearance or wallet.
- A committed change updates world and battle artwork once with correct index conversion.
- Missing artwork or unresolved approval/price rules are explicit, not success-shaped fallbacks.
