# Wayback Machine Downloader with Docker

## Objective

Set up the MacBook to download an archived site with the Wayback Machine Downloader container, saving files under this project while excluding them from Git.

## Initial state

- The project already uses Docker Compose for its local Quest server.
- Docker Engine 29.8.2 and Compose 5.5.0 are available.
- The user opened the conversation in Chrome; it identifies `http://www.questrpg.org/forum/` as the forum, recommends the 2006–2015 period, and notes older captures may exist under `quest.dfxwebs.com`.

## Actions

- Added a Compose service under the `wayback` profile so ordinary `docker compose up` does not start the downloader.
- Pinned `hartator/wayback-machine-downloader` to manifest digest `sha256:9aace3295188e6993d5af0c3487e2167dd2f60106502e942915e2b0ea3d4ed11` and mapped output to `./wayback-downloads`.
- Added `wayback-downloads/` to `.gitignore` and documented preview and download commands in the root README.
- The container's old snapshot listing request returned HTTP 400 for the forum. Queried the Internet Archive CDX API instead and saved its JSON index to `wayback-downloads/quest-forum-cdx-2006-2015.json` (1127 lines, 157265 bytes). The ignored folder also holds any future downloaded site content.
- The official Docker Hub instructions describe `--list` as a JSON listing without downloads and `--directory` as the output selector. The project's Docker Hub image metadata reports a last update almost nine years ago, so it is pinned for repeatability but remains an old upstream image.

## Usage

Preview forum candidates first:

```sh
WAYBACK_URL=http://www.questrpg.org docker compose --profile wayback run --rm --entrypoint wayback_machine_downloader wayback-downloader http://www.questrpg.org --from 2006 --to 2015 --only /forum/ --list --directory /downloads
```

Download after reviewing the list, removing `--list`:

```sh
WAYBACK_URL=http://www.questrpg.org docker compose --profile wayback run --rm --entrypoint wayback_machine_downloader wayback-downloader http://www.questrpg.org --from 2006 --to 2015 --only /forum/ --directory /downloads
```

Optional downloader flags can follow the URL, for example `--all-timestamps`. Files are written to `wayback-downloads/` and ignored by Git. The image's entrypoint/argument handling is inconsistent under Compose `run`, so these commands explicitly invoke its downloader binary to keep the URL first and the output directory fixed.

## Verification

- Pulled the image successfully on this MacBook; the local image is Linux/AMD64 and its content ID matches the pinned digest.
- Ran the container's `--help` and confirmed support for `--directory`, `--list`, time bounds, and other documented options.
- `docker compose config --quiet` and the profile-enabled equivalent both pass when `WAYBACK_URL` is set.
- The downloader container started and accepted the invocation, but its `--list` request failed with HTTP 400.
- `curl -fsSG https://web.archive.org/cdx/search/cdx` with forum prefix, status 200, and date range filters succeeded and returned 1127 lines of JSON. This is an inventory only; no archived pages or assets have been downloaded.
- `git check-ignore` confirms the saved inventory and future site content are excluded from Git.

## Final state and remaining work

The Docker workflow is configured for the Quest forum. Its built-in listing mode failed, but a CDX inventory was saved locally to `wayback-downloads/quest-forum-cdx-2006-2015.json`. No archived page payloads have been downloaded. Consider the supplementary `quest.dfxwebs.com` domain after reviewing the forum index. No archive content is tracked or committed.

## Recovery

The setup adds no long-running service. Remove the `wayback` service and its README/runbook entries to revert the configuration. Local downloaded files remain in the ignored `wayback-downloads/` directory and can be removed separately when no longer needed.
