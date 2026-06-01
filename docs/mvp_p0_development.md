# MVP P0 Development Document

## 1. Purpose

This document defines the P0 implementation target for `web-pwn-agent`.

The purpose of this stage is to move the repository from a strong prototype into a functional MVP baseline without over-expanding scope.

P0 should focus on the minimum set of capabilities required for a usable workflow:

1. ingest external evidence
2. normalize evidence into a stable internal schema
3. produce evidence-backed bridge decisions
4. enforce reliable fail-closed behavior
5. output structured Pwn triage and a complete report

This stage should not try to solve every future need. It should establish a stable, explainable, end-to-end functional core.

## 2. P0 Goal

P0 is complete when the system can:

- accept Web-side evidence from an input file;
- normalize that evidence into a consistent internal format;
- evaluate bridge candidates from evidence rather than direct scenario mapping;
- stop safely when no credible bridge exists;
- produce a structured downstream triage result;
- generate a readable final report and state trail.

In short:

```text
external evidence -> normalized findings -> bridge decision -> optional Pwn triage -> report
```

## 3. Scope

### 3.1 In Scope

This P0 stage is locked to the following five development steps:

1. `tools/evidence_loader.py`
2. `tools/evidence_normalizer.py`
3. enhanced `tools/bridge_analyzer.py`
4. `main.py` updates for file-based evidence input and fail-closed control
5. lightweight enhancements to `tools/pwn_tools.py` and `tools/report_generator.py`

### 3.2 Out Of Scope

Do not include the following in P0:

- multi-agent execution
- LLM-based freeform bridge reasoning
- complex replay or resume systems
- `--resume-from`
- broad artifact indexing systems
- dashboards or UI
- deep exploit generation
- full scanner integrations
- heavy runtime configuration frameworks

### 3.3 Optional But Not Required For P0

These may be added later, but should not block P0 completion:

- `--stop-after`
- `--allow-placeholder-pwn`
- advanced candidate ranking
- bridge-specific scoring models

## 3.4 Locked Interpretation Rules

The following rules are fixed for P0 and should not be treated as open design questions during implementation:

1. the analysis target is decided by CLI input first
2. bridge conclusions are decided by evidence, not by scenario labels
3. `scenario_hint` is only a fallback hint, never a direct bridge selector
4. if bridge evidence is insufficient, the workflow must stop before meaningful Pwn triage

## 4. Architecture Intent

P0 should preserve the repository’s state-centric design.

The goal is not to replace the existing architecture, but to strengthen it:

- `main.py` remains the orchestrator
- `state.md` remains the primary process artifact
- `artifacts/` remain the evidence and output trail
- bridge analysis becomes more credible because it consumes normalized external evidence

## 5. Final P0 Workflow

The target runtime flow for P0 should be:

```text
CLI args
  -> evidence_loader
  -> evidence_normalizer
  -> Web-stage evidence bundle
  -> bridge_analyzer
  -> bridge selected OR fail closed
  -> optional Pwn triage
  -> report generation
  -> state.md updates throughout
```

The runtime should follow this interpretation model:

```text
--target
  -> defines the primary run target

evidence.target
  -> validates or backfills target context

scenario_hint
  -> provides fallback context only

bridge decision
  -> comes from evidence-backed bridge analysis only
```

## 6. Step One: Evidence Loader

## 6.1 File To Add

Add:

`tools/evidence_loader.py`

## 6.2 Responsibility

`evidence_loader.py` should only do one job:

read external evidence inputs from disk and return the raw loaded structure.

It should not:

- normalize values
- infer bridge meaning
- mutate `state.md`
- perform ranking

## 6.3 Initial Input Format

The first version should support a JSON file shaped like:

```json
{
  "target": "http://demo.lab.local",
  "scenario_hint": "upload_to_native_parser",
  "findings": [
    {
      "finding_type": "upload",
      "evidence_text": "Observed upload processing behavior.",
      "confidence": "medium",
      "artifact_path": "artifacts/request_01.json",
      "source_stage": "Web Recon",
      "indicators": {
        "conversion_behavior_seen": true,
        "file_processing_delay_seen": true
      }
    }
  ]
}
```

Meaning of the top-level fields:

- `target`
  Context embedded in the evidence file. It is not the top-priority target source.
- `scenario_hint`
  A fallback scene hint that may help seed questions, defaults, or demo-friendly behavior. It must not directly force a bridge decision.
- `findings`
  The actual evidence records used by bridge analysis.

## 6.4 Required Function

Suggested interface:

```python
def load_evidence_file(path: str) -> dict[str, Any]:
    ...
```

## 6.5 Behavior Requirements

The loader should:

- verify the file exists
- support JSON only in P0
- raise a clear error on invalid JSON
- return the parsed object unchanged

The loader should not try to resolve CLI-versus-file precedence. That belongs in `main.py`.

## 7. Step Two: Evidence Normalizer

## 7.1 File To Add

Add:

`tools/evidence_normalizer.py`

## 7.2 Responsibility

This module should convert raw input into the internal evidence schema used by the bridge analyzer and orchestrator.

It should:

- validate required fields
- fill safe defaults
- normalize `finding_type`
- normalize `confidence`
- ensure `indicators` is always a dictionary
- ensure `findings` is always a list

It should not:

- perform bridge selection
- infer confidence from bridge logic
- write to `state.md`

## 7.3 Internal Schema

The normalized finding shape should include:

- `finding_type`
- `evidence_text`
- `confidence`
- `artifact_path`
- `source_stage`
- `indicators`

Optional fields may include:

- `state_evidence_id`
- `raw_source`

## 7.4 Required Function

Suggested interface:

```python
def normalize_evidence_bundle(bundle: dict[str, Any]) -> dict[str, Any]:
    ...
```

## 7.5 Required Normalization Rules

### `finding_type`

Normalize to lowercase canonical values:

- `upload`
- `ssrf`
- `file_read`
- `rce`
- `source_leak`

Unknown types should be preserved as lowercase strings but should not break the pipeline.

### `confidence`

Normalize to:

- `low`
- `medium`
- `high`

If missing or invalid, default to `low`.

### `artifact_path`

If missing, default to an empty string.

### `source_stage`

If missing, default to `Web Recon`.

### `indicators`

If missing or invalid, default to `{}`.

### `findings`

If missing, default to an empty list.

## 7.6 Validation Philosophy

The normalizer should be tolerant but explicit.

That means:

- do not crash on every small omission
- do normalize aggressively
- do raise errors when the top-level structure is fundamentally invalid

## 7.7 Target And Scenario Precedence

For P0, precedence rules are fixed:

### `--target`

`--target` is the primary run target.

It always wins over the evidence file target when both are present.

### `evidence.target`

`evidence.target` is used only for:

- validation
- backfill when no CLI target is supplied in a future extension

For the current P0 CLI flow, `evidence.target` should be treated as a consistency check against `--target`.

If both are present and they differ, the orchestrator should surface a clear validation error and stop.

### `scenario_hint`

`scenario_hint` is never allowed to directly decide the bridge.

It may only be used as fallback context for:

- demo-friendly finding seeding when no external evidence file is provided
- recommended next evidence messages
- placeholder target suggestions when evidence-backed bridge logic already points in that direction

It must not be used to force a bridge candidate when the evidence does not support one.

## 8. Step Three: Bridge Analyzer Enhancement

## 8.1 Existing Status

`tools/bridge_analyzer.py` already exists and already performs basic rule-based candidate generation.

P0 should improve it without turning it into a full inference engine.

## 8.2 P0 Requirements

The analyzer output must consistently include:

- `candidates`
- `selected_bridge`
- `status`
- `reason`
- `recommended_next_evidence`
- `suggested_target`
- `evidence_count`
- `analyzed_finding_types`

The output contract should be treated as fixed for P0 so that:

- `main.py`
- `state_manager.py`
- `report_generator.py`

can all consume the same stable structure.

## 8.3 Required Behaviors

### Bridge Selected Case

When a bridge is selected, return:

- one or more candidates
- one selected bridge
- confidence
- supported evidence references
- reasoning
- next steps
- suggested target

Suggested canonical success shape:

```json
{
  "target": "http://demo.lab.local",
  "scenario_hint": "upload_to_native_parser",
  "evidence_count": 1,
  "analyzed_finding_types": ["upload"],
  "candidates": [
    {
      "bridge_type": "upload_to_native_parser",
      "confidence": "high",
      "supported_by": ["E-001"],
      "reasoning": "Uploaded content appears to trigger parser-like server-side processing.",
      "next_steps": [
        "Collect the parser binary or file-processing worker details",
        "Preserve upload samples and processing-related output"
      ],
      "suggested_target": "native_parser.bin"
    }
  ],
  "selected_bridge": {
    "bridge_type": "upload_to_native_parser",
    "confidence": "high",
    "supported_by": ["E-001"],
    "reasoning": "Uploaded content appears to trigger parser-like server-side processing.",
    "next_steps": [
      "Collect the parser binary or file-processing worker details",
      "Preserve upload samples and processing-related output"
    ],
    "suggested_target": "native_parser.bin"
  },
  "status": "bridge_selected",
  "reason": ""
}
```

Notes:

- `supported_by` should prefer state evidence IDs where available
- `reason` may be an empty string in the success case for shape stability
- `suggested_target` must live inside the candidate and selected bridge objects
- `recommended_next_evidence` is not required in the success case because `next_steps` already carries forward actions

### No Confident Bridge Case

When evidence is too weak, return:

- `status = no_confident_bridge`
- no selected bridge
- a human-readable reason
- recommended next evidence

This behavior is mandatory.

Suggested canonical fail-closed shape:

```json
{
  "target": "http://demo.lab.local",
  "scenario_hint": "upload_to_native_parser",
  "evidence_count": 1,
  "analyzed_finding_types": ["upload"],
  "candidates": [],
  "selected_bridge": null,
  "status": "no_confident_bridge",
  "reason": "No bridge rule had enough supporting evidence.",
  "recommended_next_evidence": [
    "Look for parser-like error responses or conversion behavior",
    "Preserve upload processing artifacts"
  ]
}
```

## 8.4 Candidate Selection

For P0, ranking can remain simple:

- `high > medium > low`
- if tied, prefer the candidate with more evidence references

## 8.5 Minimum Rule Coverage

P0 should retain support for:

- upload-to-native-parser
- SSRF-to-internal-service
- Web-RCE-to-local-binary
- file-read-to-artifact-target
- source-leak-to-native-surface

## 8.6 State-Relevant Output

The analyzer should produce outputs that can be written directly into:

- `state.md`
- `bridge_analysis.json`
- `final_report.md`

That means the structure should be stable and readable.

## 9. Step Four: Orchestrator Updates

## 9.1 Main Goal

`main.py` should stop depending primarily on scenario-seeded findings.

It should prefer external evidence when available.

## 9.2 New CLI Parameter

Add:

- `--input-evidence <path>`

Behavior:

- if provided, load evidence from file
- if not provided, fall back to the current scenario-seeded Web findings

P0 interpretation:

- CLI `--target` decides the run target
- the evidence file may contain `target` for validation only
- `scenario_hint` may guide fallback behavior but may not directly decide the bridge

## 9.3 Required Execution Order

Update the flow to:

1. load external evidence if provided
2. normalize the evidence bundle
3. use normalized findings for bridge analysis
4. update `state.md`
5. fail closed if bridge selection fails

## 9.4 Fail-Closed Control

Add:

- `--strict-fail-closed`

Recommended default behavior:

- when no bridge is selected, stop before meaningful Pwn triage

For P0, this rule is now fixed:

- evidence is insufficient -> stop before meaningful Pwn triage

`--strict-fail-closed` exists to make that requirement explicit in the CLI surface and terminal output.

It should not introduce a second relaxed execution model for P0.

## 9.5 State Update Requirements

During this stage, `main.py` should ensure:

- external evidence is reflected in `state.md`
- bridge support references are written clearly
- fail-closed decisions are written as failures or blocked progress
- triage only happens when justified

## 10. Step Five: Lightweight Pwn Triage And Report Enhancements

## 10.1 Pwn Triage Goal

P0 does not require deep exploit development.

It does require structured downstream triage output.

## 10.2 Changes To `tools/pwn_tools.py`

Add or enhance a function such as:

```python
def collect_target_profile(target_hint: str) -> dict[str, Any]:
    ...
```

The result should include:

- `target_kind`
- `target_path_or_endpoint`
- `exists`
- `basic_metadata`
- `protection_summary`
- `triage_notes`
- `limitations`
- `recommended_next_step`

P0 does not need sophisticated type inference. It is acceptable to start with lightweight target classification and placeholder-aware behavior.

## 10.3 Target Classification For P0

At minimum, distinguish:

- `binary`
- `parser`
- `internal_service`
- `unknown`

The classification can remain heuristic in P0.

## 10.4 Placeholder Handling

If the downstream target does not exist yet, the triage output must say so clearly.

The system should not silently treat a missing object as a success case.

## 10.5 Changes To `tools/report_generator.py`

The final report should be strengthened so it includes:

- target
- scenario
- evidence summary
- bridge candidates
- selected bridge or no-bridge result
- downstream target
- Pwn triage summary
- confidence
- unresolved gaps
- artifact references

The report should read like a usable deliverable, not just a debug summary.

## 11. Responsibility Boundaries

To avoid architecture drift, the following boundaries must stay clear:

### `evidence_loader.py`

- reads external evidence only

### `evidence_normalizer.py`

- normalizes and validates evidence only

### `web_tools.py`

- generates or supplements internal Web findings

### `bridge_analyzer.py`

- evaluates findings and chooses bridge candidates

### `pwn_tools.py`

- performs downstream target profiling and triage

### `state_manager.py`

- writes process state only

### `report_generator.py`

- assembles the final deliverable

## 12. Acceptance Criteria

P0 is complete when all of the following are true.

### 12.1 External Evidence Input Works

The system can read evidence from a JSON file.

### 12.2 Normalization Works

The loaded evidence is normalized into a stable internal structure.

### 12.3 Bridge Output Is Complete

Bridge analysis returns:

- candidates
- selected bridge or no-bridge result
- confidence
- reasoning
- next evidence guidance

### 12.4 Fail-Closed Works Reliably

Weak evidence causes the system to stop before meaningful Pwn triage.

### 12.5 Pwn Triage Output Is Structured

The downstream result is not just raw metadata; it is a structured triage object.

### 12.6 Final Report Is Complete

The report explains the chain, the bridge decision, the triage result, and any unresolved uncertainty.

### 12.7 `state.md` Reflects The Full Workflow

The run state clearly records:

- evidence entries
- bridge support
- failure reasons when blocked
- triage output
- next steps

## 13. Validation Cases

P0 should be validated with at least these four cases.

### Case A: Successful Upload Bridge

Input:

- upload evidence with processing indicators

Expected:

- selected bridge
- Pwn triage executed
- full report generated

### Case B: Successful SSRF Bridge

Input:

- SSRF evidence with internal-service indicators

Expected:

- selected bridge
- downstream triage executed

### Case C: Weak Evidence Fail-Closed

Input:

- weak upload evidence without strong parser indicators

Expected:

- `no_confident_bridge`
- no meaningful Pwn triage
- state explains why

### Case D: Empty Findings

Input:

- evidence bundle exists, but `findings` is empty

Expected:

- normalization succeeds
- bridge fails closed
- report explains the lack of bridge-relevant evidence

## 13.1 Validation Input Directory

To keep P0 validation reproducible, use a fixed input directory:

`examples/evidence_inputs/`

Recommended starter files:

- `examples/evidence_inputs/upload_success.json`
- `examples/evidence_inputs/ssrf_success.json`
- `examples/evidence_inputs/upload_weak.json`
- `examples/evidence_inputs/empty_findings.json`

These files should be used both for manual validation and for any lightweight automated checks added later.

## 14. Development Order

Implement P0 in exactly this order:

1. add `tools/evidence_loader.py`
2. add `tools/evidence_normalizer.py`
3. integrate `--input-evidence` into `main.py`
4. improve `tools/bridge_analyzer.py`
5. update fail-closed orchestration in `main.py`
6. enhance `tools/pwn_tools.py`
7. enhance `tools/report_generator.py`
8. update README usage notes if runtime behavior changes materially
9. validate the four required cases

## 15. Conclusion

P0 is the stage where `web-pwn-agent` should stop being mainly a guided prototype and start becoming a functional MVP baseline.

The key shift is not more rules for their own sake.

The key shift is this:

```text
internal seeded workflow
  ->
external evidence ingestion + normalization + explainable bridge decisions + structured output
```

Once these five steps are complete, the project will be much closer to a real demo because the underlying MVP will already be in place.
