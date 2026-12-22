# Script tests

- `test_extract_quest_bitmap_resources.py` covers DIB header validation and BMP wrapping for supported bit depths, plus malformed palette and dimensions. Run `python3 scripts/tests/test_extract_quest_bitmap_resources.py`.
- `test_extract_legacy_nsis.py` covers legacy NSIS 2.0b3 stored-block decoding, standard stored/fixed/dynamic raw-DEFLATE samples, and the exact Beta 4.4.1 `client.exe` installer payload hash. Run it with `python3 scripts/tests/test_extract_legacy_nsis.py` on the Intel MacBook Pro development host or any host with Python 3.10+.
- [Netlify forum](../../web/tests/test_netlify_forum_playwright.py) serves generated output from the web directory and checks the archive button, screenshot-style index, Game Mechanics description, board-to-topic navigation, search, reply anchors and theme. Run `.venv/bin/python -m unittest web.tests.test_netlify_forum_playwright`.
- [Forum search](../../web/tests/test_forum_search.py) uses the Playwright environment below plus DocFind 0.5.1 on PATH. Run `.venv/bin/python -m unittest web.tests.test_forum_search` for search form navigation, WASM loading, reply links, topic numbers and empty results.
- [Gateway forum](../../web/tests/test_gateway_forum_playwright.py) uses the Playwright environment, web dependencies and DocFind on PATH. Run `.venv/bin/python -m unittest web.tests.test_gateway_forum_playwright` to verify the homepage opens `/forum/` in a new tab and that search and reply pages work through the same gateway.
  The test replaces the saved post data with an empty response, so its search assertion depends on DocFind and the WASM index.
- [Static forum package](../../web/tests/test_static_forum_playwright.py) uses Playwright, web dependencies and DocFind on PATH. Run `.venv/bin/python -m unittest web.tests.test_static_forum_playwright` to package synthetic assets and a synthetic archive, then verify the new tab, saved topic and DocFind search through one static HTTP server.
- `test_quest_registration_server.py` covers Quest framing across TCP reads, version acceptance and rejection, race previews, starter fixture initialization, encounter selection validation, battle outcomes, attribute and skill persistence across database reopen and sign-in, duplicate nicknames, recognized no-response `lc` handling, authenticated chat dispatch, and a two-client loopback chat relay with a temporary SQLite database.

Run from the project root with `python3 -m unittest discover -s scripts/tests`.

The separate [Playwright browser tests](../../web/tests/test_movement_playwright.py)
exercise solo movement, encounters, location transitions, starter fixture
values, selected-enemy rewards and unsupported-enemy feedback using synthetic
assets. They also verify the recovered Armory category panel, unavailable
stock/transaction controls, unchanged stats and panel reset/isolation. They cover verified Mining entry, paused movement/encounters, return to
the entrance position, no chest action for Llirrem's region-4 tile 23/33 cells,
and the 238 embedded bitmap previews plus five map/eight MIDI downloads. From
the project root, using Python 3.13:

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements-playwright.txt
.venv/bin/python -m pip install -r requirements-web.txt
.venv/bin/python -m playwright install --only-shell chromium
.venv/bin/python -m unittest discover -s web/tests -v
```

The tests start an ephemeral loopback-only static server; they require no Quest
installation or server. They cover browser behavior, not native fidelity.
