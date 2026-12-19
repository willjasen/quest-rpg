# F03 character and enemy data

## Objective

Replace implicit character and encounter fixtures with a validated, provenance-labelled record boundary for browser solo play and the loopback server.

## Initial state

Issue #25 identifies provisional solo starter stats and the Slime encounter. The browser hard-coded 23 HP, 0 MP, attributes 1, fixed skills and Slime HP/power 5/1. The Python server also sent one encoded Slime fixture whenever encounter level and distance fields matched its own minimum validation. Race previews used an unnamed race-to-skill mapping.

## Actions

- Added stable IDs and explicit fixture provenance for the solo starter character and Slime record.
- Added browser-only character construction and encounter selection functions that reject missing or unsupported records.
- Kept combat rewards tied to the selected enemy record instead of a separate implicit Slime value.
- Added stable race IDs and supported enemy records to the loopback server.
- Added validated encounter selection and preserved the existing level/distance request boundary.
- Aligned the browser starter record with the documented fixture's separate current/max MP values: 0 / 23. Character construction validates both current and maximum vital values; Slime values remain unchanged fixtures.

## Verification

`python3 -m unittest scripts.tests.test_quest_registration_server` passed all 12 server tests. Targeted Playwright tests for the starter fixture, selected-enemy rewards and unsupported-enemy feedback passed all 3 cases. `git diff --check` passed.

## Final state

The existing recovered values remain explicit fixtures, not claimed native defaults or a complete catalog. Unsupported encounters do not silently substitute Slime.
