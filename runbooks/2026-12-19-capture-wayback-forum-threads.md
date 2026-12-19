# Capture Wayback forum threads

## Objective

Download indexed Quest forum thread pages for historical game-mechanics research, keep all archive content local and ignored by Git, and expose progress in OrbStack.

## Initial state

- The latest usable forum crawl pages (June 2, 2015) are saved under `wayback-downloads/latest/`.
- The combined CDX manifests contain 920 topic-page URLs across 135 distinct thread IDs.
- The local snapshot server runs on loopback at `http://127.0.0.1:8080/`.

## Actions

- Created `wayback-downloads/quest-forum-thread-manifest.json` from the latest-per-URL CDX inventory. The 920 entries include message anchors and paginated thread pages, not just one page per topic.
- Started the pinned Wayback Docker image as the named container `quest-forum-thread-downloader`. Its stdout reports each URL and progress, so OrbStack's Logs view shows live download activity. The container mounts `wayback-downloads/`; output files land under `latest/` and existing files are skipped.
- Updated the local loopback server's route mapping to locate downloaded thread pages stored under either archived hostname directory.

## Verification

- OrbStack shows `quest-forum-thread-downloader` running with live progress lines.
- The saved thread manifest contains 920 URLs and 135 topic IDs.
- Before this run, a path-style thread page and the latest query-style thread page both returned HTTP 200 from the local server with their archived page titles.
- At the latest checkpoint, the container had processed 62/920 entries: 53 newly saved, 8 already present, and 1 HTTP 503 recorded. The container remains active; inspect its live logs in OrbStack for the final counts.

## Final state and remaining work

Thread capture is in progress. Failures are recorded in `wayback-downloads/quest-forum-thread-download-errors.jsonl` for later retry. The local server continues serving newly downloaded files while its Python process remains running. All manifests, error records, and archive content are ignored by Git.

## Recovery

Use OrbStack's Stop action for `quest-forum-thread-downloader`, or run `docker stop quest-forum-thread-downloader`. Captured files remain on disk and a later run skips existing nonempty files. The local web server can be stopped with Ctrl+C in its Terminal session.
