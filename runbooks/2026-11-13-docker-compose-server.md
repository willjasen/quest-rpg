# Run Quest server with Docker Compose

## Objective

Run the existing Quest 4.4.1 registration, login, and starter world server in a container, keeping database data persistent and the host port loopback-only by default.

## Initial state

- Server was a Python standard-library script with SQLite storage, defaulting to `127.0.0.1:16161` and requiring `--apply` to listen.
- Docker Engine and Docker Compose are available on the development host.

## Actions

- Added a minimal Python 3.12 image running as UID 10001 and persisting `/data`.
- Added Compose service `quest-server`, publishing TCP `16161` on `127.0.0.1` by default. `QUEST_BIND_ADDRESS` and `QUEST_PORT` can adjust host publication.
- Added `--host` to the server CLI, retaining loopback as its default; the container binds `0.0.0.0` internally so Docker can forward published traffic.
- Documented startup, logs, password setup, persistence, and network exposure in the root README.

## Verification

- `docker compose config --quiet` succeeds and resolved configuration publishes TCP `16161` on `127.0.0.1` with the named `quest-data` volume.
- `python3 scripts/quest_registration_server.py --help` succeeds and shows the explicit bind host option.
- `git diff --check` succeeds.
- Container build/start and a client connection check could not run: Docker CLI reports it cannot connect to the OrbStack Docker socket at `/Users/willjasen/.orbstack/run/docker.sock`.

## Final state

- Compose files and documentation are ready on branch `codex/quest-docker-compose`; actual image execution awaits an available Docker daemon.

## Recovery

Run `docker compose down` to stop and remove the container/network while preserving the database volume. `docker compose down -v` removes the volume and stored characters.
