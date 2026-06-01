# Pwn Skill

## Purpose

Guide Codex through basic triage of binaries, parsers, or native services that become reachable through a validated Web-side finding.

## Allowed Scope

- binaries or services obtained from authorized labs;
- artifacts exposed by allowed CTF scenarios;
- local parser or service targets used for teaching.

## Required Inputs

- binary path, service endpoint, or parser sample;
- bridge-analysis notes;
- working `state.md`;
- artifact storage path.

## Workflow

1. Record the exact target object under analysis.
2. Collect basic file or service metadata.
3. Run simple triage steps such as `file`, `strings`, `checksec`, or protocol inspection when available.
4. Note memory-corruption signals, parser complexity, crashability hints, and exploit preconditions.
5. If safe and in scope, gather a crash trace or controlled failure artifact.
6. Draft a minimal exploit direction with explicit assumptions.
7. Hand off to verification or stop if the direction remains speculative.

## Expected Outputs

- binary or service profile;
- protection notes;
- crash notes;
- minimal exploit direction;
- artifact references.

## Evidence Rules

- facts and hypotheses must be separated;
- protection claims should be tool-backed or clearly marked as unavailable;
- exploit direction should be phrased as a draft, not a guarantee.

## Record In `state.md`

- current phase
- binary facts
- protections
- crashability observations
- exploit direction
- failed attempts
- confidence level

## Escalate Or Stop When

- the downstream target cannot be collected or described;
- the evidence is too weak to justify exploit work;
- the environment prevents trustworthy reproduction.
