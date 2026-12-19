# Autosave branch main sync

## Objective and initial state

Merge the latest `origin/main` into the autosave branch for PR #132. The
worktree was clean, the feature branch matched its remote at `40d7d85`, and
the fetched base was `0972c67`.

## Actions

- Previewed with `git merge-tree --write-tree HEAD origin/main` and merged
  with `git merge --no-commit --no-ff origin/main`.
- Kept the base's empty landing-page status and the autosave status element.
  Preserved the base's `Quester` default, removed heading and centered layout.
- Clear the test save before measuring the landing page, since autosave otherwise
  resumes the game on reload.

## Verification and final state

- The merged solo Playwright suite passed all 21 cases after the first merge.
- The base advanced during validation; the second merge incorporates the forum
  button and preserves the landing-page layout check with an empty save.
- The combined browser suite initially lacked the declared web dependencies;
  after installing `requirements-web.txt` into the private Playwright environment,
  all 23 game, gateway-forum and static-forum tests passed.
- A third merge incorporated base `d20cb3b` and its narrower landing panel.
  Its initial layout test failed because autosave resumed gameplay; clearing the
  test save before measuring the landing page fixed the setup. All 24 game,
  gateway-forum and static-forum Playwright tests then passed.
- A fourth merge incorporated the subsequent horizontal-centering fix at
  `cb2d35f`; all 24 browser tests passed again.
- A fifth merge incorporated header alignment at `bc2cc43`; its landing-page
  test likewise starts without an autosave before measuring and starting play.
  All 25 browser tests passed.
