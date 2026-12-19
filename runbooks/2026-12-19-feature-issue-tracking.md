# Feature issue tracking

## Objective and initial state

Create one GitHub issue for every remaining feature in the [roadmap](../docs/README.md), each linking PR #10 and its separate implementation plan. The planning commit is `939cd8418e76a178588cc616261875f73ec58575`; read the [planning runbook](2026-12-19-feature-roadmap.md). Preserve unrelated paused edits.

## Actions and useful procedure

Check existing issues and the live PR before creating anything:

```sh
gh issue list --repo willjasen/quest-rpg --state all --limit 100 --json number,title,url,state
gh pr view 10 --repo willjasen/quest-rpg --json url,headRefOid,state
```

No issue template was present. Existing loading-state and CrossOver-audio reports were not duplicate feature trackers; reference them where relevant without assuming a diagnosis.

Use the native issue-creation tool for F01-F19. Each issue contains a non-closing PR link, a commit-pinned implementation-plan link, current scope, task checklist, acceptance criteria and dependency/constraint notes. Keep conditional Barracks support, paused Rust/WASM and optional connected work explicit. Record returned IDs rather than assuming creation order matches feature order.

Add verified issue links to the roadmap and keep the README/runbook indexes current. Do not edit the original feature-planning runbook or unrelated issues.

## Verification and final state

Read all issue titles, bodies, URLs and states using `gh issue list --state all --limit 100 --json number,title,url,state,body`. Confirmed 19 distinct open feature issues, with one per F01-F19, and that every body links PR #10 and its plan at the planning commit. The roadmap records the authoritative feature-to-issue mapping.

No tests, gameplay, native execution, service changes or paused-tool invocation. Feature implementation, recovery gates and unresolved policy decisions remain outstanding; creating trackers does not approve or complete them.
