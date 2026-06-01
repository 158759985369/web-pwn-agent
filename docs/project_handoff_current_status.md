# Web-Pwn Agent Current Status Handoff

## 1. What This Project Is

`web-pwn-agent` is an **evidence-driven Web-to-Pwn analysis workflow prototype**.

It is not intended to be a fully autonomous offensive platform.

Its purpose is to help answer the following question in authorized lab, CTF, and teaching environments:

> When a Web-side observation exists, does it justify transition into downstream native or binary-oriented analysis?

The project is designed to make that transition:

- executable
- explainable
- stateful
- artifact-backed

In practice, this means the system focuses on:

1. collecting or receiving Web-side materials
2. turning those materials into structured evidence
3. performing bridge analysis
4. entering structured Pwn triage only when justified
5. failing closed when evidence is insufficient
6. preserving both machine-readable and human-readable run state
7. generating final human-facing reports

## 2. What The Project Is Not

The project is currently **not**:

- a full autonomous exploit system
- a general-purpose Web scanner
- a mature multi-agent platform
- a production attack framework

It is best understood as:

> a staged analysis workflow that is gradually being made more URL-driven and more agent-ready

## 3. Current Architectural Position

The project has already moved beyond a documentation-only skeleton.

It now has a working MVP-style analysis flow:

```text
structured evidence
  -> normalization
  -> bridge analysis
  -> optional Pwn triage
  -> fail-closed when needed
  -> state and report output
```

It also has a partially URL-driven front-end:

```text
target URL
  -> raw Web collection
  -> evidence extraction
  -> structured evidence
  -> existing workflow
```

This means the project currently sits in the middle stage between:

- static workflow prototype
- and a future more autonomous agent-ready system

## 4. Current Core Modules

The main Python modules currently include:

- `main.py`
  Main workflow orchestrator
- `tools/evidence_loader.py`
  Load structured evidence input
- `tools/evidence_normalizer.py`
  Normalize evidence into stable schema
- `tools/bridge_analyzer.py`
  Evaluate bridge candidates from evidence
- `tools/pwn_tools.py`
  Structured downstream target triage
- `tools/report_generator.py`
  Final reporting
- `tools/state_manager.py`
  Maintain synchronized `state.md` and `state.json`
- `tools/web_collector.py`
  URL-driven raw Web collection from deterministic profiles
- `tools/evidence_extractor.py`
  Extract structured findings from raw collection artifacts
- `tools/web_strategy.py`
  Select deterministic collection strategy from target URL and hints

## 5. Current State Layer

Agent-ready Phase 1 is complete.

The system now maintains:

- `state.md`
  Human-readable workflow record
- `state.json`
  Machine-readable workflow state source

This is important because later agent roles are expected to consume `state.json` directly rather than parse markdown.

For new runs, the expected layout is:

```text
runs/<timestamp-run-name>/
├── state.md
├── state.json
├── summary.json
└── artifacts/
```

Important note:

> Some historical run directories were generated before `state.json` existed and should not be treated as the baseline for current capability checks.

Use current code, current tests, and newly generated runs as the reference point.

## 6. Current Evidence Pipeline

The current evidence pipeline already exists and works in MVP form.

It supports:

- external structured evidence input
- raw-material-derived evidence input
- finding normalization
- bridge-driven downstream analysis

Supported finding types currently include:

- `upload`
- `ssrf`
- `file_read`
- `rce`
- `source_leak`

Each finding generally includes:

- `finding_type`
- `evidence_text`
- `confidence`
- `artifact_path`
- `source_stage`
- `indicators`
- optional `suggested_target`

## 7. Current Bridge Analysis Layer

Bridge analysis is one of the core strengths of the project.

It answers:

> Do the current Web-side materials justify transition into downstream Pwn analysis?

The bridge layer is already evidence-driven rather than purely scenario-driven.

Current supported bridge patterns include:

- `upload_to_native_parser`
- `ssrf_to_internal_service`
- `web_rce_to_local_binary`
- `artifact_leak_to_binary_target`
- `source_disclosure_to_native_surface`

Possible outcomes:

- `bridge_selected`
- `no_confident_bridge`

If bridge evidence is weak, the workflow fails closed.

## 8. Current Pwn Triage Layer

If bridge analysis succeeds, the workflow performs structured downstream triage.

This is still an early-stage triage layer, not deep exploit development.

Typical Pwn triage output includes:

- `target_kind`
- `target_path_or_endpoint`
- `exists`
- `basic_metadata`
- `protection_summary`
- `triage_notes`
- `limitations`
- `recommended_next_step`

So the current Pwn layer answers:

> What is the downstream target, how concrete is it, what do we know, and what should happen next?

## 9. Current Demo Status

The project already includes a working minimal local demo:

- `examples/demo_upload_to_native_parser/`

This demo includes:

- local Flask service
- upload success route
- upload weak route
- parser-like downstream processor
- generated raw responses
- generated evidence bundles

The demo already validates:

- success bridge path
- weak-evidence fail-closed path
- state persistence
- final reporting

## 10. Current URL-Driven Expansion Status

Phase 2 has been broken into sub-stages.

### Phase 2A

Complete or near-complete:

- deterministic URL-driven raw Web collection
- collection profiles such as `basic_http` and `upload_demo`
- raw artifact persistence

### Phase 2B

Complete or near-complete:

- extraction of structured evidence from Phase 2A raw artifacts
- support for the upload demo success and weak paths
- compatibility with the current evidence schema

### Phase 2C

Intended to provide:

- URL-driven strategy selection
- profile selection orchestration
- controlled handoff from strategy -> collection -> extraction

### Phase 2D

Still pending:

- integration of URL-driven strategy, collection, and extraction into the main workflow entrypoint
- end-to-end URL-driven execution path
- validation of the full Phase 2 chain

## 11. What Has Already Been Built

In summary, the project has already built:

1. a structured MVP evidence pipeline
2. an evidence-driven bridge analysis layer
3. a fail-closed workflow model
4. a structured Pwn triage layer
5. synchronized machine-readable and human-readable run state
6. a working local demo
7. Phase 2A-style collection capability
8. Phase 2B-style evidence extraction capability

## 12. What Is Still Missing

The project still needs a unified URL-driven path that lets the system:

1. receive a target URL
2. choose a strategy
3. collect raw materials
4. extract evidence
5. continue into the existing bridge and triage workflow

That missing step is what Phase 2D should complete.

## 13. Current Development Priority

The next development priority is:

> finish Phase 2 by integrating strategy, collection, and extraction into the main URL-driven workflow path

That means the next work should focus on:

- URL-driven orchestration
- run artifact consistency
- end-to-end validation

and not on redesigning:

- bridge logic
- Pwn triage logic
- state model

## 14. Rules For The Next Development Window

The next development window should follow these rules:

1. Do not re-implement Phase 1 state layer.
2. Do not redesign the bridge layer.
3. Do not redesign the Pwn triage layer.
4. Treat the current evidence schema as stable.
5. Focus on Phase 2D workflow integration and validation.

## 15. Final Handoff Summary

The project currently stands at a strong transition point:

- the MVP core exists
- the demo exists
- the agent-ready state layer exists
- URL-driven collection exists
- raw-to-evidence extraction exists

The remaining major step in Phase 2 is to unify those URL-driven pieces into the main workflow so that the system can move closer to:

```text
give it a website
  -> it begins testing in a controlled way
```
