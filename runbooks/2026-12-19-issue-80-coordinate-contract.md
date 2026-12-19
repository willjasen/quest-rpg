# Issue 80 coordinate contract

## Objective and initial state

Trace native coordinate indexing and state a usable numeric contract for F01 and dependent features. The browser already rejects an unchanged destination at a map edge and blocks listed Standard2 tiles before movement. This task does not authorize native execution. Earlier [world collision](2026-12-19-world-collision-recovery.md) and [F01 recovery](2026-12-19-f01-world-movement-recovery.md) establish the existing behavior.

## Evidence and contract

The unmerged [F01 native movement research](https://github.com/willjasen/quest-rpg/pull/48) records a static decompilation of the matching Beta 4.4.1 client. Its position setter entries `0x486B10` and `0x486B40` store raw single-precision X and Y. Location exit initializes tile dimensions to 32; movement `0x4B6DC0` applies signed one-unit deltas on each unblocked probe, for up to four iterations per invocation. This does not establish one browser tile per invocation.

Probe `0x4B6FB0` computes two components using VB `__vbaFpI2`, then a row-major index. In symbolic form, with raw position `(X,Y)`, proposed delta `(dX,dY)`, PictureBox Width `W`, Height `H`, and initialized tile dimensions `TW=TH=32`:

```
column = FpI2((-X + FpI2(W / 2) - dX + 16) / TW)
row    = FpI2((-Y + FpI2(H / 4) - dY + 16) / TH)
index  = column + mapWidth * row
```

`FpI2` is a signed 16-bit conversion, not JavaScript `floor`. The previously inspected runtime import uses nearest/even rounding under its recorded default control word. Half boundaries, overflow/error handling, and whether the control word changes at a probe remain unverified. The code's inner Width and Height conversions mean those values must not be silently treated as fractional pixels. The `_PictureBox` interface identifies getter slots `0x80` and `0x88` as Width and Height, distinct from ScaleWidth and ScaleHeight. The control is inferred to be `pbDoubleBuffer` through the form-slot mapping. Its design-time bounds decode to 6240 by 5895 twips, but they are not runtime getter measurements. Form activation writes those properties; subsequent writes, parent scaling, unit mode and actual getter values remain unresolved.

Map loading reads per-map width and height and stores records in row-major order starting at VB index 1; tile IDs decode as `firstByte * 255 + secondByte`. The current browser loader reads each map's header width and height and uses zero-based `tiles[y * width + x]`. A native probe index cannot be used as a browser array offset until the one-based array behavior, control values and coordinate origin are established. Negative raw restart values `(-2890,-3036)` are established setter inputs, not a verified browser spawn. No rule here justifies mapping them to browser `(98,101)`.

## Browser boundary and verification

Browser coordinates are integer tile indices with `0 <= x < map.width` and `0 <= y < map.height`. A requested step outside this rectangle clamps to the current position and returns before animation, mutation or encounter draw. A blocked destination returns through the same guard. Keyboard and direction buttons use the shared `requestStep`/`startStep` path. This is an explicit browser contract; native out-of-map behavior has not been recovered.

Added a Playwright regression for all four edges through both input methods. The focused test passed, and the full `web/tests` suite passed 15 tests after installing the pinned Playwright and web dependencies in a temporary environment. An initial full run failed because `aiohttp` was missing; installing `requirements-web.txt` resolved it. The tests use synthetic assets and do not establish native parity. No Quest client was run, no server/protocol changes were made, and no paused work was modified.

## Remaining work

Trace all runtime Width/Height writes and scale modes, establish getter values and signed conversion boundaries, and reconcile native one-based map indexing with raw-coordinate origin on each map. Only then replace provisional browser spawn or cadence. Preserve blocking and encounter guards throughout.
