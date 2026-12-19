# F08: The Mines and mining actions

**Status:** Entrance identified; mining gameplay absent. [Roadmap](../README.md).

## Existing behavior and evidence

[Service recovery](../../runbooks/2026-12-19-building-services-recovery.md) resolves wrapper `0x4AC560 -> 0x4E5110`. The module sets up The Mines and calls `0x4E56F0` and `0x4E4430`; the wrapper is not a no-op. The separate named `show_Mining` helper is not by itself a mining reward specification.

## Objective and scope

Implement the supported mining scene, selection/action lifecycle and resource outcomes, rather than treating entrance entry as an automatic reward.

## Dependencies and unresolved decisions

- Requires F06 resource inventory and relevant F04 numeric/RNG behavior.
- Recover scene initialization, selectable targets/tools, timing/cancellation, outcomes and any resource/skill/cost rules. The current evidence does not establish a mining reward formula.

## Implementation plan

1. Trace the mining module's initialization and action handlers; distinguish scene controls from skill-display helpers.
2. Specify the supported target state, action eligibility, duration, cancellation and outcome source with evidence.
3. Implement a cancelable mining state machine and view, preserving entrance/return guards from F02 where needed.
4. Apply resource/skill/gold effects only after a valid completed action; integrate F06 and the relevant F11 callbacks. Document unsupported outcomes or approved adaptations.

## Acceptance criteria

- Entering The Mines alone changes no resources, gold or skills.
- Only valid targets/tools can start an action; duplicate input cannot create parallel rewards.
- Exit/cancellation cannot leave an orphaned action or silently credit loot.
- Completed outcomes and random consumption match the documented supported rules.
