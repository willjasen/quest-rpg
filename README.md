# Quest RPG

Tools and research notes for understanding the historical Quest Online client and developing a compatible local server.

**Rights and purpose:** Quest and its assets belong to their respective rights holders; the repository owner does not own those rights. Historical information and materials are included for research, education, and preservation of a legacy game that is no longer online. Inclusion and these purposes do not grant a license or permission to redistribute them.

## Project status

The repository focuses on recovering archived Windows clients and developing a compatible loopback server. Quest Beta 4.4.1 can pass the version check, register a character in SQLite, set a local password, and sign in. The local server relays in-game chat between concurrently signed-in clients using the observed `1:<message>` request. Server logs include UTC timestamps, label mapped requests, show validated encounter level/distance fields, and omit raw payloads. The [client command map](protocol/client-command-map.md) summarizes action-to-command evidence and unresolved messages. The running client renders Llirrem and the player sprite, allows movement, and can display a local level 1 Slime encounter with the original Monster Pack installed. Character stats and encounter behavior are placeholders; combat results and progression are still under investigation. Recent loopback analysis maps `39` to movement-driven position updates, `95` to encounter requests, and identifies the corpse command family; clan-list and exit-message details remain under investigation.

Read-only disassembly of the installed Beta 4.4.1 client maps the version-reply parser and narrows connection-status callback candidates. The exact SocketWrench event mapping remains unconfirmed.

A local Ghidra exporter now covers 69 encounter, combat, progression, restart, character-record, rendering, world-rule and building-service candidates, with incoming/global-reference reports, a metadata-backed main-form method-slot report and assembly-backed annotations. Recovery establishes conditional escape, HP-scaled attacks, distinct Unarmed/weapon formulas and skill-hit multipliers. Enemy attacks have a 95% mitigation cap, separate rounding and sequential miss/Parry/Dodge checks. Sleep-backed turn gauges favor the enemy when both are ready, unlike the prototype's fixed alternation. The configured battle delay defaults to a requested 2 milliseconds; gauge thresholds and actual elapsed pacing remain unresolved. See the [initial assessment](runbooks/2026-12-19-quest-decompilation.md), [combat recovery](runbooks/2026-12-19-quest-combat-decompilation.md), [attack recovery](runbooks/2026-12-19-quest-attack-recovery.md) and [enemy-turn recovery](runbooks/2026-12-19-quest-enemy-turn-recovery.md).

[Progression recovery](runbooks/2026-12-19-quest-progression-recovery.md) identifies XP/gold rewards, level thresholds, five-point allocations capped at three per stat, and defeat penalties. The level check reuses the XP reward after crediting it; that native quirk is recorded rather than normalized. [Restart recovery](runbooks/2026-12-19-quest-restart-recovery.md) identifies client-local HP/MP restoration on the defeat-exit path reached by "Leave Area", plus allocation erasure at two setup paths. Final persistence and complete restart timing remain unresolved.

Analysis-only numeric signatures and two return-flow annotations improve selected pseudocode, not all VB6 arithmetic or control flow. This is not recovered buildable source or a complete combat specification. A [solo-mode update](runbooks/2026-12-19-solo-recovered-rules.md) applies the recovered Unarmed combat, defensive checks, initiative, fleeing, rewards, allocation and defeat-exit rules to JavaScript. Native gauge timing, skill training, equipment, spells, statuses and exact numeric compatibility are still unimplemented; the Rust/WASM migration remains paused.

The [Quest Beta 4.4.1 full installer](archive/quest/quest-beta-4.4.1-full-installer.exe) is preserved unmodified in this repository; extracted game binaries and assets remain outside Git. See [installer provenance and inspection](runbooks/2026-12-19-quest-installer-archive.md).

An early browser-native prototype implements a town view of Llirrem with a generic client sprite and grass-triggered Slime battles. **Solo play** runs entirely in JavaScript/HTML Canvas with automatically loaded static assets, no account, and no Quest server or gateway. It now earns session-only XP/gold, applies the recovered level-check quirk, offers five allocation points capped at three per stat, and restores HP/MP only when leaving a defeat. Allocation raises maximum HP/MP without healing current values. Escape can fail and give the Slime a turn; the third attempt succeeds. Stable records give the solo starter and Slime explicit provenance and selection boundaries; their 23/0/1 HP-MP-stat and 5/1 HP-power values remain documented fixtures, not recovered native defaults. Alternating 550ms turns and spawn also remain provisional. Movement now rejects the native Standard2 blocked tiles; solo encounters use the native eligible tiles and default 1-in-90 chance. Town grass tile 146 is not eligible, and the manual button cannot bypass that restriction. These are tile rules, not a recovered geographic town boundary; see [world collision recovery](runbooks/2026-12-19-world-collision-recovery.md). **Connected play** retains the previous fixed-damage local battles, character creation, sign-in, starter HP display and chat through the loopback-only gateway. No WASM is used. The map and sprite use installed assets; the optional Slime portrait comes from the Monster Pack. All solo progression resets on reload and is not synchronized or durably saved. The original UI is not implemented. Server race previews and enemy support remain explicitly bounded.

Solo entrances now open named panels for the recovered Armory, Barracks, Witch and Mining destinations. Other native entrance-action tiles offer an explicitly unresolved building panel. Explicit entering/open/exiting/idle transition state clears held and queued movement, blocks movement and manual encounters while open, and prevents duplicate entry. Returning preserves the browser entrance position and character state; this return position is a placeholder, not a recovered native exit coordinate. [Building services recovery](runbooks/2026-12-19-building-services-recovery.md) resolves the native handlers: Armory requests store data, Barracks opens the clan log (not an established training service), Witch offers appearance changes, and Mining delegates to The Mines setup. Public VB6 method names survive, and four known world methods cross-check the derived private slots. Trading, clan services, appearance changes, mining rewards, interior maps and native exit-coordinate conversion are **not implemented**. Stock, purchase rules and server-side approval cannot be invented from the recovered client UI. See also [building entry recovery](runbooks/2026-12-19-building-entry-recovery.md).

[Native movement decompilation](runbooks/2026-12-19-f01-native-movement-decompilation.md) traces the raw movement loop and map-record probe. Native code consumes a random draw for every unblocked probe before checking encounter terrain; the browser currently draws only on eligible tiles. Its `Timer3` caller has a [20 ms design-time interval](runbooks/2026-12-19-f01-timer-interval.md) and [direct enable/disable references](runbooks/2026-12-19-f01-timer-runtime.md). The probe reads PictureBox [Width and Height](runbooks/2026-12-19-f01-buffer-properties.md); their runtime values, indirect timer overrides, actual callback timing and exact coordinate conversion remain unresolved.

## Contents

- [Browse saved forum topics](http://127.0.0.1:8080/topics) — search post text, titles and topic numbers with the [local DocFind preview](runbooks/2026-12-19-forum-docfind.md). Board links marked [missing] lack a matching local page.
- [`docs/README.md`](docs/README.md) — remaining-feature roadmap with 19 issue-linked implementation plans, dependencies, recovery gates and acceptance criteria.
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

The package passes its NSIS CRC check, but the extractor cannot currently decode its `client.exe`; this does not establish that the archive is truncated. See the [recovery findings](runbooks/2026-11-13-quest-client-reverse-engineering.md).

### Browser prototype

The Wayback snapshot described below also uses port 8080. If it is running, choose another port (for example 8083) for the static host or pass `--port 8083` to the gateway; do not start two services on the same address.

#### Solo play

The homepage links to the [June 2, 2015 Forum Archive](https://web.archive.org/web/20150602001907/http://www.questrpg.org/forum/).

Package the web app once using the installed Quest assets. Build dependencies are in `requirements-web.txt`; Python and those packages are not needed by players using the resulting website.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-web.txt
.venv/bin/python scripts/package_quest_web.py \
  --assets-dir "/path/to/installed/Quest" --output-dir dist/quest-web --apply
```

The output directory must be new; omitting `--apply` previews the package without writing. Serve the resulting directory with any static HTTP host. For local use:

```sh
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist/quest-web
```

Open **http://127.0.0.1:8080/**, enter a display name, and select **Play solo**. The browser automatically loads the packaged map, tilesheet, generic sprite and optional Slime portrait. There is no file picker, account, database access, WebSocket connection, or game server. Static HTTP hosting is still needed to deliver the files; opening `index.html` via `file://` is not supported. Solo starts with 23 HP; movement and battles reset on reload. Original assets and `dist/` are excluded from Git; do not publicly redistribute them without authorization. See the [solo play runbook](runbooks/2026-12-19-browser-solo-play.md).

#### Connected play

Start the Quest server first using Docker Compose below or the [local registration runbook](runbooks/2026-11-13-quest-local-registration.md), then in a separate terminal run (use a stable Python release such as 3.13 if your default is experimental):

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-web.txt
.venv/bin/python scripts/quest_web_gateway.py --assets-dir "/path/to/installed/Quest"
```

Replace the asset path with the installed Quest directory containing `maps/llirrem.qmp` and `graphics/standard2.bmp`; these files are not included in the repository. The gateway also reads the generic sprite from that directory's `client.exe` when present. To display the Slime portrait, install the Monster Pack as described in the [world entry runbook](runbooks/2026-11-13-quest-world-entry.md). Without `--assets-dir`, sign-in still works but the map cannot load. Open **http://127.0.0.1:8080/** and select **Connect to local server**; no game connection is opened until you choose connected play. Register in the browser, then set the character's password with the local server command below before signing in. The local server discards the registration email and does not issue passwords. Use only a password dedicated to this local prototype: the legacy Quest connection is unencrypted and this gateway is not designed for remote or public deployment. The gateway connects only to `127.0.0.1:16161` and listens only on `127.0.0.1:8080`; use `--port` or `--quest-port` to change those ports. Stop it with Ctrl+C.

In either mode, hold the arrow keys to walk continuously, or use the on-screen buttons to step. Movement is animated unless reduced motion is enabled, and native blocked tiles reject a step before animation. Solo play shows safe/encounter terrain; completed steps on eligible terrain have a 1-in-90 encounter chance, and Find encounter is available only there. Town grass tile 146 and paving are safe. Connected play retains its provisional 12% grass chance and unrestricted manual encounter button. Solo attacks, rewards, allocation and defeat exit follow the recovered subset above; connected battles retain fixed 2/1 damage. Reloading discards local changes.

For focused solo movement, encounters, F02 location transitions, and F03 character/enemy records, see the [Playwright test instructions](scripts/tests/README.md). They use synthetic assets and do not require a Quest installation.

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

The latest usable forum HTML crawl is June 2, 2015. Its 11 pages and indexed thread captures are under `wayback-downloads/latest/www.questrpg.org/forum/`; the thread pass saved 865 pages, skipped 10 existing pages, and recorded 45 failures. Later captures through August 2024 are theme assets. The local snapshot is served at [http://127.0.0.1:8080/](http://127.0.0.1:8080/) while its loopback-only Python server is running. That server rewrites original-domain forum links to local routes and maps older path-style board links to the available query-style captures. A partial set of earlier pages is kept separately under `wayback-downloads/earlier-2006-2015-partial/`. CDX inventories, manifests, errors, and downloaded content are local under `wayback-downloads/` and ignored by Git. See the [thread capture runbook](runbooks/2026-12-19-capture-wayback-forum-threads.md), [local serving and link runbook](runbooks/2026-12-19-serve-wayback-forum-locally.md), and [downloader setup runbook](runbooks/2026-12-19-wayback-machine-downloader-docker.md) for scope and limitations.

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
