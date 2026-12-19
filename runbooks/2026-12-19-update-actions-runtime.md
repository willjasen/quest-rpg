# Update Actions runtime and summaries

## Objective and initial state

The successful [Playwright run](https://github.com/willjasen/quest-rpg/actions/runs/50523295665) used checkout v4 and setup-python v5 and reported a Node.js 20 deprecation warning. The workflow runs only on relevant pushes to `main`; see the [runner fix](2026-12-19-fix-playwright-runner.md).

## Change

Use checkout v5 and setup-python v6, whose published action metadata specifies Node.js 24. Preserve the runner, Python version, triggers, permissions, installation and test commands. Add an always-attempted job summary with outcomes for checkout, setup, dependencies, DocFind and tests; steps not reached are reported as skipped.

## Verification and remaining work

- Both action metadata files specify `node24`; both releases require runner 2.327.1 or later. The previous hosted run reported runner 2.338.2.
- `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.7 .github/workflows/playwright.yml` passed.
- Executed the summary shell with simulated success and failure/skipped outcomes; all five rows and the job status matched. `git diff --check` passed.

Hosted verification requires a relevant push to `main`; the workflow does not run on pull requests. Confirm the next run and summary on the hosted runner. A summary cannot be guaranteed if the runner is terminated or cannot execute the summary step; post-job action cleanup occurs after the summary.
