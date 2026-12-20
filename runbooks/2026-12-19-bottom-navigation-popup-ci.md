# Bottom navigation popup CI

## Objective and initial state

Investigate the Playwright failure on PR #272 for issue #271. Moving the navigation
below the world left it near the end of the document. Two existing tests assumed
the buttons could scroll near the top of the viewport, where popups open below;
the browser instead correctly opened them above when there was more space there.
See the [original placement work](2026-12-19-move-homepage-buttons-below-arrows.md)
and [popup positioning design](2026-12-19-header-popup-viewport.md).

## Actions and verification

Added trailing test-only space so the existing below-button and scroll-repositioning
assertions exercise their intended geometry without changing the product layout.
Added coverage for all three popups at the real bottom of the page, including
desktop and narrow viewports and pointer travel into the panel.

The three focused Playwright cases passed. An initial full-suite attempt lacked
the generated forum and was stopped after forum 404s; CI generates this first.
After generating it, the full CI test command passed all 59 tests:

```sh
.venv/bin/python scripts/build_public_forum.py --apply
.venv/bin/python -m unittest discover -s web/tests -v
```

## Final state

No product or CI configuration changes were needed. The updated pull-request
check must still pass on GitHub before merge.
