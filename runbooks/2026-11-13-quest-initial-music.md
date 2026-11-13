# Quest initial music investigation

## Objective and initial state

Find why Quest Beta 4.4.1 in CrossOver does not play town music on initial login, though the user reports battle music after encountering a monster and town music after fleeing. The installed client has `[Misc] sound=1`; earlier audio checks are in [Quest music and audio troubleshooting](2026-11-13-quest-music-audio-troubleshooting.md) and [Enable Quest music](2026-11-13-enable-quest-music.md), and the server's startup exchange is described in [Quest world entry](2026-11-13-quest-world-entry.md).

## Findings

- The user's sequence confirms that the MIDI path and music files work during gameplay: encounter starts music and fleeing returns to town music. This supersedes the earlier report of total silence; the prior `sound=0` setting was changed to `sound=1` before this observation.
- Static inspection of the installed `client.exe` found MCI sequencer strings (`TYPE SEQUENCER ALIAS MIDINR`, `PLAY MIDINR`) and the local track mapping strings `Town Center`, `\\sounds\\Llirrem.mid`, `OnMap`, `\\sounds\\Field.mid`, `Forest`, and `\\sounds\\NormalBattle.mid`. References in the executable's `.text` section include the Llirrem and battle track strings, and the track-selection helper is near VA `0x468a60`.
- The evidence narrows the failure to the initial map-music path in the client: music begins after a gameplay transition that returns to the town track, while initial map display does not start it. Static analysis and the user's observation do not establish the exact initialization condition or prove that a particular server reply controls it.
- The local server replies with world data and a MOTD that opens the map; no documented protocol message selects a MIDI track or invokes the client's local music helper. A guessed message would risk changing unsupported protocol behavior. No server-side code change was made.
- The issue is therefore narrowed to a likely client-side missed initial map-music trigger, but a safe executable patch or source-level fix has not been established. A battle/flee transition currently restores town music as a workaround.

## Verification and remaining work

- Reviewed the current server startup handler, protocol notes, previous audio runbooks, and the installed client's static strings and code references.
- User-reported gameplay sequence is the runtime evidence; no second client was launched and no test suite was run.
- Issue [#9](https://github.com/willjasen/quest-rpg/issues/9) is updated with the narrowed finding and linked to the existing diagnostic PR [#8](https://github.com/willjasen/quest-rpg/pull/8). Playback on initial startup remains unresolved. A client-side runtime trace or a safely verified executable patch is needed for a complete fix.
