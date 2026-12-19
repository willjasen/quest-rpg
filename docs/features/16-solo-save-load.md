# F16: Versioned solo save/load

**Status:** Browser-local autosave, automatic resume and confirmed reset are implemented for the current solo state; multiple slots and schema migrations remain open. [Roadmap](../README.md).

## Existing behavior and evidence

[Solo rules](../../runbooks/2026-12-19-solo-recovered-rules.md) define the supported character. [Restart recovery](../../runbooks/2026-12-19-quest-restart-recovery.md) does not establish a native local-save implementation. Browser saving is a new port capability, not a recovered legacy wire/database format.

## Objective and scope

Persist supported solo progress locally, resume it automatically on startup, and provide safe reset behavior for corrupt or older records.

## Dependencies and unresolved decisions

- Requires F03 schema and F15's stable snapshot boundary; add F06/F11 adapters as those fields become supported. Do not wait for every feature before saving a bounded stable subset.
- The version 1 autosave uses localStorage for one browser-local slot, including committed movement, battle turns and partial allocations. Browser storage can be cleared or denied, and is not cross-device backup.
- Explicit slots, reset, migrations and stronger multi-tab coordination remain future work. A detected competing write stops autosaving in the stale tab.

## Implementation plan

1. Specify a versioned schema for supported identity, location, stats, XP/gold, allocation and optional inventory/skills/appearance/RNG fields.
2. Add validation and explicit migrations; reject unsupported or corrupt records with a visible error, preserving the original data.
3. Implement atomic saves at the chosen stable boundary, automatic startup restoration and deliberate reset controls. Never store credentials or import a live Quest character database implicitly.
4. Handle storage denial/quota errors and multiple-tab conflicts; distinguish unsaved changes from committed progress. Make any export/import optional and explicit.

## Acceptance criteria

- Reloading the page automatically restores the saved state; no manual load control is exposed.
- Reload restores the documented supported state without requiring a game backend.
- Save failure is visible and never destroys the last valid save.
- Corrupt/newer schemas do not silently load as a new successful character.
- Loading cannot replay rewards, transactions or actions; reset requires a deliberate user action.
