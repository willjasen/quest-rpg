# Web town reference

## Objective and initial state

Use the supplied original-client town screenshot to improve the browser view built in the [web character and encounter runbook](2026-11-13-web-character-encounter.md). The web client previously started in the center of the map and ignored the first byte of each map record, causing some objects to render as incorrect tiles.

## Actions and findings

- Compared the screenshot with the installed Llirrem map and tilesheet without copying game assets or the screenshot into Git. A visual match placed the screenshot near map coordinate 98, 101; this is a reference position, not evidence of the original spawn position.
- For the installed Llirrem map, visible landmarks match `first byte * 255 + second byte` as a one-based tilesheet index. For example, `[1, 27, 0]` maps to crate tile 282 and `[1, 75, 0]` to door tile 330. The third byte is zero throughout the observed map. Its meaning and whether other maps follow the same encoding remain unconfirmed; nonzero values are rejected rather than guessed.
- Updated the browser decoder and adjusted the 17-by-12-tile viewport, player placement, and initial facing to approximate the screenshot. Arrow keys now work without first focusing the map, while text input retains its normal behavior.

## Verification

- Signed in with a disposable character against a separate local test server. The browser displayed the screenshot-matched town area with the door and crates rather than the previous incorrect tiles.
- Verified that an arrow key changes the local position and that the same key in the chat input does not move the map.
- The live LoopHero database and running browser sessions were not changed. The updated static files are served by the existing local gateway; a browser reload is needed to load them.

## Remaining work

The original spawn position, map record semantics beyond the observed values, collision, synchronized movement, interactions, and combat remain unresolved. The browser view is still a prototype, not a playable replacement.
