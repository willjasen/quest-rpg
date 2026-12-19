# Playwright GitHub Action

## Objective and initial state

Run the browser suite after relevant commits and merges to `main`, skipping
documentation-only changes. No GitHub Actions workflow existed. The suite uses
synthetic assets; forum search additionally requires DocFind 0.5.1.

## Configuration

The push workflow ignores Markdown and the `docs/`, `protocol/`, `research/`,
and `runbooks/` directories. Mixed changes still run the suite. Other paths,
including the workflow, browser tests, application, forum scripts and
dependencies, trigger it. It installs Python 3.13, the pinned Playwright
package, Chromium headless shell and its Linux dependencies, and a
checksum-verified DocFind 0.5.1 release. It runs:

```sh
python -m unittest discover -s web/tests -v
```

GitHub evaluates push path filters using its changed-file comparison; a
documentation-only push has no workflow run. The workflow does not run on pull
requests before merging.

## Verification and remaining work

- The complete browser suite passed locally: 11 tests on Python 3.13 using the
  pinned Playwright package and locally installed DocFind and Chromium.
- Verified the Linux DocFind release checksum and that its archive contains
  the executable at its root.
- The hosted workflow must run on GitHub after a relevant push to `main`; its
  hosted execution cannot be confirmed from this feature branch.
