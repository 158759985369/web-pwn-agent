# Web-Pwn Agent Project Handoff Plan

## 1. Project Mission

`web-pwn-agent` is an evidence-driven workflow prototype for **authorized Web-to-Pwn security analysis**.

The project is not intended to be a fully autonomous exploit platform. Its purpose is to make the analysis path from Web-side observations to possible downstream native targets:

- executable
- explainable
- stateful
- artifact-backed

The long-term vision is to evolve this workflow into an agent-ready and later multi-agent-capable system.

## 2. What The Project Is Trying To Do

The core problem the project addresses is:

> When a Web-side observation exists, how do we decide whether it justifies transition into downstream Pwn-side analysis?

The workflow is designed to:

1. collect or receive Web-side materials
2. convert those materials into structured evidence
3. perform bridge analysis
4. enter structured Pwn triage only when the bridge is justified
5. fail closed when evidence is insufficient
6. preserve both machine-readable and human-readable state
7. produce final human-facing reports

## 3. Current System Capabilities

The current project already supports a working MVP-style pipeline:

1. structured evidence input
2. evidence normalization
3. evidence-driven bridge analysis
4. structured downstream Pwn triage
5. fail-closed behavior
6. synchronized state output:
   - `state.md`
   - `state.json`
7. final reporting

There is also a minimal local upload-to-parser demo that validates:

- success bridge path
- weak-evidence fail-closed path

## 4. Current Architecture

High-level runtime flow:

```text
input evidence
  -> evidence normalization
  -> bridge analysis
  -> bridge selected OR fail closed
  -> optional Pwn triage
  -> report generation
  -> state and artifact persistence
```

Current major modules:

- `main.py`
  Workflow orchestrator
- `tools/evidence_loader.py`
  Load external evidence files
- `tools/evidence_normalizer.py`
  Normalize evidence bundles
- `tools/bridge_analyzer.py`
  Evidence-driven bridge candidate evaluation
- `tools/pwn_tools.py`
  Structured downstream target triage
- `tools/report_generator.py`
  Human-facing report output
- `tools/state_manager.py`
  Synchronized `state.md` and `state.json` management

## 5. Current State Layer

Phase 1 of the agent-ready upgrade is complete.

The project now maintains both:

- `state.md` as the human-readable workflow record
- `state.json` as the machine-readable workflow state source

This is important because future agent roles should consume `state.json`, not parse markdown directly.

Important note for future work:

> Existing historical run directories under `runs/` may include older outputs created before `state.json` was introduced. Those legacy run folders should not be used as the baseline for current capability checks.

Use:

- current code
- current tests
- newly generated runs

as the baseline.

## 6. Current Demo Status

The repository already includes a minimal local demo under:

- `examples/demo_upload_to_native_parser/`

This demo provides:

- a local Flask upload service
- a parser-like downstream processor
- generated raw response artifacts
- generated evidence bundles
- success and weak execution paths

The demo currently proves:

- collection-ready local target behavior
- evidence-driven bridge selection
- fail-closed workflow stopping
- Pwn triage on justified downstream targets
- run-state and final-report generation

## 7. Long-Term Target

The long-term target is no longer just:

> give the system structured evidence and let it analyze

The target has evolved into:

> give the system a website and let it begin testing

This implies a staged roadmap:

1. URL-driven raw material collection
2. raw material to evidence extraction
3. evidence-driven workflow continuation
4. later agent decomposition

## 8. Current Development Strategy

Do **not** jump directly into a complex multi-agent system yet.

The project is currently following a safer staged strategy:

### Completed

- MVP P0
- minimal demo
- agent-ready Phase 1 machine state layer

### Current Next Step

- Phase 2A: URL-driven raw Web collection
- Phase 2B: raw material to structured evidence extraction

### Later Steps

- integrate URL-driven collection into the main orchestrator
- expand coverage beyond the current upload demo
- move toward agent-ready stage contracts
- eventually decompose stage runners into agent roles

## 9. Immediate Development Focus

The immediate development focus is **Phase 2B**.

That means:

> Take raw Web collection artifacts produced by Phase 2A and convert them into structured evidence bundles compatible with the current workflow.

This phase should not:

- redesign bridge logic
- redesign Pwn triage
- rewrite the orchestrator
- mix collection and extraction into one opaque layer

## 10. What Phase 2B Is Expected To Produce

Phase 2B should add:

- `tools/evidence_extractor.py`

It should:

1. accept Phase 2A collection output
2. read raw request/response artifacts
3. inspect raw response content
4. derive structured findings
5. output an evidence bundle that can be consumed by the existing normalization and bridge pipeline

The extractor should be compatible with:

- `tools/evidence_normalizer.py`
- `tools/bridge_analyzer.py`
- the existing `main.py` evidence-driven workflow

## 11. Rules For The Next Window

The next development window should follow these rules:

1. Do not re-implement Phase 1 state-layer functionality.
2. Do not alter the state model unless strictly necessary for Phase 2B.
3. Do not redesign bridge analysis.
4. Do not redesign Pwn triage.
5. Keep 2B limited to raw material -> structured evidence transformation.
6. Preserve compatibility with existing evidence bundle schema.

## 12. Important Existing Documents

The most relevant documents for the next window are:

- `docs/mvp_p0_development.md`
- `docs/minimal_demo_development.md`
- `docs/agent_ready_phase1_state_layer.md`
- `docs/url_driven_phase2a_web_collection.md`
- `docs/url_driven_phase2b_evidence_extraction.md`

The next window should focus primarily on:

- `docs/url_driven_phase2b_evidence_extraction.md`

## 13. Recommended Handoff Message

Suggested message for the next development window:

> The current project already has a working MVP, a minimal upload-to-parser demo, evidence-driven bridge analysis, structured Pwn triage, and an agent-ready Phase 1 state layer (`state.md` + `state.json`).  
> Your task is **not** to re-implement those pieces.  
> Your task is to implement **Phase 2B**, as described in `docs/url_driven_phase2b_evidence_extraction.md`: convert Phase 2A raw collection artifacts into structured evidence bundles that fit the existing evidence pipeline.  
> Keep the scope narrow: no bridge redesign, no Pwn redesign, no orchestrator rewrite.

## 14. Success Condition For The Handoff

This handoff is successful if the next window can immediately understand:

- what the project is
- what is already completed
- what the current architecture looks like
- what the long-term target is
- what the exact next development step is
- what should *not* be changed yet

## 15. Final Summary

This project currently stands at a good transition point:

- the MVP core exists
- the demo exists
- the machine-readable state layer exists

The next major step is to move from:

```text
manually provided evidence
```

to:

```text
URL-driven raw collection
  -> structured evidence extraction
  -> existing workflow continuation
```

That is the most sensible next move before expanding toward more autonomous and eventually more agent-like behavior.
