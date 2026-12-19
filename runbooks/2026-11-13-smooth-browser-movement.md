# Smooth browser movement

## Objective and initial state

Make movement in the browser's local Llirrem view feel smoother than instant tile jumps. The [town view](2026-11-13-web-town-reference.md) still uses a provisional starting location and has no collision, synchronization, or persistent movement.

## Actions

- Animate the camera linearly across each 32-pixel tile over 180 ms using `requestAnimationFrame`; keep tile coordinates integral and draw an extra row and column while scrolling. Cycle the generic character's walking frames and return to the idle frame between steps.
- Keep walking while an arrow key is held. A quick turn or button click during a step is queued, with at most one pending step. Clear held input when focus moves to text fields, the browser loses focus, or the page becomes hidden.
- Respect the browser's reduced-motion preference by keeping the same step timing but showing discrete positions. Arrow keys in text fields remain available for editing.

## Verification

- Used a disposable character and separate local server. During one rightward step, the browser showed a position between the two tile coordinates before reaching exactly the next tile.
- Held an arrow key across multiple steps, released it, confirmed movement stopped, and confirmed arrow keys in the chat input did not move the map.
- Checked a queued turn, map-edge behavior, focus-loss cleanup, and reduced-motion behavior with controlled animation timestamps.
- The live character database was not changed. The live gateway serves the updated static files after a browser reload.

## Remaining work

Movement remains local and unsaved. Original collision rules, world synchronization, and interactions still require investigation; the 180 ms step duration is a prototype choice, not a recovered original-client timing.
