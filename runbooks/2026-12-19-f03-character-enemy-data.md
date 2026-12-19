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

## Verification

Existing repository instructions prohibit adding or running tests for this task unless the user asks. Use repository diffs and Python syntax/import checks only where needed.

## Final state

The existing recovered values remain explicit fixtures, not claimed native defaults or a complete catalog. Unsupported encounters do not silently substitute Slime.
