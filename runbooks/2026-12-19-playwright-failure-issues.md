# Playwright failure issues

## Objective and initial state

The [Playwright workflow](2026-12-19-playwright-github-action.md) runs on
relevant pushes to `main` and summarizes step outcomes, but did not create an
issue when its job failed. Track this change in issue #93.

## Configuration

A separate job depends on the complete Playwright job and runs only when its
result is `failure`. It uses the GitHub CLI and a job-scoped `issues: write`
token to create an issue with links to the run attempt and commit. The test job
retains read-only contents access. Each failed attempt creates a separate issue;
successful, skipped and cancelled Playwright jobs do not.

Repository issues and Actions issue-write permissions must be enabled. A
failure to create an issue fails the reporting job; a cancelled workflow or
unavailable runner may prevent it from starting at all. The workflow does not
run on pull requests, so hosted end-to-end verification requires a relevant push
to `main` and a failing Playwright job.

## Verification and remaining work

`actionlint` initially flagged Markdown backticks in a single-quoted shell
string; removing the unnecessary formatting resolved the warning. The
`actionlint` command from the [runtime update](2026-12-19-update-actions-runtime.md)
and `git diff --check` passed. Repository issues are enabled and default
workflow permissions are read-only; the reporting job explicitly requests
issue-write access. After deployment, inspect the next failed run and its
issue; no real failing run has been generated for this change.
