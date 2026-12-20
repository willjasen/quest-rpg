# Issue 104 ranged-runtime verification

## Objective

Determine whether the local Quest 4.4.1 loopback setup can safely force and record a
Throw or Bowshot control-roll failure, including enemy HP, the displayed message,
and battle-control state. Link the result to [issue #95](https://github.com/willjasen/quest-rpg/issues/95).

## Initial state

- The installed Quest client is present in the Quest RPG CrossOver bottle.
- The bottle's `config.ini` points Quest at `127.0.0.1:16161`.
- A local Quest server container is listening on loopback only.
- No Quest/client executable process was running before the verification attempt.
- The static [ranged-attack recovery](2026-12-19-quest-ranged-recovery.md) and
  [issue #102](https://github.com/willjasen/quest-rpg/issues/102) remain the
  evidence sources for the native handler.

## Actions and findings

Verified the loopback endpoint and listener with `grep`, `docker ps`, `lsof`,
and process inspection. The local setup has no live Quest client connection:

```text
config.ini: qms_server=127.0.0.1
config.ini: qms_port=16161
quest-server: 127.0.0.1:16161
```

Attempted to select and run the existing Quest launcher through the observed
CrossOver UI. The native launch action was not confirmed, and CrossOver reported
that its window was on another macOS Space and could not be reached reliably.
No Quest process was subsequently observed.

No client was run, no protocol reply was sent or guessed, no character data or
credentials were exposed, and no database rows were changed.

## Verification result

Runtime verification is blocked in this session. The following acceptance fields
could not be observed:

| Field | Result |
|---|---|
| Technique/skill and player level | Not observed |
| Control-roll outcome | Not observed |
| Enemy HP before/after | Not observed |
| Displayed battle message | Not observed |
| Battle-control state during action | Not observed |

This is a blocker, not evidence that the control-roll miss changes or does not
change enemy HP. The static result remains limited to native instructions:
Throw/Bowshot failure writes zero, but the later ordinary path rewrites the
damage local and subtracts one before its normal miss-text branch.

## Limits and next step

Do not claim runtime behavior from decompilation or a synthetic web fixture.
The next safe run requires a confirmed live Quest process, a loopback-only
login/session, an equipped and observable Throw or Bowshot setup, and one
controlled battle observation. Preserve only a concise, redacted summary:
technique and level, roll outcome, HP before/after, visible message, control
state, and the setup limitations.
