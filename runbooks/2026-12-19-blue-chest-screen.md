# Provisional blue chest screen

## Objective and initial state

Issue #268 reports that walking onto the pictured blue chest does not open a
screen. The worktree was clean. The user requested no decompilation. Earlier
[#99 research](2026-12-19-issue-99-tile-region-branch.md) found that native
region 4 disables the chest control for tiles 23/33; it does not establish
storage or a bank identity.

## Investigation and implementation

- Compared the user's screenshot with the bundled `llirrem.qmp` and
  `standard2.bmp` by sampling and matching tiles. The best map viewport matched
  181 of 203 sampled cells and placed the character at (101, 91), tile 23.
  The screenshot and art identify the pictured object, not its native role.
- Added an automatic, informational chest screen only at that coordinate and
  tile, reusing the existing solo location transition and return controls.
  This is a provisional solo adaptation that differs from the existing region-4
  finding. Other 23/33 tiles remain unchanged.
- No storage, item contents, gold transactions, native client execution,
  decompilation or network behavior was added.

## Verification

Focused Playwright coverage exercises the real bundled map, movement and
return, input clearing, reload, reopening and unchanged character stats, as
well as the other region-4 tiles and a mismatched tile at the target position.
The browser dependencies were installed in a session-local Python environment
after the system Python lacked Playwright.

- `python -m unittest discover -s web/tests -p test_movement_playwright.py -k chest`:
  three passed.
- `python -m unittest discover -s web/tests -p test_movement_playwright.py -k entrance`:
  one passed.
- `git diff --check`: passed.

## Final state and remaining work

The pictured chest opens a dismissible solo notice; its exact native identity
and trigger remain unconfirmed. Storage operations and persistence remain
separately tracked in #97.
