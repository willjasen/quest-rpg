# Restrict Playwright to feature branch pull requests

## Objective and initial state

Issue [#265](https://github.com/willjasen/quest-rpg/issues/265) tracks running
browser validation on feature branches, never on pushes or merges to `main`.
The existing workflow already triggered only on opened, synchronized, or
reopened pull requests targeting `main`; the README still described its older
main-push trigger. See the [earlier pull-request setup](2026-12-19-playwright-actions-on-pull-requests.md).

## Configuration

The Playwright job excludes a pull request whose head branch is named `main`
and explicitly checks out the pull-request head SHA. Existing pull-request
types, path filters, and same-repository failure reporting remain unchanged.
Feature-branch pushes without an open pull request do not trigger this workflow.
Testing the head rather than GitHub's synthetic merge commit does not validate
integration with the current base branch.

## Verification and remaining work

The workflow has no push or pull-request closed trigger; a merge into `main`
therefore cannot start it. `git diff --check` passed and the system Ruby YAML
parser accepted the workflow; the configured rbenv Ruby was unavailable.
Hosted behavior requires a pull-request run after the change is pushed. No
browser tests were run locally for this configuration change.
