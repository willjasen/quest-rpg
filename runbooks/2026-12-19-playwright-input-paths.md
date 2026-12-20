# Limit Playwright to browser test inputs

## Objective and initial state

Issue [#267](https://github.com/willjasen/quest-rpg/issues/267) tracks the
unnecessary Playwright run caused by a workflow-only change. The earlier
[feature-branch configuration](2026-12-19-playwright-feature-branches.md)
excluded documentation but included all other paths.

## Configuration

The pull-request trigger now allows browser files and tests, the forum source,
the Python dependency manifests, and scripts and static assets imported or used
by the suite and forum build. Browser Markdown files are excluded. Workflow-only
changes do not start a run. Update the allowlist when the suite gains inputs
outside these paths. GitHub limits pull-request path evaluation to 300 changed
files; a relevant file outside that comparison can be missed.

## Verification and remaining work

`git diff --check` passed and system Ruby parsed the workflow YAML. Hosted
verification of the filter requires the configuration to be used by GitHub;
an already-created run is not retroactively removed. Pull requests filtered
out by paths may leave a required check pending if branch protection requires
it. No browser tests were run locally for this configuration change.
