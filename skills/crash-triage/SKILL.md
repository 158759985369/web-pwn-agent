# Crash Triage Skill

## Purpose

Normalize how Codex records controlled crashes or failures during native-target analysis.

## Required Inputs

- crash input or reproduction steps;
- logs, debugger trace, or stderr output;
- current `state.md`.

## Minimal Steps

1. Record the triggering input.
2. Capture the observable failure mode.
3. Save backtrace, registers, or error logs when available.
4. Note whether the crash is reproducible.
5. State what the crash does and does not imply.

## Expected Outputs

- crash summary;
- evidence bundle;
- reproducibility note;
- next triage action.

## Record In `state.md`

- crash evidence
- failed attempts
- confidence
- next step

## Stop Conditions

- the crash cannot be reproduced;
- the evidence is too incomplete to support conclusions.
