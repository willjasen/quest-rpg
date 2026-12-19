# Native web client base sync

## Objective and initial state

Resolve PR #10's conflicts with `main` without implementing new features, changing gameplay or resuming Rust/WASM. The feature head was `3a42e2c`; the fetched base was `477db13`. GitHub reported no checks on the feature head, so required-check readiness was unknown.

Read the [worktree workflow](2026-11-13-codex-worktree-pr-workflow.md) and [feature issue tracking](2026-12-19-feature-issue-tracking.md). Three tracked paused edits and the untracked engine/build scaffold already existed and must remain outside this maintenance commit.

## Actions and problems

Preview the merge before changing the index:

```sh
git status --short --branch
git fetch origin main
git merge-tree --write-tree HEAD origin/main
```

Only `.gitignore`, `README.md`, `scripts/README.md` and `runbooks/README.md` conflicted. Save the existing tracked patch privately, preserve only its three paths with a named stash, and merge the fetched base:

```sh
git stash push -m 'Preserve paused work during base sync' -- \
  .gitignore scripts/package_quest_web.py scripts/quest_web_gateway.py
git merge --no-commit --no-ff origin/main
```

Keep both branches' ignore entries, roadmap/research links, browser tools and runbook entries. Use the base's updated registration-server description alongside the feature's gateway and static packaging descriptions. Automatic merges retain the base's protocol/persistence changes and the feature's native-recovery/solo documentation. Clarify that the browser host and Wayback snapshot cannot share port 8080 simultaneously; do not start, stop or reconfigure either service.

Stage the resolved merge first. Restore the private packaging/gateway patch and paused ignore entries only to the working tree, then verify they are excluded from the staged merge. Leave untracked scaffolding untouched.

## Verification and final state

`python3 -m unittest discover -s scripts/tests` passed all 10 existing tests. All 104 relative links in the resolved documents and new runbook resolve. Whitespace checks pass, no unmerged index entries remain, and `web/app.js` is unchanged. `node --check web/app.js` could not run because Node is not installed; no JavaScript was changed by this merge.

The paused packaging/gateway edits and ignore entries are restored only to the working tree and excluded from the merge commit; the untracked Rust/build scaffold remains untouched. Keep the private patch and named stash as recovery backups. Commit the resolved base merge and push to the existing feature branch without force. No review feedback or CI failure has been identified; required-check reporting and review approval remain GitHub-side readiness questions, not authorization to merge the PR.
