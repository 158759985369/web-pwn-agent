# Bridge Analysis Workflow

## Scope

Determine whether a validated Web finding credibly exposes a system-side or binary-side target.

## Inputs

- confirmed Web finding;
- saved evidence;
- current `state.md`.

## Prerequisites

- the finding has reproduction steps;
- artifacts from recon or exploit validation are preserved.

## Procedure

1. Describe the Web finding in one factual sentence.
2. Identify the possible downstream target type:
   - local executable;
   - parser or converter;
   - internal service;
   - containerized helper;
   - build artifact or leaked binary.
3. Match the evidence to one or more bridge patterns:
   - RCE or shell execution;
   - file read;
   - upload-to-parser;
   - SSRF to internal service;
   - source disclosure or leaked artifact.
4. Write why the bridge is plausible and what is still uncertain.
5. Reject speculative paths that lack a concrete host-side target.
6. Define the exact handoff object for Pwn triage:
   - binary path;
   - file sample;
   - internal endpoint;
   - protocol clue;
   - crashable input candidate.

## Expected Outputs

- bridge decision;
- likely host-side target;
- evidence summary;
- handoff target for Pwn triage.

## Required `state.md` Updates

- current phase
- bridge hypothesis
- supporting evidence
- unresolved assumptions
- chosen handoff target

## Stop Conditions

- no credible downstream target;
- bridge depends on guesswork;
- evidence contradicts the bridge claim.

## Handoff Conditions

Move to `Pwn Triage` only when the downstream target is concrete enough to inspect or simulate.
