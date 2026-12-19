# GitHub issue tracking guidance

## Objective and initial state

Update repository contribution guidance so new features and bug fixes have GitHub issues for tracking. The worktree was clean on the task branch before the change. Existing guidance already required isolated task branches and reviewable pull requests.

## Actions and useful procedure

Add a rule to `AGENTS.md` requiring contributors to check for an existing issue, create one before implementation if none exists, and link the pull request to it. Add this runbook to `runbooks/README.md`. This is a process-guidance change, not a feature or bug fix, so it does not need a separate tracking issue.

## Verification and final state

Review the changed guidance and runbook index with `git diff --check` and inspect the final diff. No tests are needed for this documentation-only change. The repository guidance now consistently tracks feature and bug-fix work through GitHub issues.
