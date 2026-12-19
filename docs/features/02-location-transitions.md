# F02: Entrances, interiors and exits

**Status:** Entrance catalog and browser panel transitions implemented; native interiors and exit behavior incomplete. [Roadmap](../README.md).

## Existing behavior and evidence

[Building entry](../../runbooks/2026-12-19-building-entry-recovery.md) identifies Mining 249, Armory 119/120/143, Witch 329 and Barracks 330. Tiles 23/33 expose an entrance action with unresolved destinations. [Service recovery](../../runbooks/2026-12-19-building-services-recovery.md) shows that named buildings open distinct service views; not every building requires an interior map.

## Objective and scope

Implement the native destination and return lifecycle for each verified entrance. Load an interior only where native behavior and an authorized asset establish one.

The browser currently implements explicit `idle`, `entering`, `open` and `exiting` panel states. Armory, Mining, Witch and Barracks are cataloged by verified native handler, while tiles 23/33 remain unresolved. Held/queued movement is cleared before entry, movement and encounter entry are guarded while open, and return preserves the browser entrance position rather than claiming native raw-coordinate conversion.

## Dependencies and unresolved decisions

- Requires F01's coordinate/map contract and destination-specific assets from F18 where applicable.
- Recover tile triggers `0x4B7480`, location state `0x4C1740`, exit `0x4B31E0` and remaining map callbacks. Do not assume 23/33 lead to Piggy's Pub.

## Implementation plan

1. Catalog each entrance condition, destination type, map restriction, entry position and exit rule with evidence.
2. Introduce explicit transition states that clear held/queued input and prevent battle or duplicate-entry races; preserve existing modal guards.
3. Load only verified maps/assets and retain the return context. Service views delegate to F07-F10 rather than simulating fictional interiors.
4. Convert native exit coordinates using F01; restore documented world/UI settings on return and route unresolved entrances to an honest unsupported message.

## Acceptance criteria

- Every enabled entrance reaches its documented service or interior and returns through a defined path.
- No movement or encounter can run during a pending transition.
- Return coordinates follow recovered behavior; current entrance-position preservation is not mislabeled native parity.
- Unsupported destinations cannot silently succeed, charge gold or alter character state.
