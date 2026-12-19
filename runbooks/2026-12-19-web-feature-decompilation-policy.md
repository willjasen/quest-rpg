# Web feature decompilation policy

## Objective

Require native client evidence before implementing or claiming that a web feature accurately reflects Quest behavior.

## Initial state

The repository already distinguishes verified behavior from provisional browser adaptations and has local Ghidra workflows for decompiling the Quest client. The project instructions did not make relevant client-routine decompilation a prerequisite for web feature fidelity.

## Actions

- Updated `AGENTS.md` to require decompiling relevant Quest client routines before implementing, revising, or claiming fidelity for web features intended to reflect Quest behavior.
- Required documenting the routines, evidence, and limitations; behavior remains explicitly provisional when decompilation is unavailable or inconclusive.
- Added this policy to the root README and runbook index.

## Verification

- `git diff --check` passed.
- Documentation-only change; no code tests or decompilation were run.

## Final state

Web features that model Quest behavior must be grounded in relevant client-routine decompilation to be described as accurate. The policy does not claim that existing provisional web behavior has already been decompiled or validated.
