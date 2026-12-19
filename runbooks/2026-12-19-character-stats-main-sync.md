# Character stats main sync

## Objective and initial state

Merge the latest `origin/main` into the character-stats branch for PR #183. The worktree was clean at `2d63c7a` and matched its remote. The fetched main was `f4acb24`; see the [character stats layout](2026-12-19-character-stats-layout.md) and [Playwright failure fix](2026-12-19-fix-recent-playwright-failures.md) runbooks.

## Actions

- Fetched both branches and previewed the merge with `git merge-tree --write-tree HEAD origin/main`.
- Merged `origin/main` with `git merge --no-ff --no-commit origin/main`. Git merged the runbook index and browser tests automatically; no conflicts required resolution.
- Preserved the character-stats changes and the incoming save and missing-portrait browser assertions.

## Verification and final state

The staged merge was reviewed and `git diff --cached --check` passed. No tests were run for this sync. Commit and push the merge to the existing PR branch; keep the PR open.

## Remaining work

None.
