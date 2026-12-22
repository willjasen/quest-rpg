# Quest RPG

Tools and research notes for understanding the historical Quest Online client and developing a compatible local server.

**Rights and purpose:** Quest and its assets belong to their respective rights holders; the repository owner does not own those rights. Historical information and materials are included for research, education, and preservation of a legacy game that is no longer online. Inclusion and these purposes do not grant a license or permission to redistribute them.

## Project status

Primary development is on an Intel MacBook Pro (x86_64 macOS). Commands below use macOS/POSIX tools such as `shasum`, `python3`, and `/private/...` by default. On another platform, substitute the equivalent Python and hash tools and keep private extracted binaries outside the repository.

The repository focuses on recovering archived Windows clients and developing a compatible loopback server. Quest Beta 4.4.1 can pass the version check, register a character in SQLite, set a local password, and sign in. The local server relays in-game chat between concurrently signed-in clients using the observed `1:<message>` request. Server logs include UTC timestamps, label mapped requests, show validated encounter level/distance fields, and omit raw payloads. The [client command map](protocol/client-command-map.md) summarizes action-to-command evidence and unresolved messages. The running client renders Llirrem and the player sprite, allows movement, and can display a local level 1 Slime encounter with the original Monster Pack installed. Character stats and encounter behavior are placeholders; combat results and progression are still under investigation. Recent loopback analysis maps `39` to movement-driven position updates, `95` to encounter requests, and identifies the corpse command family; clan-list and exit-message details remain under investigation.

Read-only disassembly of the installed Beta 4.4.1 client maps the version-reply parser and narrows connection-status callback candidates. The exact SocketWrench event mapping remains unconfirmed.

Runtime verification of failed Throw/Bowshot control rolls remains blocked because
the existing CrossOver UI could not confirm a single live Quest launch; no
protocol replies or runtime HP/message/control observations were attempted.
See [issue #104](https://github.com/willjasen/quest-rpg/issues/104).

The [Quest decompilation guide](docs/quest-decompilation-guide.md) is the canonical, detailed workflow for separately authorized static research, source provenance, bounded exporters, assembly cross-checks and evidence review. It does not authorize running the client or changing the protocol.

On the primary Intel x86_64 Mac, Ghidra and JDK setup is a separate preflight: Java 8 is insufficient for Ghidra 12.2, and the Homebrew Ghidra formula failed on this host because its OpenJDK 25 dependency was arm64-only. The verified fallback uses the checksum-verified official Ghidra 12.2 release, the installed x86_64 OpenJDK 26, and a native-component build from Ghidra's `support/gradle` directory; see the [verified Intel setup](runbooks/2026-12-19-ghidra-intel-verified-install.md). RetDec's `retdec-decompiler` CLI may be used alongside Ghidra as an independent cross-check on the same verified Windows client; it does not replace Ghidra where a workflow requires its project database or checked-in exporters. If Ghidra-specific setup is unavailable, stop rather than substituting another decompiler or existing pseudocode.

A local Ghidra exporter now covers 103 encounter, combat, progression, restart, character-record, rendering, world-rule, building-service and chest-equipment candidates, with incoming/global-reference reports, a metadata-backed main-form method-slot report and assembly-backed annotations. Recovery establishes conditional escape, HP-scaled attacks, distinct Unarmed/weapon formulas and skill-hit multipliers. Native instructions show that a failed Throw/Bowshot control roll's zero damage is overwritten with one before enemy HP subtraction, making the normal `You missed` branch unreachable on the ordinary path; runtime effects remain unobserved. The archived installer now extracts reproducibly, and its client hash matches the analyzed binary. The control getters at `0x5EC` and `0x5F0` map to `cmdtradedecline` and `cmdtradeaccept`; the `0x8C` property and its side effects remain unresolved ([control recovery](runbooks/2026-12-19-identify-ranged-action-control.md)). See the [issue 95 Ghidra and provenance record](runbooks/2026-12-19-issue-95-ghidra-reproduction.md). Enemy attacks have a 95% mitigation cap, separate rounding and sequential miss/Parry/Dodge checks. Sleep-backed turn gauges favor the enemy when both are ready, unlike the prototype's fixed alternation. The configured battle delay defaults to a requested 2 milliseconds; gauge thresholds and actual elapsed pacing remain unresolved. See the [initial assessment](runbooks/2026-12-19-quest-decompilation.md), [combat recovery](runbooks/2026-12-19-quest-combat-decompilation.md), [attack recovery](runbooks/2026-12-19-quest-attack-recovery.md), [ranged-attack recovery](runbooks/2026-12-19-quest-ranged-recovery.md) and [enemy-turn recovery](runbooks/2026-12-19-quest-enemy-turn-recovery.md).

[Progression recovery](runbooks/2026-12-19-quest-progression-recovery.md) identifies XP/gold rewards, level thresholds, five-point allocations capped at three per stat, and defeat penalties. The level check reuses the XP reward after crediting it; that native quirk is recorded rather than normalized. [Restart recovery](runbooks/2026-12-19-quest-restart-recovery.md) identifies client-local HP/MP restoration on the defeat-exit path reached by "Leave Area", plus allocation erasure at two setup paths. Native persistence and complete restart timing remain unresolved.

Analysis-only numeric signatures and two return-flow annotations improve selected pseudocode, not all VB6 arithmetic or control flow. This is not recovered buildable source or a complete combat specification. A [solo-mode update](runbooks/2026-12-19-solo-recovered-rules.md) applies the recovered Unarmed combat, defensive checks, initiative, fleeing, rewards, allocation and defeat-exit rules to JavaScript. Solo Dodge and Parry now retain and display recovered defensive skill progress; native starter values, training, weapon-critical integration, gauge timing, inventory/equipment effects, spells, statuses and exact numeric compatibility remain incomplete. The Rust/WASM migration remains paused. [F06 recovery](runbooks/2026-12-19-issue-110-equipment-recovery.md) traces equip slot checks, stat aggregates and local unequip HP/MP updates, but does not establish item-field meanings, complete compatibility, server acceptance or rollback. A direct [inventory decompilation cross-check](runbooks/2026-12-19-issue-109-inventory-recovery.md) confirms the five-record loader's shape but not item IDs or quantity/stacking semantics. The bounded [#108 backpack recovery](runbooks/2026-12-19-issue-108-backpack-recovery.md) now maps the exact 36-byte layout to three BSTR fields and eight Int16 fields, plus empty-name and `"0"`/zero sentinels; it still does not establish stable IDs, field meanings, stacking or universal capacity. Client-side equipment field semantics and formulas remain tracked in [#144](https://github.com/willjasen/quest-rpg/issues/144); authoritative outcomes remain blocked on suitable evidence in [#143](https://github.com/willjasen/quest-rpg/issues/143), because the original server is inactive.

The [Quest Beta 4.4.1 full installer](archive/quest/quest-beta-4.4.1-full-installer.exe) is preserved unmodified in this repository. The browser includes its four core game assets, 144 Monster Pack portraits, 20 standalone installer illustrations, 238 additional embedded bitmap resources, five additional map files and eight MIDI tracks in `web/game-assets/`; the maps and MIDI tracks are available as downloads only, and other extracted game binaries remain outside Git. See [installer provenance and inspection](runbooks/2026-12-19-quest-installer-archive.md) and the [asset gallery runbook](runbooks/2026-12-19-monster-portrait-gallery.md).

Solo's inventory notice is available from the Assets menu and shows five positions from the hash-verified archived Beta 4.4.1 client. Item data, equipment and actions are unavailable; this is not a claim of universal capacity or known slot contents. [F06 recovery](runbooks/2026-12-19-f06-inventory-recovery.md) records the evidence and remaining contracts.

An early browser-native prototype implements a town view of Llirrem with a generic client sprite and grass-triggered Slime battles. **Solo play** runs entirely in JavaScript/HTML Canvas with automatically loaded static assets, no account, and no Quest server or gateway. It earns XP/gold, applies the recovered level-check quirk, offers five allocation points capped at three per stat, and restores HP/MP only when leaving a defeat. A **provisional** town tick restores 1 HP and 1 MP every 3 seconds while no battle or building panel is open ([#284](https://github.com/willjasen/quest-rpg/issues/284)); the native routine `FUN_004BDB90` shows 1 HP and 1 to 3 MP per call, but the interval and town-only gate are unconfirmed placeholders. Allocation raises maximum HP/MP without healing current values. Escape can fail and give the Slime a turn; the third attempt succeeds. Stable records give the solo starter and Slime explicit provenance and selection boundaries; their 23/0/1 HP-MP-stat and 5/1 HP-power values remain documented fixtures, not recovered native defaults. Decompilation confirms client-side character-record parsing and encounter HP handling, but does not establish starter defaults or server-selected enemy data; see [F03 decompilation evidence](runbooks/2026-12-19-f03-decompilation-evidence.md). Combat uses a cancelable logical gauge scheduler with enemy tie priority and tab-suspension cancellation; native gauge thresholds and elapsed pacing remain unresolved, while the 550ms presentation delay is provisional. Movement now rejects the native Standard2 blocked tiles; solo encounters use the native eligible tiles and default 1-in-90 chance. Town grass tile 146 is not eligible, and the manual button cannot bypass that restriction. These are tile rules, not a recovered geographic town boundary; see [world collision recovery](runbooks/2026-12-19-world-collision-recovery.md). Browser map edges reject movement through both controls. The [coordinate contract](runbooks/2026-12-19-issue-80-coordinate-contract.md) records a native symbolic probe formula, while runtime buffer dimensions and raw-to-browser tile conversion remain unresolved. The web prototype is solo-only and does not expose account, login, chat or local-server connection controls. No WASM is used. The map and sprite use packaged assets; solo battles currently support only the Slime portrait. The collapsible galleries display 144 Monster Pack portraits across levels 1–8, 20 installer illustrations and 238 ID-labeled client bitmap resources as artwork previews, not functioning original screens. Five additional map files and eight original MIDI tracks are also listed for download; they do not add map gameplay or browser audio playback. Missing optional art preserves the existing dot and battle fallbacks. Supported solo progress autosaves and resumes from a single browser-local slot, with a confirmed-reset control. Saves remain device- and origin-specific and are not synchronized across devices. The original UI is not implemented. Server race previews and enemy support are not exposed by the browser app.

Solo play fills the available viewport without browser page scrolling. The complete
map scales proportionally after reserving space for statistics, controls and bottom
navigation. Wide and short landscape screens use a statistics sidebar (internally scrollable
if needed); narrow maps stack reset below the arrows to avoid overlap. Forum pages
retain normal scrolling. This is a responsive browser layout, not the native UI;
see [viewport sizing](runbooks/2026-12-19-expand-game-viewport.md).

Follow-up Armory dispatch recovery identifies incoming stock/item-detail messages, general wallet/backpack replacement, and weapon/armor/flask quote requests followed by separately confirmed sale-acceptance packets. Initiators reject absent or `Rare` item names; offer amounts are received rather than locally calculated. A bounded RetDec pass now cross-checks the exact-hash archived client routines against Ghidra but does not resolve VB6/COM details or the remaining transaction semantics. Proceeds calculation, quote correlation and purchase/sale completion remain unresolved; neither generic state updates nor a nearby `Purchase Complete!` message establish Armory transaction success. See the [F07 recovery record](runbooks/2026-12-19-f07-armory-decompilation.md) and [RetDec cross-check](runbooks/2026-12-19-f07-retdec-cross-check.md).

The bounded F07 recovery is complete, but it did not locate a usable local catalog or transaction-completion callback. Remaining source requirements are tracked under [catalog/stock #84](https://github.com/willjasen/quest-rpg/issues/84), [pricing/proceeds #83](https://github.com/willjasen/quest-rpg/issues/83), and [completion/reconciliation #85](https://github.com/willjasen/quest-rpg/issues/85). This does not prove embedded data or another callback is absent. The reusable [bounded Armory exporters](scripts/README.md#bounded-armory-recovery-exporters) preserve exact-client guards and private read-only invocation without retrying the timed-out full dispatcher.
The [Armory category panel](runbooks/2026-12-19-f07-native-armory-panel.md) now exposes the ten native stock-loader categories after a direct bounded Ghidra pass. Solo stock and prices are explicitly unavailable, and quantity/buy/sell controls remain disabled without changing gold or inventory. This is a supported category subset, not completed trading or a recovered native layout. The merged [Armory pricing boundary](runbooks/2026-12-19-armory-pricing-boundary.md) also records unresolved Currency conversion, numeric edge cases and settlement requirements.

The [archived-installer recheck](runbooks/2026-12-19-f07-installer-provenance.md) reconfirms that the Beta 4.4.1 installer has a valid archive CRC. [Issue #100](https://github.com/willjasen/quest-rpg/issues/100) added reproducible extraction for the NSIS 2.0b3-era malformed stored-block format. The extracted `client.exe` is 4,521,984 bytes and matches the exact SHA-256 of the previously analyzed installed client, so the archived and historical installed copies are byte-identical. Keep extracted binaries outside Git.

Solo entrances now open named panels for the recovered Armory, Barracks, Witch and Mining destinations. Stepping onto the pictured blue chest at Llirrem (101, 91) opens a provisional solo chest screen; storage and transactions are unavailable. This is a browser adaptation, not native fidelity: native tiles 23/33 enable and refresh `pbChest` outside region 4 and disable it in region 4, which includes Llirrem. Other tiles 23/33 remain unchanged. The region branch establishes no building destination or complete chest storage behavior. Explicit entering/open/exiting/idle transition state clears held and queued movement, blocks movement and manual encounters while open, and prevents duplicate entry. Returning preserves the browser entrance position and character state; this return position remains a placeholder, not a recovered native exit coordinate. The native exit handler is decompiled and assembly-cross-checked for location-specific raw-coordinate targets, and the browser now stores those targets separately from placeholder return positions. Mining retains `The Mines (-426, -1447)`, Witch retains `Witch's Hovel (-60, -325)`, Armory and Barracks remain unresolved, and `RestartNearTown (-2890, -3036)` is never substituted for an ordinary building exit. A form-event callback sets `pbDoubleBuffer` dimensions to 539 by 854, but its timing and any later overrides are unverified, so the browser still cannot apply the targets using F01's symbolic conversion. [Building services recovery](runbooks/2026-12-19-building-services-recovery.md) resolves the native handlers: Armory requests store data, Barracks opens the clan log (not an established training service), Witch offers appearance changes, and Mining delegates to The Mines setup. [Armory pricing recovery](runbooks/2026-12-19-armory-pricing-boundary.md) identifies received purchase costs and sale offers, but no authoritative price catalog, settlement or complete numeric contract. Trading, chest storage, clan services, appearance changes, mining rewards, interior maps and native exit-coordinate conversion are **not implemented**. See [native exit decompilation](runbooks/2026-12-19-f02-native-exit-decompilation.md), [map transition recovery](runbooks/2026-12-19-f02-map-transition-recovery.md), [issue #99 tile-region recovery](runbooks/2026-12-19-issue-99-tile-region-branch.md), [chest control recovery](runbooks/2026-12-19-f02-chest-control-recovery.md), [viewport recovery](runbooks/2026-12-19-f02-native-viewport-recovery.md), and [native return contract](runbooks/2026-12-19-f02-native-return-contract.md).

A [RetDec cross-check](runbooks/2026-12-19-chest-retdec-cross-check.md) found that its generated tile/region predicate disagrees with the machine instructions for tile 33. The region-4 boundary above remains based on assembly; storage and bank identity are still unresolved.

[Native movement decompilation](runbooks/2026-12-19-f01-native-movement-decompilation.md) traces the raw movement loop and map-record probe. Native code consumes a random draw for every unblocked probe before checking encounter terrain; the browser currently draws only on eligible tiles. Its `Timer3` caller has a [20 ms design-time interval](runbooks/2026-12-19-f01-timer-interval.md), [direct enable/disable references](runbooks/2026-12-19-f01-timer-runtime.md) and [separate key checks](runbooks/2026-12-19-f01-movement-input-gates.md) before and inside the movement routine. The probe reads PictureBox [Width and Height](runbooks/2026-12-19-f01-buffer-properties.md); [form activation](runbooks/2026-12-19-f01-form-activation.md) sets them, but actual getter values, indirect timer overrides, callback timing and exact coordinate conversion remain unresolved.

## Contents

- [Browse saved forum topics](http://127.0.0.1:8080/forum/topics) — search post text, titles and topic numbers through the web gateway with [local DocFind](runbooks/2026-12-19-forum-docfind.md). Local styling hides absent archive images; its Light/Dark control starts from the system appearance and saves explicit choices. Board links marked [missing] lack a matching local page.
- [`docs/README.md`](docs/README.md) — remaining-feature roadmap with 19 issue-linked implementation plans, dependencies, recovery gates and acceptance criteria.
- [Quest decompilation guide](docs/quest-decompilation-guide.md) — detailed offline analysis procedure, exporter contracts, worked traces and provenance limitations.
- [Forum mechanics research](research/forum-mechanics.md) — archived gameplay evidence by version and design guidance for an original RPG.
- [Quest Beta 4.4.1 full installer](archive/quest/quest-beta-4.4.1-full-installer.exe) — original NSIS 2.0b3 package, 3,407,566 bytes, from the [March 15, 2007 Internet Archive capture](https://web.archive.org/web/20070315194123id_/http://questrpg.org/download/questfullrt.exe). SHA-256: `423f7e3875b9777244c7c69bce54a82b7b6fe866dc31a4cd059b548c78d92a6c`.
- [`protocol/protocol-notes.md`](protocol/protocol-notes.md) — observed client configuration and protocol clues, with unresolved questions.
- [`scripts/extract_legacy_nsis.py`](scripts/extract_legacy_nsis.py) — lists and selectively extracts payloads from the archived NSIS 2.0b3 installer. Listing is the default; extraction requires explicit `--apply --output-dir` options.
- [`scripts/quest_local_server_probe.py`](scripts/quest_local_server_probe.py) — optional loopback-only TCP/UDP probe for observing client traffic. Capture-only is the default. See [`scripts/README.md`](scripts/README.md) for usage.
- [`scripts/quest_registration_server.py`](scripts/quest_registration_server.py) — local character registration, password setup, sign-in, starter world data, and persistent battle and character progression.
- [`scripts/install_monster_pack.py`](scripts/install_monster_pack.py) — verifies and installs the separate archived Monster Pack.
- [`web/`](web/) and [`scripts/quest_web_gateway.py`](scripts/quest_web_gateway.py) — browser-native prototype and local WebSocket-to-Quest bridge.
- [`scripts/package_quest_web.py`](scripts/package_quest_web.py) — packages the web app and installed assets for static solo play without a game backend.
- [`runbooks/README.md`](runbooks/README.md) — index of client analysis and CrossOver runbooks.

Use Python 3.10 or newer. To see the extractor's options:

```sh
python3 scripts/extract_legacy_nsis.py --help
```

For read-only inspection without executing the installer or writing extracted files:

```sh
python3 scripts/extract_legacy_nsis.py archive/quest/quest-beta-4.4.1-full-installer.exe
```

The package passes its NSIS CRC check. The standard Python `zlib` raw-DEFLATE implementation rejects some Beta 4.4.1 payloads because NSIS 2.0b3 stored blocks omit the standard complemented `NLEN` field. Use `scripts/extract_legacy_nsis.py` as described in [issue #100](runbooks/2026-12-19-issue-100-nsis-client-extraction.md); it supports the normal format and this legacy variant. Extracted `client.exe` must be 4,521,984 bytes with SHA-256 `2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c`. A mismatch or decode error is a blocker, not evidence that the installer is truncated.

### Browser prototype

The web gateway can serve the saved forum at `/forum/` from the same port. Pass `--forum-dir PATH` with the local `wayback-downloads` directory; DocFind must be on PATH for forum search. The static solo package can now include the same saved forum under `/forum/`.

The browser homepage includes descriptive title and social metadata, the canonical Netlify production URL, and public `robots.txt` and `sitemap.xml` files. The static packaging script includes these SEO files. See [the SEO maintenance guidance](AGENTS.md) before changing public metadata or hosting URLs.

Netlify publishes `web/`, including the Llirrem map, tilesheet, character sprite sheet, Slime portrait, 144 Monster Pack portraits, 20 installer illustrations, 238 additional embedded bitmap resources, five map downloads and eight MIDI downloads. The requester confirmed permission to redistribute the first four assets and explicitly requested the added portrait and client artwork galleries. These previews do not add other enemy encounters or the original screens. See the [asset gallery runbook](runbooks/2026-12-19-monster-portrait-gallery.md) and [remaining client assets runbook](runbooks/2026-12-19-remaining-client-assets.md). The requester also authorized public forum posts. The generated forum includes 1,986 text posts in 140 discussions from the latest snapshot, with static board pages, reply links and DocFind search. The forum index follows the archived SMF layout; board descriptions, including the Game Mechanics introduction, remain on their board pages. [`scripts/build_public_forum.py`](scripts/build_public_forum.py) rebuilds `/forum/` from the sanitized, tracked `wayback/forum-source.json`; generated `/web/forum/` output stays ignored. Netlify generates the forum during each build and fails clearly if its source is missing. The layout update is tracked in [issue #221](https://github.com/willjasen/quest-rpg/issues/221). [`netlify.toml`](netlify.toml) watches generator inputs for deploy skips. See [game asset packaging](runbooks/2026-12-19-netlify-game-assets.md), [build-input tracking](https://github.com/willjasen/quest-rpg/issues/106), and [site configuration](https://github.com/willjasen/quest-rpg/issues/105).

#### Solo play

The homepage opens `/forum/` in a new tab. The route works through the gateway with `--forum-dir` or in a static package built with `--forum-dir`. The navigation offers **About**, **Assets**, **Attribution**, and **Forum Archive**, in that order. About opens an overview of the solo prototype; Assets contains the portrait and client artwork galleries; Attribution opens credits and the original-rights disclaimer. The panels open on hover or keyboard/click/tap activation; clicking pins a panel until dismissed with its Close button, Escape or an outside click. Attribution credits the original Quest creators, asset contributors, forum authors and Internet Archive, and states that the maintainer does not own the original rights or grant redistribution permission.

For solo play with the bundled assets and public forum, run `python3 -m http.server 8080 --bind 127.0.0.1 --directory web` and open **http://127.0.0.1:8080/**.

To serve the solo web app and saved forum on one loopback port, run:

```sh
.venv/bin/python scripts/quest_web_gateway.py --assets-dir "/path/to/installed/Quest" \
  --forum-dir "/path/to/wayback-downloads"
```

This uses the installed game assets and local captured forum files. The browser remains solo-only.

Package the web app and saved forum once using the installed Quest assets and local captures. Build dependencies are in `requirements-web.txt`, and the forum index needs DocFind on PATH; players using the resulting website need neither Python nor DocFind.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-web.txt
.venv/bin/python scripts/package_quest_web.py \
  --assets-dir "/path/to/installed/Quest" --forum-dir "/path/to/wayback-downloads" \
  --output-dir dist/quest-web --apply
```

The output directory must be new; omitting `--apply` previews the package without writing. To add forum files to an existing package without overwriting its game files, run `python3 scripts/package_forum_static.py --forum-dir "/path/to/wayback-downloads" --output-dir dist/quest-web --apply`; the package must not already contain `forum/`. Serve the resulting directory with any static HTTP host. For local use:

```sh
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist/quest-web
```

Open **http://127.0.0.1:8080/**, enter a display name, and select **Play solo**. The browser automatically loads the packaged map, tilesheet, generic sprite and optional Slime portrait. The **Monster portrait gallery** browses all 144 bundled portraits; the client artwork gallery previews 20 installer illustrations and 238 ID-labeled embedded bitmaps, and lists five other map files and eight MIDI tracks for download. Those extra maps and tracks are not playable in the web game. Neither gallery enables additional encounters or original client screens. The forum is available at `/forum/`, with a static topic catalog and DocFind search. There is no file picker, account, server database access, WebSocket connection, or game server. Static HTTP hosting is still needed to deliver the files; opening `index.html` via `file://` is not supported. Solo starts with 23 HP; supported progress resumes automatically on reload without showing the startup screen during restoration. Other original assets, forum captures and `dist/` remain outside Git; do not publicly redistribute them without authorization. See the [solo play runbook](runbooks/2026-12-19-browser-solo-play.md).

The browser prototype is solo-only. Hold the arrow keys to walk continuously, or use the on-screen buttons to step. Movement is animated unless reduced motion is enabled, and native blocked tiles reject a step before animation. Solo play shows safe/encounter terrain; completed steps on eligible terrain have a 1-in-90 encounter chance. Town grass tile 146 and paving are safe. Solo attacks, rewards, allocation and defeat exit follow the recovered subset above. Autosave stores the character, position and battle including partial allocations in this browser's local storage. Clearing site data, private browsing or storage restrictions can remove or prevent saves; errors and detected other-tab changes are shown. It is not a native Quest save, backup or cross-device sync.

For focused solo movement, encounters, F02 location transitions, and F03 character/enemy records, see the [Playwright test instructions](scripts/tests/README.md). They use synthetic assets and do not require a Quest installation.

The [Playwright workflow](.github/workflows/playwright.yml) runs the browser suite on Ubuntu 24.04 for opened, updated or reopened pull requests from non-`main` branches targeting `main` only when browser files, tests, forum inputs, relevant scripts or test dependencies change. Documentation-only and workflow-only changes do not trigger it. It checks out the pull request's head commit, not the synthetic merge commit, and does not run on pushes or merges to `main` or on feature-branch pushes without a pull request. It also covers forum search using DocFind and publishes a job summary of step outcomes. For same-repository pull requests, a failed job creates or comments on an open failure issue with links to the pull request, run and head commit. Fork failures remain visible in the pull request check; failure reporting requires issue-write permission and cannot be guaranteed if GitHub cannot start the reporting job.

### Run the local server with Docker Compose

With Docker Engine and the Compose plugin installed:

```sh
docker compose up --build -d
docker compose logs -f quest-server
```

The server listens on TCP port `16161`. Compose publishes it only on host loopback (`127.0.0.1`) by default, and mounts the existing `~/Library/Application Support/Quest RPG Local` directory at `/data`, where `characters.sqlite3` is stored. The container runs as the current macOS user by setting `QUEST_UID` and `QUEST_GID` in a local `.env`; this lets it update the same SQLite database. Create `.env` with `QUEST_UID=501` and `QUEST_GID=20` (or use the values from `id -u` and `id -g`). Set `QUEST_DATA_DIR` to override the database directory. Configure the Quest client to use `127.0.0.1:16161` when the client runs on the same host. To allow clients on another machine, set `QUEST_BIND_ADDRESS=0.0.0.0` and restrict access with the host firewall. Set `QUEST_PORT` to change the host port. Stop the service with `docker compose down`.

### Download an archived website from the Wayback Machine

The downloader image is available through Docker. Its built-in listing API returns HTTP 400 for this forum, so CDX inventory was used to locate the latest usable crawl. The 11 HTML pages from June 2, 2015 are already downloaded locally. To fetch an individual archived page with the pinned image, for example the homepage:

```sh
mkdir -p wayback-downloads/latest/www.questrpg.org/forum
docker run --rm -v "$PWD/wayback-downloads:/downloads" --entrypoint curl docker.io/hartator/wayback-machine-downloader@sha256:9aace3295188e6993d5af0c3487e2167dd2f60106502e942915e2b0ea3d4ed11 -LfsS "https://web.archive.org/web/20150602001907id_/http://www.questrpg.org/forum/" -o /downloads/latest/www.questrpg.org/forum/index.html
```

The previous conversation suggests also researching `quest.dfxwebs.com` because older captures may exist there. See the [Wayback downloader setup runbook](runbooks/2026-12-19-wayback-machine-downloader-docker.md) for details. The downloader image is pinned by digest for repeatable pulls.

The latest usable forum HTML crawl is June 2, 2015. Its 11 pages and indexed thread captures are under `wayback-downloads/latest/www.questrpg.org/forum/`; the thread pass saved 865 pages, skipped 10 existing pages, and recorded 45 failures. Later captures through August 2024 are theme assets. With `--forum-dir`, the web gateway serves the local snapshot at [http://127.0.0.1:8080/forum/](http://127.0.0.1:8080/forum/) and searches at `/forum/topics`. The renderer rewrites original-domain forum links to local routes and maps older path-style board links to available query-style captures. A partial set of earlier pages is kept separately under `wayback-downloads/earlier-2006-2015-partial/`. CDX inventories, manifests, errors, and raw downloads are local under `wayback-downloads/` and ignored by Git. See the [gateway runbook](runbooks/2026-12-19-forum-on-web-gateway.md), [thread capture runbook](runbooks/2026-12-19-capture-wayback-forum-threads.md), and [downloader setup runbook](runbooks/2026-12-19-wayback-machine-downloader-docker.md) for scope and limitations.

The container runs as an unprivileged user. For local password setup, first create a character through the client, then run:

```sh
docker compose exec quest-server python /app/quest_registration_server.py \
  --database /data/characters.sqlite3 --set-password NICKNAME --apply
```

To see the local probe's options:

```sh
python3 scripts/quest_local_server_probe.py --help
```

The probe listens only when explicitly started with `--listen`, and is restricted to a numeric loopback address. It defaults to port `16161` and is intended for authorized local testing.

To create a character in Quest 4.4.1, follow the [local registration runbook](runbooks/2026-11-13-quest-local-registration.md). The client asks for an email address. Use `a@b.invalid` for local registration.

To set a password for an existing character and sign in, follow the [local login runbook](runbooks/2026-11-13-quest-local-login.md).

To install the monster portraits and try a local Slime encounter, follow the [world entry runbook](runbooks/2026-11-13-quest-world-entry.md).

The local server saves reported HP, MP, gold, XP, battle counts, level-up attributes, and skill and spell mastery progress in the character database. The next sign-in loads the saved values. The prototype uses the same Slime encounter at the saved character level. See the [persistence runbook](runbooks/2026-11-13-quest-battle-saves.md) for coverage and limits.

If Quest movement feels slow in CrossOver, see the [movement troubleshooting runbook](runbooks/2026-11-13-quest-slow-movement.md).


## Research caveats

The 4.4.1 version request and acceptance reply have been verified. The chat request was captured from the running client; the server relay framing is covered by loopback tests, but remote-message display still needs confirmation in CrossOver. The registration server uses placeholder stats for race previews. Other version replies come from static analysis. Web features intended to reflect Quest behavior require decompilation of relevant client routines; absent or inconclusive results remain provisional (see the [web feature decompilation policy](runbooks/2026-12-19-web-feature-decompilation-policy.md)). The installed CrossOver client has valid bundled MIDI tracks, and its `config.ini` now sets `sound=1`; playback still needs to be checked after relaunch. The recent protocol playthrough correlated keyboard movement with `39:<x>:<y>:0:1` packets at about half-second intervals, versus a roughly 10.5-second stationary heartbeat; the final two fields and original server handling remain unknown. See the protocol notes for command findings and open questions.
