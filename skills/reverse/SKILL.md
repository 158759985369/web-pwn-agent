# Reverse Skill

## Purpose

Support light reverse-engineering steps when the Pwn phase needs structure recovery, parser understanding, or symbol-level context.

## Required Inputs

- binary or library path;
- question to answer;
- current `state.md`.

## Minimal Steps

1. Define the specific reverse-engineering question.
2. Inspect metadata, strings, imports, and obvious routines.
3. Capture only the observations needed to unblock Pwn triage or verification.
4. Record confidence and open questions.

## Expected Outputs

- focused code-path notes;
- parser or protocol hints;
- unanswered reverse questions.

## Record In `state.md`

- reverse question
- observations
- artifacts
- open questions

## Stop Conditions

- analysis drifts into broad unscoped reversing;
- the answer is not needed for the current exploit chain.
