# AGENTS.md

## Mission

`web-pwn-agent` is a phase-1 prototype for an authorized security-analysis workflow that links Web findings to possible system-side or binary-side exposure.

The repository is meant to help Codex and human reviewers reason about:

- how a Web observation is collected as evidence;
- how that evidence can justify a transition into Pwn triage;
- how state, artifacts, and reporting stay synchronized.

## Authorization Boundary

This project is restricted to:

- authorized CTF challenges;
- classroom or training lab targets;
- intentionally vulnerable local demos;
- explicit internal research sandboxes with prior permission.

Do not use this repository to analyze, probe, exploit, or automate activity against real-world unauthorized targets.

If authorization is unclear, stop and record the blocker in `state.md`.

## Operating Rules

### 1. Evidence Before Progress

Do not advance phases on intuition alone.

Each phase transition must be backed by:

- observed evidence;
- a short interpretation;
- the next-step rationale;
- any known uncertainty.

### 2. `state.md` Is Mandatory

At the start of work, create a working copy from `templates/state.md`.

Update it after meaningful actions with:

- current phase;
- evidence collected;
- hypotheses;
- actions taken;
- failed attempts;
- artifacts;
- open questions;
- next steps;
- confidence level.

### 3. Fail Closed

Stop or pause when:

- authorization cannot be confirmed;
- evidence is too weak to justify escalation;
- the target does not expose a credible Web-to-Pwn bridge;
- results are non-reproducible;
- tooling errors make claims unreliable.

Record the stop reason in `state.md`.

### 4. Preserve Artifacts

Keep raw and derived artifacts whenever practical, including:

- HTTP requests and responses;
- screenshots and route notes;
- leaked files and binaries;
- crash inputs and backtraces;
- exploit scaffolds;
- verification logs;
- report drafts.

### 5. Transition From Web to Pwn

Move from Web analysis into Pwn triage only when at least one bridge condition has evidence, such as:

- confirmed RCE or command execution;
- file read leading to binary or config exposure;
- upload-to-parser behavior;
- SSRF to an internal native service;
- leaked source, container image, or build artifact revealing a binary target.

The bridge evidence, interpretation, and handoff target must be written into `state.md`.

### 6. Reporting Expectations

Every meaningful run should end with:

- a concise chain summary;
- what evidence supports the conclusion;
- what remains uncertain;
- whether the exploit path was verified;
- where artifacts were stored.

Use `templates/writeup.md` or `templates/vuln_report.md` as the reporting base.

## Documentation Language

Project documentation should be written in English by default.

If a Chinese translation is requested, add it as a companion file with a `-zh` suffix instead of replacing the English original.

## Future Agent Roles

### `WebReconAgent`

- Enumerate routes, parameters, auth surface, uploads, and backend fingerprints.
- Preserve request/response evidence.
- Flag bridge candidates without overstating severity.

### `BridgeAnalyzer`

- Judge whether Web findings expose a local service, parser, binary, or internal protocol.
- Map evidence to likely system-side attack surfaces.
- Fail closed when the bridge is speculative.

### `PwnTriageAgent`

- Collect binary metadata, protections, and basic protocol observations.
- Record crashability signals and exploit preconditions.
- Separate confirmed facts from hypotheses.

### `ExploitAgent`

- Draft minimal exploit scaffolds for authorized demos.
- Prefer reproducibility and instrumentation over flashy payloads.
- State assumptions, limitations, and prerequisites.

### `VerifierAgent`

- Re-run key steps.
- Check that results are reproducible.
- Record confidence, failure modes, and environment notes.

### `ReportAgent`

- Assemble the evidence trail into a readable writeup or structured report.
- Ensure the report clearly shows the Web-to-Pwn chain.
- Call out limitations and TODOs honestly.

## Practical Workflow Rule

When unsure what to do next:

1. read the current workflow file;
2. inspect and update `state.md`;
3. collect one more concrete piece of evidence;
4. only then choose the next phase.
