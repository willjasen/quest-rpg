# Quest MIDI playback debug

## Objective and initial state

Continue investigating silent music after `[Misc] sound=1` was set in the CrossOver client. The user reported no music after relaunch; the UI showed the character in Llirrem. The config backup and initial investigation are documented in [Enable Quest music](2026-11-13-enable-quest-music.md) and [Quest music and audio troubleshooting](2026-11-13-quest-music-audio-troubleshooting.md).

## Findings

- Confirmed the installed `config.ini` still has `sound=1`; the original backup remains beside it.
- A UTF-16 string scan of `client.exe` found the MCI commands `TYPE SEQUENCER ALIAS MIDINR` and `PLAY MIDINR`, plus the Llirrem MIDI path. The app uses Windows MCI sequencing for music.
- The bottle has `mciseq.dll`, `midimap.dll`, and Wine's CoreAudio driver; the registry maps the MCI `Sequencer` type to `mciseq.dll`. Presence of these components does not prove a MIDI device is selected or that a track played.
- CrossOver's logged launch was configured with `+mci,+mciseq,+midi,+midimap,+coreaudio`. It reached a one-copy warning on the first attempts. The captured logs show `close` calls but no MCI `open` or `play`; they do not establish a MIDI output failure because the track never reached a logged playback attempt.
- Cleared the diagnostic Wine process for the Quest bottle after the warning. No `client.exe` process remained at the end of this check. CrossOver's audio panel could not be inspected successfully.

## Result and next step

The `sound=1` change did not restore music. The likely fault remains between the game triggering MCI playback and CrossOver's MIDI synth, but the present logs do not isolate it. Relaunch exactly one Quest client from CrossOver. If the one-copy warning returns, use CrossOver Task Manager to close any stale Quest process, then run once with the same targeted logging. Capture the first `open`/`play` command and its MCI result before changing MIDI output settings.
