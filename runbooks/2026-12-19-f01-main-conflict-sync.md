# F01 main conflict sync

## Objective and initial state

Merge the latest `origin/main` into PR #48's F01 branch without changing the research scope. The clean branch started at `e4627f0`, matching its remote, and the fetched base was `a51e9d9`, 45 commits ahead of the common ancestor.

## Actions

- Previewed with `git merge-tree --write-tree HEAD origin/main`, then used `git merge --no-commit --no-ff origin/main`.
- Resolved conflicts in the root, roadmap, runbook and scripts indexes by retaining both the incoming F02/F03 and other updates and the F01 research. The automatically merged Ghidra export lists contain 86 labels and 86 addresses; updated current documentation accordingly.
- Preserved the incoming coordinate-contract findings and the F01 limitations around runtime scale, callback cadence and browser conversion.
- The base advanced to `814d91e` during the first merge. Merged it separately, keeping both F01 and incoming F07 Armory runbook entries.

## Verification and remaining work

The system Python lacked Playwright, so a private Python 3.13 environment was created with the declared web and Playwright requirements. After the second merge, all 17 browser tests passed using local Chromium and DocFind; all 12 script tests also passed. No Quest client was started. Whitespace and exporter-list consistency checks passed.

The merged branch retains both sets of findings. Native movement fidelity remains incomplete; see issues #21, #79 and #80.
