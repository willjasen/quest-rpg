# F05: Combat scheduling and turn ownership

**Status:** Recovered initiative and enemy tie priority; browser solo combat now uses a cancelable logical gauge scheduler, with unresolved native thresholds and elapsed pacing. [Roadmap](../README.md).

## Existing behavior and evidence

[Enemy-turn recovery](../../runbooks/2026-12-19-quest-enemy-turn-recovery.md) identifies gauge setup `0x4D8250`, scheduler `0x4DD420`, enemy tie priority and counter-based increment suppression. Requested Sleep delay defaults to 2ms; this does not establish elapsed pacing. Solo now uses a cancelable logical gauge scheduler, but native thresholds and elapsed pacing remain unresolved.

## Objective and scope

Replace fixed alternation with a nonblocking browser state machine representing the recovered gauge and action lifecycle.

## Dependencies and unresolved decisions

- Requires F03 actor initialization and F04 arithmetic/RNG contracts; F14 later supplies named effects.
- Recover gauge control thresholds, timer initialization, action reset points and remaining input/timer callbacks before claiming native scheduling parity.

## Implementation plan

1. Trace gauge thresholds and every writer/reset/dispatch callback; specify ordering independently of wall-clock presentation.
2. Implement one authoritative combat phase/gauge state and cancelable scheduling. Never port the native UI-pumping/Sleep loop as a browser busy loop.
3. Integrate player/enemy actions, flee failure and effect tick hooks; preserve enemy priority when both become ready.
4. Handle dialog dismissal, tab suspension, defeat and battle exit without stale callbacks or duplicated turns. Document any presentation-delay adaptation.

## Acceptance criteria

- At most one actor owns a turn; repeated inputs cannot create extra actions.
- Gauge readiness, resets and tie precedence follow the documented order.
- Suspended/resumed tabs and canceled battles cannot execute orphaned turns.
- Logical scheduling is distinguished from native elapsed timing and browser animation.
