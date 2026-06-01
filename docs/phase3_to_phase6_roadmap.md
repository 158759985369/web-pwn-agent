# Phase 3 To Phase 6 Roadmap

## 1. Purpose

This roadmap defines the next major stages after the completion of:

- Phase 1: machine-readable state layer
- Phase 2: URL-driven collection, extraction, strategy selection, and workflow integration

The purpose of these later phases is to move the project from a working URL-driven workflow prototype toward:

- an agent-ready workflow core
- a lightweight multi-agent execution model
- broader scenario coverage
- stronger runtime and evaluation maturity

## 2. Current Starting Point

At the beginning of this roadmap, the project already supports:

- structured evidence input
- URL-driven raw collection
- evidence extraction
- evidence normalization
- evidence-driven bridge analysis
- structured Pwn triage
- fail-closed workflow behavior
- synchronized `state.md` and `state.json`
- a minimal upload-to-parser demo

This means the project already has a functioning end-to-end workflow.

The next phases should focus on turning that workflow into a more modular, more agent-ready, and more extensible system.

## 3. Phase 3: Agent-Ready Workflow Contracts

### Goal

Turn the current working workflow into a stable stage-based runtime that can later be decomposed into agents without changing the underlying reasoning model.

### Core Work

- define stable stage input/output contracts
- make stage boundaries explicit
- refactor orchestration into stage runners
- standardize artifact and state update behavior
- preserve compatibility with current bridge and triage logic

### Expected Result

The project becomes a true agent-ready workflow core rather than a single evolving script.

## 4. Phase 4: Lightweight Agentization

### Goal

Wrap the stage-based runtime into explicit agent roles while keeping execution simple and mostly sequential.

### Core Work

- introduce role-level agent wrappers
- define agent responsibilities explicitly
- keep `state.json` as the shared machine-readable state source
- let an orchestrator invoke role-based units in sequence

### Candidate Roles

- `WebStrategyAgent`
- `WebCollectorAgent`
- `EvidenceExtractorAgent`
- `BridgeAnalyzerAgent`
- `PwnTriageAgent`
- `ReportAgent`

### Expected Result

The project begins to behave like a multi-role analysis system rather than only a stage pipeline.

## 5. Phase 5: Scenario Expansion

### Goal

Expand beyond the current upload-to-parser story and support a broader set of Web-to-Pwn transition patterns.

### Priority Scenario Families

- `ssrf_to_internal_service`
- `file_read_to_artifact_target`
- `source_disclosure_to_native_surface`
- `web_rce_to_local_binary`

### Core Work

- add raw material examples
- add extraction rules
- add bridge coverage
- add structured triage continuity
- add success / weak / fail-closed validation cases

### Expected Result

The system becomes scenario-diverse rather than demo-specific.

## 6. Phase 6: Scheduler, Concurrency, Recovery, Evaluation

### Goal

Move the system from a controlled staged pipeline into a more operational runtime suitable for broader case execution and future agent coordination.

### Core Work

- add a lightweight scheduler
- support concurrent case execution
- support candidate-level parallel analysis where appropriate
- improve recovery and replay capabilities
- improve evaluation and benchmark coverage
- strengthen run artifact indexing and reproducibility

### Expected Result

The project starts looking less like a prototype workflow and more like a usable runtime system.

## 7. Recommended Execution Order

Proceed in this order:

1. Phase 3
2. Phase 4
3. Phase 5
4. Phase 6

Do not skip Phase 3.

Phase 3 is the layer that makes later agentization and runtime maturity much safer.

## 8. Strategic Guidance

### Do First

- lock workflow contracts
- preserve stable machine-readable state
- protect evidence-driven reasoning

### Avoid Too Early

- overly autonomous agent behaviors
- broad fuzzing logic
- uncontrolled crawling
- aggressive refactors across every module at once

### Why

The current project’s strength is not “maximum autonomy.”
Its strength is:

- evidence-first transitions
- fail-closed discipline
- explainability
- reproducible artifacts

These strengths should remain intact through later phases.

## 9. Long-Term End State

By the end of these phases, the project should be able to:

- accept a target URL
- select a testing strategy
- collect raw Web materials
- extract structured evidence
- evaluate Web-to-Pwn bridge justification
- run downstream structured Pwn triage when justified
- stop safely when evidence is insufficient
- preserve machine-readable and human-readable state
- generate final reports
- support agent role decomposition cleanly

## 10. Summary

This roadmap is intended to move the project from:

```text
working URL-driven workflow prototype
```

to:

```text
agent-ready, scenario-extensible, runtime-capable analysis system
```

The next immediate step in that journey is Phase 3.
