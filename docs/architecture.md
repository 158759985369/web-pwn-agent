# Architecture

## Repository Structure

The repository is intentionally small and workflow-driven:

- `AGENTS.md` defines project-wide behavior and safety constraints.
- `workflows/` contains execution playbooks.
- `skills/` provides phase-specific guidance for Codex.
- `templates/` keeps state and reporting artifacts consistent.
- `tools/` offers lightweight Python extension points.
- `examples/` explains expected chains without shipping heavy labs.
- `docs/` tells the project story for reviewers.

## Workflow-Driven Design

The prototype centers on a single idea:

`state.md` should be the backbone of every run.

Instead of hiding logic in a large framework, the repository makes the reasoning path visible in markdown:

- what stage we are in;
- what evidence we have;
- why the next transition is justified;
- what artifacts were produced.

## Role Of Skills, Templates, And Tools

- skills shape how Codex should behave in each phase;
- templates make outputs inspectable by humans;
- tools define future integration points for automation.

The Python layer is intentionally light so the workflow remains readable.

## Future Multi-Agent Decomposition

The repository is already arranged so a later orchestrator could assign stages to specialized roles:

- `WebReconAgent`
- `BridgeAnalyzer`
- `PwnTriageAgent`
- `ExploitAgent`
- `VerifierAgent`
- `ReportAgent`

Phase 1 stops at a clear skeleton instead of implementing full orchestration.
