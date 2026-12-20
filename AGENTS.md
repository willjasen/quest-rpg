# Project Instructions

## Keep the README current

Treat the root [`README.md`](README.md) as the concise, user-facing description of the project's current state. Keep it updated as the project is worked on and things change. When a task changes project status, capabilities, findings, supported workflows, scripts, or important limitations, update the README in the same task so it describes what is true now. Keep its contents and links accurate; do not leave completed or superseded work described as current. For changes that do not affect the project overview or getting-started guidance, a README edit is not required.

Keep indexes current when their subjects change: update [`scripts/README.md`](scripts/README.md) when scripts are added or their behavior changes, and [`runbooks/README.md`](runbooks/README.md) when runbooks are added.

## Research and implementation

- For work on the game's web version, only focus on the solo version of the game. The original game's online server from the original developers is no longer active and hasn't been for a long time, so there is no definitive reference to use. If work requires the server, notate this in the issue, notify me, and stop working. Do not guess those mechanics.
- Only one Quest app can run at a time; do not load more than one Quest app.
- On Intel macOS, follow the [verified Ghidra setup runbook](runbooks/2026-12-19-ghidra-intel-verified-install.md) before decompilation. Check installed Homebrew formulae and binary architectures; `brew info ghidra` does not prove a compatible installation. On this host, `brew install ghidra` failed because its required OpenJDK 25 dependency was arm64-only. The verified working setup used the official Ghidra 12.2 PUBLIC release (published SHA-256 `2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67`) and the existing x86_64 Homebrew OpenJDK 26.0.2.1.
- Ghidra 12.2 needs JDK 25 or newer; select an installed compatible x86_64 JDK by setting `JAVA_HOME` to its Homebrew `libexec/openjdk.jdk/Contents/Home`, prepend `$JAVA_HOME/bin` to `PATH`, and verify `"$JAVA_HOME/bin/java" -version` and `file "$JAVA_HOME/bin/java"`. Do not rely on system Java 8.
- The verified Ghidra archive lacked macOS x86_64 decompiler binaries. After checking the release's native-build prerequisites and obtaining separate authorization, run `./gradlew --no-daemon buildNatives` from `$GHIDRA_HOME/support/gradle/` (not the Ghidra root). Verify `support/analyzeHeadless` and the built `mac_x86_64` `decompile`/`sleigh` binaries. Ghidra 12.2's `analyzeHeadless -help` prints usage but exits 1; use executable/architecture checks and a successful authorized import/export as operational verification. If the official archive, compatible JDK, or native build is unavailable, stop and report the blocker rather than substituting another decompiler or existing pseudocode.
- Treat conclusions from static strings, archived files, and observed client traffic as evidence with stated limits. Mark hypotheses and unresolved protocol details clearly; do not present them as established behavior.
- Before Quest-behavior research or implementation that involves decompilation or claims native fidelity, consult the [Quest decompilation guide](docs/quest-decompilation-guide.md) and relevant current feature evidence. This does not require decompilation for unrelated documentation or UI work.
- Prefer RetDec's `retdec-decompiler` CLI for decompilation when compatible with the requirements above and the workflow. Ghidra and RetDec may be used together to analyze the same verified Windows client offline; RetDec does not replace Ghidra when a workflow requires its project database or checked-in exporters. Record the source hash, tool versions, commands and private output locations, compare findings with assembly, and treat disagreements as unresolved. Keep generated outputs outside Git.
- Before implementing, revising, or claiming fidelity for a web feature intended to reflect Quest behavior, decompile the relevant Quest client routine(s). Record the routines, evidence, and limitations; if decompilation is unavailable or inconclusive, keep the behavior explicitly provisional and do not claim native accuracy.
- Keep archived installers, extracted game binaries, captures, credentials, and other sensitive or bulky research artifacts out of Git unless the user explicitly requests otherwise. Do not put secrets or access-bearing data in documentation, logs, commits, or chat.
- Preserve loopback-only behavior in local client probes unless the task explicitly requires a different scope. Probes should not send responses or alter the client/server protocol unless that behavior is explicitly requested and documented.
- Prefer small, reproducible tools and document their dependencies, inputs, outputs, and safe invocation in `scripts/README.md`.

## Runbooks

For substantive implementation, configuration, troubleshooting, administration, deployment, migration, or automation work, read the relevant existing runbooks first. Create a new dated Markdown runbook in `runbooks/` for each task, following the repository's established naming convention (`YYYY-MM-DD-short-title.md`), and add it to `runbooks/README.md`. Treat older runbooks as read-only; link to them from the new runbook when useful. Update the current task's runbook at meaningful milestones and before completion. Trivial requests and read-only investigations do not require a runbook unless they produce a useful procedure.

Record the objective, relevant initial state, actions and useful commands, problems and resolutions, verification, final state, and remaining work. Keep runbooks concise and free of secrets.

## SEO maintenance

- Keep the homepage title, description, canonical URL, Open Graph metadata and Twitter summary metadata aligned with the content actually shown.
- Update `web/sitemap.xml` whenever the static package gains a durable public page; do not list loopback-only or generated forum routes.
- Keep `web/robots.txt` crawl-safe and point it to the canonical sitemap URL.
- Any change to public page titles or descriptions must include a Playwright assertion in `web/tests/`.
- Include `web/robots.txt` and `web/sitemap.xml` in every static packaging path or add explicit packaging tests.
- Do not invent a public canonical domain or social image without deployment evidence. Update this guidance and both SEO files together when the public hosting URL changes.

## Git and preservation

- Before editing, inspect `git status --short --branch`. Preserve all pre-existing or concurrent changes and stage only paths owned by the current task.
- Ensure every new feature and bug fix is tracked by a GitHub issue: check for an existing issue first, create one if needed before implementation, and link the pull request to it.
- Update the respective GitHub issue with detailed, concise progress as work progresses, including milestones, decisions, blockers, verification, and final state.
- Configure GitHub Actions validation to run on pull request updates before merge rather than only after pushes to `main`, so failures can be addressed pre-merge. Keep failure reporting compatible with the permissions available to pull request workflows.
- Do not use blanket staging. Review the staged diff and exclude secrets before committing.
- Commit task-owned changes at meaningful milestones. Push only to an existing configured remote when every outgoing commit belongs to the current task. Never force-push, create a remote, merge branches, or rewrite shared history.
- For features developed for the web version, add and run Playwright tests that verify the expected behavior.
- Do not add or run other tests unless the user asks to test or verify implementation.

## Codex worktree and pull request workflow

- For each coding task, use an isolated local Git worktree on a task-specific feature branch based on the repository's default branch. Do not make task changes directly in the default-branch checkout or reuse another task's branch unless the user asks.
- Start by checking the worktree and branch status. Preserve unrelated changes, and commit only files owned by the task.
- When implementation is complete, run the applicable checks, commit the task changes, push the feature branch to the existing configured remote, and open a pull request targeting the default branch. Include a concise summary and the checks' actual results in the pull request description.
- Leave the pull request open for review and merge; address review feedback and failing required checks when possible. Do not merge it, force-push, or rewrite shared history unless the user explicitly asks.
- If the repository has no usable configured remote or pull request capability, finish the local work and report what is missing instead of creating a remote or claiming a pull request was opened.
