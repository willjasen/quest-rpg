# Fix Playwright runner

## Objective and initial state

The [Playwright workflow](2026-12-19-playwright-github-action.md) failed on a
relevant push to `main`: the hosted `ubuntu-latest` image selected Ubuntu
26.04, and the pinned Playwright 1.56.0 installer rejected
`chromium-headless-shell` for `ubuntu26.04-x64`. The failure occurred before
the browser suite ran.

## Change

Pin the job to `ubuntu-24.04`, a supported Playwright platform. The first
container run reached the suite but the gateway test failed to import
`aiohttp`, so also install the existing `requirements-web.txt`. Keep the main
push path filters and complete `python -m unittest discover -s web/tests -v`
command unchanged.

## Verification and remaining work

Playwright 1.56.0's registry lists Ubuntu 24.04 for both Linux dependencies and
the Chromium headless shell. In an amd64 Ubuntu 24.04 container, installing
both requirements files, Chromium with `--with-deps --only-shell`, and the
checksum-verified DocFind release succeeded; all 12 browser tests passed.
The container used Python 3.12, not the workflow's Python 3.13, and is not the
GitHub-hosted runner image.

Hosted verification requires a relevant push to `main`; this workflow does not
run on pull requests. Confirm the next run installs Chromium and executes the
complete suite. Revisit the pinned image before its hosted-runner retirement.
