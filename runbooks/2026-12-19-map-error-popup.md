# Map error pop-up

## Objective and initial state

Issue #142 requests a floating pop-up for the map error shown after selecting
Play solo. On the Netlify site the error appeared inline above the form because
the published site lacks its game assets; that separate limitation is tracked
in #106. See [browser solo play](2026-12-19-browser-solo-play.md) for asset setup.

## Actions

- Display map-loading errors in a labeled modal dialog with a Close button and
  Escape support. Restore the Play button before opening it and focus it on
  dismissal so the user can retry.
- Add a browser test for a missing map, dismissal, repeated failure, and a
  successful retry with synthetic assets.

## Verification and final state

The focused browser test passed:

```sh
.venv/bin/python -m unittest web.tests.test_movement_playwright.SoloMovementTests.test_map_failure_shows_dismissible_popup_and_allows_retry -v
```

The initial test exposed missing focus restoration after dismissal; the dialog
close handler now returns focus to Play solo. The existing inline error is no
longer shown on the homepage.

## Remaining work

The pop-up does not provide missing game assets or change the Netlify deployment.
