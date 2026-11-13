# Enable Quest music

## Objective and initial state

Enable the suspected sound setting in the installed Quest Beta 4.4.1 CrossOver client after the user closed the game. The repository was clean on `main`; `Quest/config.ini` had `[Misc] sound=0` and the original audio investigation is recorded in [Quest music and audio troubleshooting](2026-11-13-quest-music-audio-troubleshooting.md).

## Action

- Confirmed the `client.exe` process had exited before editing.
- Backed up the config to `config.ini.pre-sound-change-20261113` beside the original.
- Changed only `[Misc] sound=0` to `[Misc] sound=1`, preserving the file's other bytes and permissions.

## Verification and remaining work

- Confirmed `config.ini` now contains `[Misc] sound=1`.
- Compared the updated file against the backup with only that setting reversed; all other content matches.
- Music playback is not yet verified. Relaunch Quest and enter Llirrem to check. If still silent, restore the backup and investigate CrossOver's MIDI output path.
