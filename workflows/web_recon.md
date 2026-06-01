# Web Recon Workflow

## Scope

Authorized Web-side reconnaissance that prepares later validation and bridge analysis.

## Inputs

- target URL or captured app materials;
- authorization notes;
- working `state.md`.

## Prerequisites

- scope confirmed;
- recon storage path prepared.

## Procedure

1. Record the target, environment, and authorization scope in `state.md`.
2. Enumerate routes, parameters, verbs, and observable auth boundaries.
3. Identify file upload points, admin features, debug routes, and exposed static assets.
4. Look for SSRF candidates, file read indicators, source leak hints, and backend fingerprints.
5. Save request/response evidence for each meaningful observation.
6. Separate confirmed facts from guesses.

## Focus Checklist

- route discovery
- parameter discovery
- authentication surface
- upload points
- SSRF candidates
- source leak candidates
- backend fingerprinting

## Expected Outputs

- route inventory;
- observed parameters;
- auth surface notes;
- candidate bridge points;
- artifact references.

## Required `state.md` Updates

- evidence collected
- hypotheses
- actions taken
- open questions
- next step

## Stop Conditions

- no authorized access path;
- no observable application behavior;
- evidence quality too low to support any candidate.

## Handoff Conditions

Move to `Web Exploit` only if at least one candidate has enough evidence to validate directly.
