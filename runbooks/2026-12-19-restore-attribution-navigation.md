# Restore Attribution navigation

## Objective and initial state

Restore the separate Attribution button between Assets and Forum Archive, while retaining the
Assets galleries. The prior change moved the credits into Assets and removed the
button. See the [original attribution popup](2026-12-19-attribution-popup.md) and
[narrow alignment](2026-12-19-attribution-narrow-alignment.md) runbooks.

## Changes

- Restored the credits panel and its shared hover, click, touch and keyboard behavior,
  then placed Attribution between Assets and Forum Archive as requested.
- Kept both artwork galleries under Assets and allowed the navigation to wrap on
  narrow screens.
- Updated the homepage documentation and Playwright coverage for all four buttons.

## Verification

Eight targeted Chromium Playwright cases passed using `.venv/bin/python -m unittest -v`:
the bundled asset check, homepage navigation, three About cases, two Assets cases,
and Attribution mouse, keyboard and touch interactions. The navigation test
verifies all four buttons, their desktop order and Forum Archive's new-tab
arguments; narrow touch checks verify the controls and panels fit.
Other browser engines were not run.
