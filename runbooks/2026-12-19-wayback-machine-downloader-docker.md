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
- After the user narrowed scope to the newest forum version, queried 2015–2026 captures. The latest usable forum HTML crawl is June 2, 2015; a 2017 session-bearing board URL redirects to the site root. Captures after the forum crawl are theme assets (latest observed August 2024).
- Downloaded the 11 pages from the June 2, 2015 crawl through the pinned Docker image's `curl`, using archive replay URLs formed from each CDX timestamp and original URL. Saved them under `wayback-downloads/latest/www.questrpg.org/forum/`. Verified page titles include the homepage, six boards, the topic “We should rally a revival,” and three utility pages.
- Kept the partial payloads from the initial 2006–2015 attempt under `wayback-downloads/earlier-2006-2015-partial/` so they remain distinct from the latest crawl. That directory contains 46 files; the download attempt encountered 286 archive errors. A later all-URL attempt was stopped after connection refusals. Both directories and manifests are ignored by Git.
- The official Docker Hub instructions describe `--list` as a JSON listing without downloads and `--directory` as the output selector. The project's Docker Hub image metadata reports a last update almost nine years ago, so it is pinned for repeatability but remains an old upstream image.

## Usage

Use the pinned Docker image's bundled `curl` for replay URLs from the CDX manifest. The replay form is `https://web.archive.org/web/TIMESTAMPid_/ORIGINAL_URL`; write each response under `wayback-downloads/latest/`. For the current latest usable forum crawl, its 11 pages are already saved locally.

## Verification

- Pulled the image successfully on this MacBook; the local image is Linux/AMD64 and its content ID matches the pinned digest.
- Ran the container's `--help` and confirmed support for `--directory`, `--list`, time bounds, and other documented options.
- `docker compose config --quiet` and the profile-enabled equivalent both pass when `WAYBACK_URL` is set.
- The downloader container started and accepted the invocation, but its built-in `--list` request failed with HTTP 400.
- `curl -fsSG https://web.archive.org/cdx/search/cdx` with forum prefix, status 200, and date range filters succeeded. The June 2, 2015 query returned 11 page URLs.
- `git check-ignore` confirms the saved inventory and future site content are excluded from Git.

## Final state and remaining work

The latest usable forum crawl has been downloaded: 11 HTML pages from June 2, 2015, plus 18 later theme assets retrieved during the broader attempt. These files are under `wayback-downloads/latest/`. Partial earlier pages are separate under `wayback-downloads/earlier-2006-2015-partial/`. The latest crawl manifest and CDX indexes are local and ignored. Earlier versions, missing forum pages, and the supplementary `quest.dfxwebs.com` domain remain for later research. No archive content is tracked or committed.

## Recovery

The setup adds no long-running service. Remove the `wayback` service and its README/runbook entries to revert the configuration. Local downloaded files remain in the ignored `wayback-downloads/` directory and can be removed separately when no longer needed.
