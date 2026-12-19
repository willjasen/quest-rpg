# Solo-only browser mode

## Objective and initial state

Issue #58 requested that the browser prototype hide connected play and present only solo play. The initial mode screen exposed both Solo play and Connected play, plus account, sign-in and chat sections.

## Actions

- Removed the Connected play section and local-server button from `web/index.html`.
- Removed the account, login, registration and chat sections from the browser screen.
- Removed the browser WebSocket connection entry point and the connected-mode event handlers from `web/app.js`.
- Updated the homepage copy and README to describe the browser prototype as solo-only.
- Added a Playwright assertion that the homepage contains no connected-play or account controls.

## Verification

Run the focused browser tests:

```sh
.venv/bin/python -m unittest web.tests.test_movement_playwright -v
```

The 10 solo movement and browser-mode tests passed.

## Final state

The homepage presents only the solo play form. The bundled static app does not expose or initialize a local Quest connection, account flow or chat surface.

## Remaining work

No connected browser UI remains in this prototype. Server, gateway and account code outside the browser app remains available for separate local development.
