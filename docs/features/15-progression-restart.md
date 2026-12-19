# F15: Progression, defeat and restart lifecycle

**Status:** Recovered normal-value subset implemented; full lifecycle incomplete. [Roadmap](../README.md).

## Existing behavior and evidence

[Solo rules](../../runbooks/2026-12-19-solo-recovered-rules.md) already apply rewards, the second reward use in the level comparison, a single level increase, five-point capped allocation, defeat penalties and Leave Area HP/MP restoration. [Restart recovery](../../runbooks/2026-12-19-quest-restart-recovery.md) distinguishes reset/exit branches, descriptor erasure and unresolved form callbacks. Do not reimplement the completed subset as missing work.

## Objective and scope

Complete state transitions and reset/error behavior around victory, allocation, defeat and map restoration while preserving recovered quirks.

## Dependencies and unresolved decisions

- Requires F02's map/exit contract, F05 combat boundaries and relevant F04 arithmetic.
- Recover remaining form callbacks, choice timing, allocation error/reset semantics and alternate exit states. Treat connected report acknowledgments in F19, not as a solo save mechanism.

## Implementation plan

1. Trace the missing branches and writers after existing reward/allocation/defeat handlers; specify state transitions and completion boundaries.
2. Extend browser lifecycle states without duplicating reward/stat application, normalizing the native level-check quirk or healing during maximum-stat allocation.
3. Apply recovered restart coordinates/map callbacks and reset only the documented fields. Define a visible browser adaptation for native program termination rather than attempting to kill a page silently.
4. Expose stable idle/snapshot boundaries to F16 and future F17; document unsupported alternate states and pending server-specific behavior.

## Acceptance criteria

- Rewards and allocations apply once, and repeated dismissal/submission cannot bypass pending work.
- Defeat penalties occur at the documented point; HP/MP restoration follows Leave Area, not damage or allocation.
- Restart returns through a validated map/position path and cancels stale combat/input.
- Native exit branches, browser adaptations and connected acknowledgments remain distinct.
