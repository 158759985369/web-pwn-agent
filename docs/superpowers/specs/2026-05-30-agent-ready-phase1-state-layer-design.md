# Agent-Ready Phase 1 State Layer Design

## Purpose

This spec defines the implementation approach for Phase 1 of the agent-ready workflow upgrade described in [docs/agent_ready_phase1_state_layer.md](/C:/Users/sliverhand/Desktop/web-pwn-agent/docs/agent_ready_phase1_state_layer.md).

The goal is to add a machine-readable `state.json` per run while preserving the current MVP workflow, demo behavior, and human-readable `state.md`.

## Design Summary

Phase 1 will follow an "A first, B later" path:

- keep the current `tools/state_manager.py` as the integration point;
- extend it to maintain an internal structured state object;
- write `state.json` from that structured state first;
- refresh `state.md` from the same structured state;
- avoid a full state-manager rewrite in this phase.

This keeps the change set small enough for the current MVP while still moving the project to a machine-first state model.

## Scope

Included in this phase:

- create `state.json` in every new run directory;
- define a stable minimum JSON schema aligned with the development doc;
- keep `state.md` and `state.json` synchronized through the current workflow stages;
- store full `bridge_result` and `triage_result` objects in JSON state;
- validate both the success path and the fail-closed path;
- update `README.md` to document the new state layer.

Excluded from this phase:

- concurrent writers;
- state merge or conflict resolution;
- resumable execution from saved state;
- replacing markdown with JSON-only output;
- large architectural rewrites of the orchestrator.

## Architecture

### State Source Of Truth

`state.json` becomes the machine-readable state source for Phase 1.

`state.md` becomes a rendered human-facing view of that same state.

The implementation rule is:

1. update in-memory structured state;
2. save `state.json`;
3. regenerate or refresh `state.md`.

The markdown file must not remain the only place where critical workflow state exists.

### State Manager Strategy

The existing `StateManager` will be extended, not replaced.

Its public role should stay familiar to the rest of the codebase:

- `create_state(...)`
- `set_phase(...)`
- `add_evidence(...)`
- `add_hypothesis(...)`
- `add_action(...)`
- `add_failed_attempt(...)`
- `add_artifact(...)`
- `set_next_steps(...)`
- `set_open_questions(...)`
- `set_confidence(...)`

Internally, `StateManager` will gain:

- `state_json_path`
- `state_data`
- helpers to initialize, load, save, and render state
- explicit setters for `bridge_result` and `triage_result`

This keeps `main.py` changes limited while shifting the real state model away from markdown mutation.

### JSON Shape

The minimum top-level fields for `state.json` are:

- `target`
- `scenario`
- `authorization_scope`
- `environment_notes`
- `current_phase`
- `last_updated`
- `evidence`
- `hypotheses`
- `actions`
- `failed_attempts`
- `artifacts`
- `bridge_result`
- `triage_result`
- `open_questions`
- `next_steps`
- `confidence`

Collection fields should store structured records, not plain strings, wherever practical.

The record shapes will follow the Phase 1 development doc:

- evidence items with `id`, `evidence`, `location`, `interpretation`
- hypothesis items with `id`, `hypothesis`, `supported_by`, `confidence`
- action items with `id`, `action`, `result`, `artifacts`
- failed-attempt items with `id`, `attempt`, `failure_signal`, `lesson`
- artifact items with `id`, `artifact`, `path`, `why_it_matters`

### Markdown Rendering

`state.md` should still look familiar to current reviewers.

Phase 1 should preserve the existing section layout from [templates/state.md](/C:/Users/sliverhand/Desktop/web-pwn-agent/templates/state.md):

- target metadata
- environment and authorization
- current phase
- evidence table
- hypotheses table
- actions table
- failed attempts table
- artifacts table
- open questions
- next steps
- confidence

Instead of editing markdown in place as the primary data structure, the state manager should render these sections from `state_data`.

This rendering can remain simple in Phase 1 and does not need a full templating engine.

## Workflow Integration

### Run Initialization

At run startup:

- create the run directory;
- create `state.md`;
- create `state.json`;
- initialize both from the same baseline structured state;
- set `current_phase` to `Initialization`.

### Web Recon Update

After Web recon:

- append normalized evidence items into structured state;
- record the Web recon action and artifact;
- update `next_steps`;
- write both state files.

### Bridge Analysis Update

After bridge analysis:

- save the full bridge result into `bridge_result`;
- if bridge succeeds, record the supporting hypothesis and action;
- if bridge fails closed, record the failed attempt and action;
- update confidence and next steps;
- write both state files.

### Pwn Triage Update

When bridge succeeds:

- save the full triage object into `triage_result`;
- record triage evidence, hypothesis, action, and artifact entries;
- update confidence and next steps;
- write both state files.

When bridge does not succeed:

- keep `triage_result` as `null`.

### Finish Update

At final report generation:

- record the final report artifact and action;
- refresh next steps and confidence;
- ensure final `state.json` and `state.md` are aligned;
- include both state file paths in `summary.json`.

## Main.py Changes

`main.py` should remain structurally similar.

Required changes:

- pass a `state.json` path into `StateManager`;
- call new `set_bridge_result(...)` after bridge analysis;
- call new `set_triage_result(...)` after triage or set it to `None` on fail-closed paths;
- include `state_json_path` in the final summary.

No major orchestration redesign is required in this phase.

## Testing Strategy

Phase 1 should be implemented with test-first coverage for the new state behavior.

Minimum validation:

1. state-manager level test:
   verify initialization creates aligned `state.json` and `state.md`.
2. success-path integration test:
   run with `examples/demo_upload_to_native_parser/generated/evidence_success.json` and verify selected bridge plus populated triage result in JSON and matching markdown output.
3. fail-closed integration test:
   run with `examples/demo_upload_to_native_parser/generated/evidence_weak.json` and verify `bridge_result.status == "no_confident_bridge"`, `triage_result == null`, populated failed attempts, and matching markdown output.

If there is no existing test harness, Phase 1 may introduce a small `unittest`-based test module rather than a broader framework migration.

## Risks And Controls

### Risk: Markdown And JSON Drift

Control:
render markdown directly from `state_data` after every structured update.

### Risk: Too-Large Refactor

Control:
preserve the current public `StateManager` interface and evolve internals only.

### Risk: Breaking Demo Flows

Control:
validate both known demo paths and keep the orchestration order unchanged.

### Risk: Storing Critical State Only In Human Text

Control:
make `bridge_result` and `triage_result` first-class JSON fields and ensure list sections are represented as structured arrays.

## Acceptance Criteria

Phase 1 is complete when:

- every new run creates both `state.md` and `state.json`;
- `state.json` contains the minimum stable fields from the development doc;
- `state.md` remains readable and aligned with JSON state;
- success and fail-closed demo paths both validate;
- no critical workflow state exists only in markdown;
- `README.md` explains the new two-layer state model.

## Implementation Order

1. add the spec-driven JSON schema baseline to `StateManager`
2. add JSON persistence and markdown rendering
3. preserve existing state-manager call sites where possible
4. store bridge and triage results explicitly
5. add tests for initialization, success path, and fail-closed path
6. update run summary output
7. update `README.md`

## Notes

This repository does not currently appear to be a Git worktree, so the spec can be written locally but cannot be committed as part of this step unless version control is initialized elsewhere.
