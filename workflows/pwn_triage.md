# Pwn Triage Workflow

## Scope

Initial triage of an exposed binary, parser, or native service that was surfaced through the Web layer.

## Inputs

- binary, parser sample, crash input, or internal service endpoint;
- bridge-analysis notes;
- working `state.md`.

## Prerequisites

- downstream target has been identified;
- authorized handling of the binary or service is allowed.

## Procedure

1. Record the exact object under analysis.
2. Collect basic metadata:
   - architecture;
   - file type;
   - size;
   - hashes if useful.
3. Check protections or note why protection checks are unavailable.
4. Inspect strings, usage hints, protocol clues, or parser expectations.
5. If safe and appropriate, collect a crash or controlled failure artifact.
6. Classify the likely vulnerability family and exploit prerequisites.
7. Keep speculative exploit claims out of the facts section.

## Expected Outputs

- binary or service profile;
- protection notes;
- crashability observations;
- tentative exploit direction.

## Required `state.md` Updates

- current phase
- binary facts
- actions taken
- failed attempts
- exploit direction candidates

## Stop Conditions

- no binary or service object can be inspected;
- evidence does not support deeper native analysis;
- tooling errors invalidate conclusions.

## Handoff Conditions

Move to exploit scaffolding only when the vulnerability direction is plausible and documented.
