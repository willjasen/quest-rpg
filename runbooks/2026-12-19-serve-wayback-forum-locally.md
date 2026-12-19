# Serve the Wayback forum locally

## Objective

Keep forum navigation inside the local archived copy and make the downloaded thread pages browsable for game-mechanics research. Archive contents remain local and ignored by Git.

## Initial state

- The indexed thread downloader completed in `quest-forum-thread-downloader`: 865 pages downloaded, 10 already existed, and 45 captures failed.
- Archived HTML contains absolute links to `www.questrpg.org`; some old board links use path-style URLs while this crawl saved query-style URLs.
- The existing temporary Python server serves the snapshot on `127.0.0.1:8080`.

## Actions

- Updated the running local Python server helper in `/tmp/quest_wayback_local_server.py` to rewrite original-domain links as local paths and map old path-style board URLs to corresponding local query-style captures. Rewriting occurs while serving; downloaded HTML is unchanged.
- Kept binding limited to `127.0.0.1:8080`.

## Verification

- The Bugs link from the archived homepage opened `http://127.0.0.1:8080/forum/index.php/board,4.0.html`, displayed the Bugs board, and stayed on loopback.
- `curl` returned HTTP 200 for the Bugs route and a downloaded thread route; the Bugs page title was `Bugs`.
- The downloader log reported `COMPLETE: {:existing=>10, :downloaded=>865, :failed=>45} of 920 indexed thread pages`.

## Final state and remaining work

The local server is available at [http://127.0.0.1:8080/](http://127.0.0.1:8080/) while its process is running. The 45 failed captures may be absent from the local copy; consult the ignored error log before any retry. The server helper is temporary under `/tmp`, so it will need to be recreated if removed or after a restart.

## Recovery

Stop the local server with Ctrl+C in its Terminal session. The local downloaded content remains in the Git-ignored `wayback-downloads/` directory.
