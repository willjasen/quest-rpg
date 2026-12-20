# Playwright Actions on pull requests

## Objective and initial state

Run Playwright validation before changes merge, so failures can be monitored and
addressed on the pull request. The workflow previously ran on relevant pushes to
`main`; its failure reporter described those runs as main-branch failures.
Issue [#233](https://github.com/willjasen/quest-rpg/issues/233) tracks this
change. The existing [Playwright workflow runbook](2026-12-19-playwright-github-action.md)
records the original workflow setup.

## Configuration

The workflow now runs for pull requests targeting `main` when opened,
synchronized with new commits, or reopened. Existing documentation-only path
filters remain in effect. The failure reporter identifies and links the pull
request, failed run, and PR head commit. It runs only for same-repository pull
requests because GitHub does not grant issue-write permissions to workflows
triggered by fork pull requests; fork failures remain visible in the PR check.

## Verification and remaining work

- `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.7 .github/workflows/playwright.yml` passed.
- `git diff --check` passed.
- The hosted workflow ran on pull request creation, and the failure reporter
  posted the PR, run, and head-commit links to the existing failure issue.
- The Playwright job ran 53 tests and failed at
  `test_public_forum` because the page title differed from its expected value.
  The latest `main` run failed at the same assertion, so this is a pre-existing
  test failure unrelated to the trigger change; resolving it is outside this
  task's scope.
