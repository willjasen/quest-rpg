# Diagnose slow movement in CrossOver

The Quest 4.4.1 character felt slower than in earlier play. The signed-in CrossOver client was connected to the existing loopback Docker server. See [world entry](2026-11-13-quest-world-entry.md) and the earlier [movement trace](2026-11-13-quest-protocol-playthrough.md).

- The server's command 39 handler logs position updates without replying. Recent updates during movement arrived roughly 0.40–0.50 seconds apart, similar to the earlier trace. Packet cadence does not measure distance traveled or frame rate.
- A one-second macOS process sample showed the Windows thread spending 71 of 73 samples in the Wine window flush and stretch-blit path. AppKit was also busy converting and drawing images. The Quest bottle had High Resolution Mode enabled and reported 192 DPI. This made the display setting a plausible cause; the sample alone cannot establish its effect on walking speed.
- With the user's approval, switched off High Resolution Mode under CrossOver → Quest RPG → Advanced Settings and accepted the bottle reboot. To undo the change, turn the same switch back on and let CrossOver reboot the bottle again.
- Relaunched Quest after CrossOver finished rebooting the bottle. The switch remained off, the registry reported 96 DPI, and the server accepted sign-in and received fresh movement updates. The user confirmed that turning off the setting restored the expected movement. Leave it off for this bottle unless investigating display scaling again.
