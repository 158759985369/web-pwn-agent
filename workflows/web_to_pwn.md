# Web To Pwn Workflow

## Scope

Top-level end-to-end playbook for authorized `Web -> Pwn` analysis in labs, demos, and CTF environments.

## Inputs

- authorized target scope;
- target URL or service entrypoint;
- challenge notes or lab description;
- working copy of `state.md`.

## Prerequisites

- authorization confirmed;
- environment notes recorded;
- artifact storage location chosen;
- initial target assumptions written into `state.md`.

## Stage 1. Web Recon

### Evidence Required To Enter

- valid authorized target scope;
- reachable HTTP(S) surface or captured application materials.

### Actions

- enumerate routes, parameters, auth surfaces, and uploads;
- fingerprint backend technologies conservatively;
- identify leak, SSRF, file-read, and RCE candidates;
- record raw requests, responses, and route notes.

### Artifacts

- request/response captures;
- screenshots;
- endpoint inventory;
- backend fingerprints;
- recon notes.

### Fail-Closed Conditions

- target is unreachable and no offline material exists;
- authorization cannot be confirmed;
- findings are only guesses without observable evidence.

### `state.md` Updates

- current phase: `Web Recon`
- evidence collected
- actions taken
- open questions
- next step decision

## Stage 2. Web Exploit

### Evidence Required To Enter

- at least one concrete candidate from recon;
- request pattern or behavior worth validating.

### Actions

- validate the candidate conservatively;
- reproduce the behavior with minimal assumptions;
- distinguish confirmed behavior from side effects or noise;
- capture exact reproduction steps.

### Artifacts

- proof requests;
- responses or screenshots;
- payload notes;
- reproduction logs.

### Fail-Closed Conditions

- the candidate cannot be reproduced;
- signals are ambiguous and unsupported;
- exploitation would exceed authorized scope.

### `state.md` Updates

- confirmed finding or failed hypothesis
- failed attempts
- confidence level
- bridge relevance

## Stage 3. Bridge Analysis

### Evidence Required To Enter

- a confirmed or strongly evidenced Web finding with possible downstream impact.

### Actions

- decide whether the finding exposes a local service, binary, parser, or privileged execution path;
- map Web evidence to a likely host-side target;
- identify the expected input path into that target;
- reject speculative bridges.

### Artifacts

- bridge reasoning notes;
- file paths, internal endpoints, or process clues;
- leaked binaries, configs, or source artifacts.

### Fail-Closed Conditions

- no credible host-side target can be identified;
- the bridge depends only on intuition;
- downstream surface cannot be scoped.

### `state.md` Updates

- current phase: `Bridge Analysis`
- bridge hypothesis
- supporting evidence
- chosen handoff target
- unresolved assumptions

## Stage 4. Pwn Triage

### Evidence Required To Enter

- identified binary, parser, native service, or crashable input surface.

### Actions

- collect binary metadata and protections;
- inspect input format and reachable code paths at a high level;
- gather crash evidence if safe and authorized;
- classify likely vulnerability family and exploit preconditions.

### Artifacts

- binary metadata;
- `checksec` output or stub note;
- protocol/input notes;
- crash files and backtraces.

### Fail-Closed Conditions

- binary/service cannot be obtained or described well enough;
- no evidence suggests a memory-safety or native parsing path;
- crash evidence is missing and hypotheses remain too weak.

### `state.md` Updates

- current phase: `Pwn Triage`
- binary facts
- protections
- crashability notes
- exploit direction candidates

## Stage 5. Exploit Development

### Evidence Required To Enter

- a scoped target surface with plausible exploit direction;
- enough triage data to justify scaffold work.

### Actions

- draft a minimal exploit scaffold;
- keep assumptions explicit;
- prefer reproducible steps over deep optimization;
- log environment dependencies and blockers.

### Artifacts

- scaffold script or pseudocode;
- payload samples;
- instrumentation notes;
- constraints list.

### Fail-Closed Conditions

- exploit direction is still speculative;
- required primitives are unsupported by evidence;
- environment mismatch prevents honest validation.

### `state.md` Updates

- exploit direction
- assumptions
- failed attempts
- current confidence

## Stage 6. Verification

### Evidence Required To Enter

- exploit scaffold or replayable proof path.

### Actions

- re-run key steps in a clean sequence;
- note what was reproduced and what was not;
- capture logs, outputs, and environment details;
- write a confidence statement.

### Artifacts

- rerun logs;
- verification notes;
- packaged reproduction materials.

### Fail-Closed Conditions

- result cannot be reproduced;
- outputs conflict with earlier claims;
- environment prerequisites are undocumented.

### `state.md` Updates

- verification result
- reproducibility notes
- limitations
- final confidence

## Stage 7. Report

### Evidence Required To Enter

- enough evidence to explain the chain honestly, even if exploitation is partial.

### Actions

- summarize the Web finding;
- explain the bridge into Pwn;
- describe binary triage and exploit direction;
- cite artifacts and limitations;
- choose writeup or structured vulnerability report format.

### Artifacts

- final writeup;
- vulnerability report;
- artifact index;
- experiment table.

### Fail-Closed Conditions

- report claims exceed the evidence;
- artifact references are missing;
- unresolved uncertainty is hidden.

### `state.md` Updates

- final status
- artifact locations
- remaining open questions
- recommended next actions

## Handoff Rules

- `Web Recon` to `Web Exploit`: only on a concrete candidate.
- `Web Exploit` to `Bridge Analysis`: only on confirmed or strongly evidenced findings.
- `Bridge Analysis` to `Pwn Triage`: only on a credible exposed host-side target.
- `Pwn Triage` to `Exploit Development`: only on a plausible vulnerability direction.
- `Exploit Development` to `Verification`: only on replayable steps.
- `Verification` to `Report`: always include limitations and confidence.
