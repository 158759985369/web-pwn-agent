# Web Skill

## Purpose

Guide Codex through conservative Web attack-surface analysis in authorized labs while watching for evidence that can justify a transition into system-side or binary-side analysis.

## Allowed Scope

- authorized CTF targets;
- controlled teaching labs;
- local demo applications;
- explicitly sanctioned internal sandboxes.

Do not use this skill for unauthorized real-world systems.

## Required Inputs

- target URL or captured Web materials;
- authorization note;
- working `state.md`;
- artifact storage path.

## Workflow

1. Confirm scope and write it into `state.md`.
2. Enumerate routes, parameters, auth boundaries, uploads, and exposed assets.
3. Save request/response evidence for meaningful observations.
4. Validate candidate findings conservatively and separate confirmed behavior from suspicion.
5. Check whether the finding creates a bridge condition:
   - RCE;
   - file read;
   - upload-to-parser;
   - SSRF to internal service;
   - source or artifact leak.
6. If a bridge exists, describe the likely downstream target and hand off to bridge analysis.
7. If no bridge exists, stop cleanly and report the reason.

## Expected Outputs

- route and parameter notes;
- validated Web finding or rejected hypothesis;
- saved request/response evidence;
- bridge candidates with confidence labels.

## Evidence Rules

- do not claim a vulnerability without observable behavior;
- record exact requests and responses when possible;
- state uncertainty explicitly;
- avoid escalating severity from fingerprints alone.

## Record In `state.md`

- current phase
- evidence collected
- hypotheses
- actions taken
- failed attempts
- bridge relevance
- next steps

## Escalate Or Stop When

- authorization is missing;
- results are ambiguous or non-reproducible;
- no host-side bridge condition is evidenced.
