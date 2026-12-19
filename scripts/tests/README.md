# Script tests

- `test_quest_registration_server.py` covers Quest framing across TCP reads, version acceptance and rejection, race previews, starter fixture initialization, encounter selection validation, battle outcomes, attribute and skill persistence across database reopen and sign-in, duplicate nicknames, recognized no-response `lc` handling, authenticated chat dispatch, and a two-client loopback chat relay with a temporary SQLite database.

Run from the project root with `python3 -m unittest discover -s scripts/tests`.

The separate [Playwright browser tests](../../web/tests/test_movement_playwright.py)
exercise solo movement, encounters, location transitions, starter fixture
values, selected-enemy rewards and unsupported-enemy feedback using synthetic
assets. They cover verified Mining entry, paused movement/encounters, return to
the entrance position, inventory snapshot/unknown-item guards and unresolved
entrances requiring manual entry. From
the project root, using Python 3.13:

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements-playwright.txt
.venv/bin/python -m playwright install --only-shell chromium
.venv/bin/python -m unittest discover -s web/tests -v
```

The tests start an ephemeral loopback-only static server; they require no Quest
installation or server. They cover browser behavior, not native fidelity.
