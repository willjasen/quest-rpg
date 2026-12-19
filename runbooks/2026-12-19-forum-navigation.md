# Browse archived forum topics

The [original preview](2026-12-19-serve-wayback-forum-locally.md) returned 404 for topic 3485. The [download](2026-12-19-capture-wayback-forum-threads.md) includes its board listing but neither page of posts. The saved CDX inventories contain no matching URL. Wayback availability returned empty results for both linked paths and the first query URL. A fresh CDX request returned a temporary outage page.

The previous helper looked up filenames, so it also missed threads saved as message links and previous/next captures. Use post permalinks and the selected page number to identify those captures.

## Operation

From the navigation worktree on this Mac, run `python3 scripts/serve_forum.py ../quest-rpg-wayback/wayback-downloads --apply`. For other checkouts supply the path containing the latest snapshot. Omit `--apply` for an inventory. The server reads both saved hostnames, prefers the latest files for duplicate paths and includes the earlier partial snapshot. It selects the capture with the most posts for each topic page. This combines dates and can still omit individual posts.

The server replaced the temporary helper on 127.0.0.1 port 8080. Open [the catalog](http://127.0.0.1:8080/topics) and search by title or number. Missing pages return 404 with navigation. A saved message URL that contains only other posts in the same topic displays a warning. Stop with Ctrl+C and restart after downloading more captures. For rollback, stop this process and run `python3 /tmp/quest_wayback_local_server.py` if the previous helper is still available.

## Verification

All 191 catalog page links across 140 topics and all 27 mechanics references served post markup. Searching for observed found Observed Formulas. Topic 3485 displayed its title and the missing page explanation. No new posts were recovered for it.
