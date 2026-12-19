# Quest RPG

Tools and research notes for understanding the historical Quest Online client and developing a compatible local server.

## Project status

The repository focuses on recovering archived Windows clients and developing a compatible loopback server. Quest Beta 4.4.1 can pass the version check, register a character in SQLite, set a local password, and sign in. The local server relays in-game chat between concurrently signed-in clients using the observed `1:<message>` request. Server logs include UTC timestamps, label mapped requests, show validated encounter level/distance fields, and omit raw payloads. The [client command map](protocol/client-command-map.md) summarizes action-to-command evidence and unresolved messages. The running client renders Llirrem and the player sprite, allows movement, and can display a local level 1 Slime encounter with the original Monster Pack installed. Character stats and encounter behavior are placeholders; combat results and progression are still under investigation. Recent loopback analysis maps `39` to movement-driven position updates, `95` to encounter requests, and identifies the corpse command family; clan-list and exit-message details remain under investigation.

Read-only disassembly of the installed Beta 4.4.1 client maps the version-reply parser and narrows connection-status callback candidates. The exact SocketWrench event mapping remains unconfirmed.

The archived installer and extracted game binaries are kept outside the repository. The extraction tool inspects the legacy installer without running its code.

## Contents

- [Browse saved forum topics](http://127.0.0.1:8080/topics) — search by title or topic number while the [local archive server](runbooks/2026-12-19-forum-navigation.md) runs. Board links marked [missing] lack a matching local page.
- [Forum mechanics research](research/forum-mechanics.md) — archived gameplay evidence by version and design guidance for an original RPG.
- [`protocol/protocol-notes.md`](protocol/protocol-notes.md) — observed client configuration and protocol clues, with unresolved questions.
- [`scripts/extract_legacy_nsis.py`](scripts/extract_legacy_nsis.py) — lists and selectively extracts payloads from the archived NSIS 2.0b3 installer. Listing is the default; extraction requires explicit `--apply --output-dir` options.
- [`scripts/quest_local_server_probe.py`](scripts/quest_local_server_probe.py) — optional loopback-only TCP/UDP probe for observing client traffic. Capture-only is the default. See [`scripts/README.md`](scripts/README.md) for usage.
- [`scripts/quest_registration_server.py`](scripts/quest_registration_server.py) — local character registration, password setup, sign-in, starter world data, and persistent battle and character progression.
- [`scripts/install_monster_pack.py`](scripts/install_monster_pack.py) — verifies and installs the separate archived Monster Pack.
- [`runbooks/README.md`](runbooks/README.md) — index of client analysis and CrossOver runbooks.

Use Python 3.10 or newer. To see the extractor's options:

```sh
python3 scripts/extract_legacy_nsis.py --help
```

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

The 4.4.1 version request and acceptance reply have been verified. The chat request was captured from the running client; the server relay framing is covered by loopback tests, but remote-message display still needs confirmation in CrossOver. The registration server uses placeholder stats for race previews. Other version replies come from static analysis. The installed CrossOver client has valid bundled MIDI tracks, and its `config.ini` now sets `sound=1`; playback still needs to be checked after relaunch. The recent protocol playthrough correlated keyboard movement with `39:<x>:<y>:0:1` packets at about half-second intervals, versus a roughly 10.5-second stationary heartbeat; the final two fields and original server handling remain unknown. See the protocol notes for command findings and open questions.
