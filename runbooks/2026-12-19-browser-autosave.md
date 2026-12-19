# Browser solo autosave

## Objective and initial state

Address [issue #128](https://github.com/willjasen/quest-rpg/issues/128) and
[issue #32](https://github.com/willjasen/quest-rpg/issues/32) by preserving
the current browser solo game across refreshes. The existing game kept its state
only in memory. Browser persistence is a provisional port feature, not a native
Quest save format; see [solo rules](2026-12-19-solo-recovered-rules.md) and
[F16](../docs/features/16-solo-save-load.md).

## Actions

- Add a versioned browser-local autosave and restore supported character, position
  and battle state, including pending turns and partial allocation, without a Quest server.
- Keep unavailable, malformed and incompatible saves visible rather than silently
  overwriting them. A detected competing tab disables saves in the stale tab.
- Use a single `localStorage` record and synchronous writes at completed movement,
  battle transitions and allocation changes. A movement in animation resumes from
  the last completed tile. A location panel returns to its entrance on the map.

## Verification and remaining work

- The Playwright solo movement suite runs against synthetic assets using
  `python -m unittest web.tests.test_movement_playwright.SoloMovementTests`.
  Initial failures exposed a misplaced startup block; after correction all 20 tests
  passed, including reload, pending turn, allocation, corruption, failed storage,
  failed map loading and competing-tab cases.
- Browser storage is device- and origin-specific and can be cleared or denied.
  There is no export, reset, migration, cross-device backup or atomic multi-tab
  lock; competing writes are detected on a best-effort basis. Explicit slot and
  reset controls and future schema migrations remain in F16.
