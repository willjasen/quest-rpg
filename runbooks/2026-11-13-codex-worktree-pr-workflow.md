# Codex worktree and pull request workflow

## Objective and initial state

Update repository instructions so Codex handles code changes in an isolated local worktree and feature branch, then opens a reviewable pull request. The task worktree was clean before editing; its `AGENTS.md` had preservation guidance but no end-to-end Codex pull request workflow.

## Actions

- Added instructions to use a task-specific branch and worktree based on the default branch, preserve unrelated changes, commit only task-owned files, and open a pull request against the default branch.
- Clarified that pushes must use an existing configured remote and all outgoing commits must belong to the task. The pull request stays open for review; merging and force-pushing remain disallowed unless explicitly requested.
- Added this entry to `runbooks/README.md`.

## Verification and final state

- Reviewed the changed instructions and runbook index with `git diff`.
- No tests were run; this task changes documentation only.
- The changes are in the isolated task worktree. The separate main checkout was not modified.
