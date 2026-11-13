# Run Quest server with Docker Compose

## Objective

Run the existing Quest 4.4.1 registration, login, and starter world server in a container, keeping database data persistent and the host port loopback-only by default.

## Initial state

- Server was a Python standard-library script with SQLite storage, defaulting to `127.0.0.1:16161` and requiring `--apply` to listen.
- Docker Engine and Docker Compose are available on the development host.

## Actions

- Added a minimal Python 3.12 image that defaults to unprivileged UID 10001 and stores the server database under `/data`.
- Added Compose service `quest-server`, publishing TCP `16161` on `127.0.0.1` by default. It bind-mounts the existing Quest data directory at `/data`; `QUEST_UID`/`QUEST_GID` let the container run as the owner of the SQLite files. `QUEST_DATA_DIR`, `QUEST_BIND_ADDRESS`, and `QUEST_PORT` can adjust the source path and host publication.
- Added `--host` to the server CLI, retaining loopback as its default; the container binds `0.0.0.0` internally so Docker can forward published traffic.
- Documented startup, logs, password setup, persistence, and network exposure in the root README.

## Verification

- Stopped the existing Python server (PID 69624) with SIGTERM and confirmed it exited before Compose startup.
- Started OrbStack and built/launched the Compose service with `docker compose up --build -d`.
- `docker compose config --quiet` succeeds and resolves the existing data directory bind mount, UID/GID `501:20`, and TCP `16161` publication on `127.0.0.1`.
- `docker inspect` confirms the container is running and mounts `/Users/willjasen/Library/Application Support/Quest RPG Local` at `/data`.
- Read-only SQLite `PRAGMA integrity_check` inside the container returned `ok`; existing `characters` and `character_passwords` tables are present.
- Follow-up login troubleshooting found two SQLite files: `characters.sqlite3` contains `LoopHero` and its password record; `quest.sqlite3` is a separate empty database. The initial Compose command selected the empty file. Updated the image to open `/data/characters.sqlite3`.
- Rebuilt and restarted Compose with the corrected database path. Read-only checks inside the running container returned SQLite integrity `ok`, found `LoopHero`, and confirmed a password record exists.
- `docker compose ps` reports the service up and `lsof` confirms OrbStack owns the host listener on `127.0.0.1:16161`.
- `python3 scripts/quest_registration_server.py --help` succeeds and shows the explicit bind host option.
- `git diff --check` succeeds.

## Final state

- Quest server is running in OrbStack Compose against `/Users/willjasen/Library/Application Support/Quest RPG Local/characters.sqlite3`. The separate empty `quest.sqlite3` file was left untouched. No character rows or passwords were changed during verification.

## Recovery

Run `docker compose down` to stop and remove the container/network; the host database directory remains in place.
