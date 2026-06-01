# URL-Driven Input Phase 2D Development Document

## 1. Purpose

This document defines Phase 2D of the URL-driven workflow expansion for `web-pwn-agent`.

Phase 2A introduced deterministic raw Web collection.
Phase 2B introduced structured evidence extraction from those raw artifacts.
Phase 2C introduced strategy selection for deciding how to begin testing a target URL.

Phase 2D is the stage that **integrates those pieces into the main workflow**.

Its purpose is to turn:

```text
target URL
  -> strategy
  -> raw collection
  -> evidence extraction
  -> evidence-driven workflow
```

into a single coherent run path inside the project’s main execution model.

This is the phase that should make the project meaningfully closer to:

> “give it a website and let it begin testing”

## 2. Phase 2D Goal

Phase 2D is complete when the system can:

1. accept a target URL and a URL-driven execution mode
2. choose a strategy
3. run raw collection
4. extract structured evidence
5. feed that evidence into the current normalization / bridge / triage workflow
6. preserve state and artifacts through the whole chain
7. validate both success and fail-closed URL-driven runs

In short:

```text
URL
  -> strategy
  -> collection
  -> extraction
  -> bridge
  -> optional triage
  -> state/report
```

## 3. Why Phase 2D Matters

Before Phase 2D, the repository may already contain:

- a collection layer
- an extraction layer
- a bridge layer
- a triage layer

but those parts still risk existing as partially separate capabilities.

Phase 2D is the stage that turns them into a **single workflow path**.

Without this integration, the project still behaves more like:

- a set of connected modules

than:

- a true URL-driven analysis workflow

## 4. Scope

### 4.1 In Scope

Phase 2D includes:

- integrating Phase 2C strategy selection into the main run flow
- integrating Phase 2A collection into that flow
- integrating Phase 2B evidence extraction into that flow
- feeding extracted evidence into the existing bridge and Pwn triage pipeline
- persisting state and artifacts across the end-to-end URL-driven run
- validating success and fail-closed behavior

### 4.2 Out Of Scope

Phase 2D does **not** include:

- redesigning evidence schema
- redesigning bridge rules
- redesigning Pwn triage
- adding browser automation
- adding multi-agent parallel scheduling
- adding broad exploratory crawling

This phase is about workflow integration, not major architecture expansion.

## 5. Current Baseline Assumptions

By the time Phase 2D begins, the repository is assumed to already have:

- `state.md`
- `state.json`
- `tools/web_collector.py`
- `tools/evidence_extractor.py`
- `tools/evidence_normalizer.py`
- `tools/bridge_analyzer.py`
- `tools/pwn_tools.py`
- `tools/state_manager.py`
- `main.py`

This phase should **reuse** those parts, not replace them.

## 6. Core Design Principle

Phase 2D should preserve this separation:

```text
strategy -> collection -> extraction -> workflow reasoning
```

That means:

- do not collapse strategy selection into collection code
- do not collapse extraction into bridge analysis
- do not bypass the existing evidence-driven bridge workflow

Integration should be explicit and layered.

## 7. Main Architectural Change

The main orchestrator should gain a new URL-driven execution path.

Before Phase 2D, the main flow is primarily:

```text
external evidence input
  -> normalize
  -> bridge
  -> triage
  -> report
```

After Phase 2D, it should also support:

```text
target URL
  -> choose strategy
  -> collect raw artifacts
  -> extract evidence
  -> normalize evidence
  -> bridge
  -> triage
  -> report
```

## 8. Orchestrator Entry Design

Phase 2D should not replace the current evidence-driven entrypoint.

Instead, it should add a URL-driven mode alongside it.

Recommended approaches:

### Option A: New CLI flag

Examples:

- `--auto-collect`
- `--strategy-profile`

### Option B: Implicit URL-driven mode

If `--target` is provided with no `--input-evidence`, the orchestrator may choose the URL-driven path by default.

Recommended Phase 2D choice:

- prefer **explicit** URL-driven mode using an `--auto-collect` flag

This keeps Phase 2D easier to reason about and easier to validate.

## 9. Suggested CLI Additions

Recommended new CLI parameters:

- `--auto-collect`
  Explicitly enable URL-driven collection mode
- `--strategy-profile`
  Optional explicit strategy hint, for example:
  - `upload_demo`
  - `basic_http`

Existing parameters should remain usable:

- `--target`
- `--scenario`
- `--strict-fail-closed`
- `--run-name`
- `--output-dir`

## 10. URL-Driven Workflow Path

Suggested Phase 2D URL-driven path:

1. parse CLI arguments
2. build run context
3. initialize `state.md` and `state.json`
4. choose collection strategy
5. run collection
6. persist collection summary as an artifact
7. run evidence extraction
8. persist extracted evidence as an artifact
9. normalize the extracted evidence bundle
10. continue into the current bridge analysis flow
11. continue into Pwn triage only if bridge is selected
12. generate final report

## 11. New Intermediate Artifacts

Phase 2D should make the URL-driven path visible by saving intermediate artifacts.

Recommended new artifact names:

- `collection_summary.json`
- `extracted_evidence.json`

These should live under the current run’s `artifacts/` directory.

This is important because it preserves the exact transition from:

- raw collection
- to evidence extraction
- to bridge analysis

## 12. State Integration

Phase 2D should preserve the current state model while extending it with lightweight URL-driven context.

Recommended state additions or updates:

- record which strategy was selected
- record that raw collection completed
- record that evidence extraction completed
- record the artifact paths of:
  - collection summary
  - extracted evidence bundle

This does not necessarily require new top-level state fields if the same information can be expressed cleanly through:

- evidence
- actions
- artifacts
- next steps

Avoid overcomplicating the state schema in this phase.

## 13. Error Handling

Phase 2D should fail clearly and in a layered way.

Examples:

### Strategy failure

- unsupported profile hint
- invalid strategy configuration

### Collection failure

- unreachable target
- request failure
- missing demo input file

### Extraction failure

- malformed raw artifact
- unsupported response structure

### Workflow continuation failure

- bridge result cannot be evaluated because evidence bundle is invalid

The orchestrator should preserve partial artifacts whenever possible and record the failure path in state.

## 14. Fail-Closed Behavior

Phase 2D should preserve the existing fail-closed design.

That means:

- if extraction yields no useful findings, the workflow may still continue into bridge analysis, but bridge should fail closed
- if bridge fails, no meaningful Pwn triage should occur
- if collection fails before usable evidence exists, the workflow should stop safely and explain why

## 15. Integration With Existing Functions

The new URL-driven path should reuse existing modules rather than duplicate their logic.

Suggested relationships:

- `web_strategy.py`
  choose strategy
- `web_collector.py`
  collect raw materials
- `evidence_extractor.py`
  turn raw artifacts into evidence
- `evidence_normalizer.py`
  normalize extracted evidence
- existing bridge flow
  continue unchanged

This should make Phase 2D mostly an orchestration task, not a reinvention task.

## 16. Validation Cases

Phase 2D should be validated with at least the following cases.

### Case A: URL-Driven Upload Demo Success

Input:

- local demo URL
- auto-collect enabled
- strategy selects `upload_demo`

Expected:

- raw collection runs
- extracted evidence bundle created
- bridge selected
- Pwn triage runs
- state and final report created

### Case B: URL-Driven Upload Demo Weak

Input:

- local demo URL
- auto-collect enabled
- strategy selects `upload_demo`
- weak path collection is included

Expected:

- raw collection runs
- weak extracted evidence bundle exists
- bridge fails closed for the weak-only path if evaluated independently

### Case C: Basic HTTP Baseline

Input:

- reachable endpoint
- strategy selects `basic_http`

Expected:

- raw collection runs
- extracted evidence bundle contains empty findings or no bridge-relevant findings
- workflow stops safely before meaningful triage

### Case D: Unreachable URL

Input:

- non-listening local address

Expected:

- strategy may still choose a profile
- collection fails
- failure is preserved in artifacts/state
- no fake evidence is generated

## 17. Suggested Development Order

Implement Phase 2D in this order:

1. add URL-driven mode selection in `main.py`
2. connect strategy selection
3. connect raw collection
4. save collection summary artifact
5. connect evidence extraction
6. save extracted evidence artifact
7. feed extracted evidence into the existing normalization and bridge path
8. validate success and failure flows
9. update README if the URL-driven mode becomes user-facing

## 18. Deliverables

At the end of Phase 2D, the repository should have:

1. a usable URL-driven workflow mode
2. strategy -> collection -> extraction integration
3. saved intermediate collection and extraction artifacts
4. end-to-end validation of at least one success path and one fail-closed path

## 19. Success Condition

Phase 2D is successful if a user can do something meaningfully closer to:

```text
give the system a website URL
  -> it begins testing in a controlled way
  -> it continues the existing evidence-driven workflow
```

without needing to manually prepare the evidence bundle first.

## 20. Conclusion

Phase 2D is the step that closes the gap between:

- component-level URL-driven capabilities

and:

- a real integrated URL-driven workflow

It is the phase that should allow the project to say, more honestly than before:

> “Give the system a website, and it can begin testing.”
