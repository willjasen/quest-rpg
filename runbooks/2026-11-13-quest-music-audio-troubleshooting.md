# Quest music and audio troubleshooting

## Objective and initial state

Investigate why the Quest Beta 4.4.1 client in CrossOver plays no music. The checkout was clean on `main`, seven commits behind `origin/main`; the CrossOver client was already running during this check.

## Findings

- Fast-forwarded the checkout from `414865e` to GitHub `main` at `50c67ec`.
- The installed `Quest/sounds` folder contains eight MIDI tracks: `CottagesBarracks.mid`, `Field.mid`, `Llirrem.mid`, `Mines.mid`, `NormalBattle.mid`, `PiggysPub.mid`, `PvPBattle.mid`, and `Witch.mid`. `file` identifies each as standard MIDI data.
- The active `config.ini` has `[Misc] sound=0`. This is the strongest lead for music being disabled, but the exact semantics of this setting have not yet been confirmed from the client code or a runtime test.
- macOS reports the built-in MacBook Pro Speakers as the default output. The CrossOver bottle has Wine DirectMusic registrations. Neither observation proves MIDI playback is reaching the speakers.
- The Quest process was still running. No config edits, process termination, or audio-setting changes were made, so the current session was not interrupted.

## Next verification

After closing Quest normally, preserve a copy of `config.ini`, change `[Misc] sound=0` to `sound=1`, then relaunch the client and enter a location with music (for example Llirrem). If music starts, the setting was the cause. If it remains silent, restore the prior config and investigate CrossOver/Wine MIDI output or the client's MIDI API calls. Do not infer an audio fix from the presence of MIDI files alone.

## Result

The tracks are installed and structurally valid; the client configuration points to sound being disabled. The cause is not runtime-confirmed because restarting the active game could interrupt its current session. The next check requires a normal client exit and relaunch.
