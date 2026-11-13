# Script tests

- `test_quest_registration_server.py` covers Quest framing across TCP reads, version acceptance and rejection, race previews, persistence, duplicate nicknames, recognized no-response `lc` handling, authenticated chat dispatch, and a two-client loopback chat relay with a temporary SQLite database.

Run from the project root with `python3 -m unittest discover -s scripts/tests`.
