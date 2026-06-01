# Phase 3 Development Document

## 1. Purpose

This document defines Phase 3 of the `web-pwn-agent` roadmap.

Phase 1 added a machine-readable state layer.
Phase 2 made the workflow URL-driven by adding:

- strategy selection
- raw Web collection
- evidence extraction
- integration into the existing evidence-driven pipeline

Phase 3 now focuses on turning the current working workflow into a **true agent-ready runtime core**.

The purpose of this phase is to make stage boundaries, input/output contracts, and runtime orchestration explicit enough that later agent decomposition becomes safe and predictable.

## 2. Phase 3 Goal

Phase 3 is complete when the project has:

1. explicit stage contracts
2. explicit stage runner boundaries
3. a more modular orchestrator
4. consistent state and artifact update rules across stages
5. a workflow structure that can later be mapped cleanly to agent roles

In short:

```text
working workflow
  -> contract-driven workflow
  -> agent-ready workflow runtime
```

## 3. Why Phase 3 Matters

The current system already works end to end, but much of its behavior still lives in a single orchestration path.

That is acceptable for an MVP, but not ideal for the next stage of the project.

If future agent roles are introduced too early, before the workflow contracts are made explicit, the result will likely be:

- duplicated assumptions
- unstable inter-stage coupling
- difficult debugging
- inconsistent artifact and state semantics

Phase 3 solves that by standardizing the workflow core first.

## 4. Scope

### 4.1 In Scope

Phase 3 includes:

- defining stage contracts
- defining stage input and output schema boundaries
- refactoring the main workflow into explicit stage runners
- clarifying artifact and state update semantics
- preserving compatibility with the current evidence, bridge, triage, and reporting pipeline

### 4.2 Out Of Scope

Phase 3 does **not** include:

- introducing full multi-agent coordination
- adding concurrency or scheduling
- redesigning bridge analysis logic
- redesigning Pwn triage logic
- broadening scenario coverage yet
- replacing the current state model

The focus is workflow structure, not workflow breadth.

## 5. Current Baseline

At the start of Phase 3, the project already has:

- `state.md`
- `state.json`
- evidence loading and normalization
- URL-driven strategy, collection, and extraction
- evidence-driven bridge analysis
- structured Pwn triage
- final report generation

This means the system already has the right components.

Phase 3 is about making the relationships between those components more explicit and more durable.

## 6. Design Principle

Phase 3 should follow this rule:

```text
every major workflow stage should have a clear contract and a single obvious responsibility
```

That means:

- no hidden cross-stage assumptions
- no stage reaching into another stage’s internal details unnecessarily
- no ambiguous ownership of state transitions

## 7. Target Workflow Model

The runtime should be organized around explicit stages such as:

1. strategy selection
2. collection
3. extraction
4. evidence normalization / evidence preparation
5. bridge analysis
6. Pwn triage
7. reporting

Phase 3 does not need to change the high-level logic order.

It needs to make the stage boundaries formal and reusable.

## 8. Stage Contracts

Phase 3 should define stable contracts for the following stage outputs.

### 8.1 Strategy Plan

Should represent:

- target
- selected profile
- reason
- requested routes
- collection mode
- notes

### 8.2 Collection Summary

Should represent:

- target
- profile
- status
- requests made
- raw artifacts
- notes
- optional error

### 8.3 Evidence Bundle

Should represent:

- target
- scenario hint
- findings
- optional extraction status / error

### 8.4 Bridge Result

Should represent:

- candidates
- selected bridge
- status
- reasoning / reason
- evidence references
- recommended next evidence

### 8.5 Triage Profile

Should represent:

- target kind
- target path or endpoint
- existence
- metadata
- protection summary
- limitations
- recommended next step

### 8.6 Run Summary

Should represent:

- target
- scenario
- bridge status
- state paths
- artifact paths

## 9. Schema Documentation Requirement

Phase 3 should document these stage contracts in a way that later developers can rely on.

Acceptable approaches:

- a dedicated schema documentation file under `docs/`
- or explicit schema dataclasses / typed objects plus accompanying docs

The important thing is that the contracts become stable and obvious.

## 10. Main Runtime Refactor

Phase 3 should refactor `main.py` into clearer stage runners.

Suggested target structure:

- `run_strategy_stage(...)`
- `run_collection_stage(...)`
- `run_extraction_stage(...)`
- `run_evidence_preparation_stage(...)`
- `run_bridge_stage(...)`
- `run_pwn_stage(...)`
- `run_report_stage(...)`

The exact names may vary, but the runtime should clearly show stage decomposition.

## 11. State Update Rules

Each stage should have a clear state responsibility.

Example responsibilities:

### Strategy Stage

- record chosen strategy
- record strategy notes

### Collection Stage

- record collection artifacts
- record collection success or failure

### Extraction Stage

- record extracted evidence artifacts
- record findings count

### Bridge Stage

- record bridge result
- record fail-closed reason if needed

### Pwn Stage

- record triage result

### Report Stage

- record final report artifact

The goal is not to maximize state verbosity.
The goal is to ensure every stage owns a well-defined part of the state transition.

## 12. Artifact Responsibilities

Phase 3 should also make artifact ownership clearer.

Each stage should have obvious artifact outputs:

- strategy stage: optional strategy artifact or notes
- collection stage: raw collection artifacts
- extraction stage: extracted evidence bundle artifact
- bridge stage: bridge analysis artifact
- Pwn stage: triage artifact
- report stage: final report artifact

This will help later agent roles know what they are expected to produce.

## 13. Relationship To Future Agent Roles

Phase 3 should make it obvious how future agent roles map onto the runtime.

Expected later mapping:

- strategy stage -> `WebStrategyAgent`
- collection stage -> `WebCollectorAgent`
- extraction stage -> `EvidenceExtractorAgent`
- bridge stage -> `BridgeAnalyzerAgent`
- Pwn stage -> `PwnTriageAgent`
- report stage -> `ReportAgent`

Phase 3 should not implement those roles fully yet, but the workflow should be shaped so that they can later replace the stage runners cleanly.

## 14. Tests

Phase 3 should preserve existing behavior and, where useful, strengthen runtime structure tests.

Recommended validation focus:

1. success path still works
2. fail-closed path still works
3. URL-driven path still works
4. stage decomposition does not break state consistency
5. artifact outputs remain stable

It is acceptable if some tests remain integration-style rather than purely unit-style, as long as stage behavior remains verifiable.

## 15. Suggested Development Order

Implement Phase 3 in this order:

1. define stage contracts
2. document or encode schema boundaries
3. refactor `main.py` into explicit stage runners
4. clarify state update responsibilities by stage
5. clarify artifact ownership by stage
6. validate current success and fail-closed flows still work

## 16. Deliverables

At the end of Phase 3, the repository should have:

1. an explicit stage-based workflow structure
2. stable stage input/output contracts
3. cleaner runtime boundaries in the orchestrator
4. clear stage-to-state and stage-to-artifact mapping
5. a workflow that is ready for later lightweight agentization

## 17. Success Condition

Phase 3 is successful if the project can honestly be described as:

> a contract-driven, agent-ready workflow core

rather than:

> a working but still tightly-coupled orchestrator script

## 18. Conclusion

Phase 3 is the bridge between:

- a functioning workflow

and:

- a true agent-ready runtime

It is the right stage to complete before introducing explicit multi-role agent wrappers.
