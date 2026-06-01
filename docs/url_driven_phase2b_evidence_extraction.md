# URL-Driven Input Phase 2B Development Document

## 1. Purpose

This document defines Phase 2B of the URL-driven workflow expansion for `web-pwn-agent`.

Phase 2A introduced a controlled Web collection layer whose only job was to:

- accept a target URL
- execute deterministic requests
- save raw request/response artifacts
- emit a machine-readable collection summary

Phase 2B begins where Phase 2A stops.

Its purpose is to convert those raw collected materials into structured findings that the existing workflow can consume as evidence.

In short:

```text
raw Web collection artifacts
  -> evidence extraction
  -> normalized findings
  -> ready for bridge analysis
```

This phase still does not redesign bridge analysis itself. It prepares clean, structured inputs for that stage.

## 2. Phase 2B Goal

Phase 2B is complete when the system can:

1. read raw collection artifacts produced by Phase 2A
2. identify bridge-relevant signals from those artifacts
3. output structured findings using the project’s evidence schema
4. package those findings into an evidence bundle suitable for the current workflow
5. fail safely when no meaningful findings can be extracted

The output of Phase 2B should be “ready-to-analyze evidence,” not yet a bridge decision.

## 3. Why Phase 2B Must Be Separate

Phase 2A was designed to keep collection descriptive and non-analytical.

That separation matters because:

- collection and evidence extraction are different concerns
- raw materials should remain reusable
- extraction logic will likely evolve faster than collection logic
- later agent decomposition will benefit from clean role boundaries

If extraction is mixed into the collector, the project will become harder to test, harder to debug, and harder to evolve into future agent roles.

## 4. Scope

### 4.1 In Scope

Phase 2B includes:

- a new evidence extraction module
- parsing raw collection artifacts
- identifying bridge-relevant signals
- producing structured findings
- packaging findings into a bundle compatible with the existing evidence pipeline

### 4.2 Out Of Scope

Phase 2B does **not** include:

- bridge rule changes
- Pwn triage changes
- deep crawling
- browser automation
- autonomous vulnerability discovery beyond deterministic extraction rules
- full orchestrator redesign

This phase should remain focused on transforming raw materials into structured evidence.

## 5. Current Baseline

The repository already contains:

- Phase 2A collection design
- evidence normalization
- evidence-driven bridge analysis
- structured Pwn triage
- `state.md` and `state.json`
- a minimal upload demo

This means Phase 2B does not need to invent a new downstream evidence format. It should produce evidence that fits the current system.

## 6. File To Add

Add:

`tools/evidence_extractor.py`

This file should become the primary entrypoint for transforming Phase 2A raw artifacts into structured findings.

## 7. Core Responsibility Of `evidence_extractor.py`

The extractor should:

1. accept a collection summary and/or raw artifact paths
2. read raw request/response artifacts
3. inspect the response contents
4. derive structured findings
5. return an evidence bundle suitable for the existing workflow

It should not:

- make bridge decisions
- assign Pwn triage results
- update `state.json` directly
- rewrite raw artifacts

## 8. Input Contracts

Phase 2B should accept one of two practical inputs:

### Option A: Collection Summary Object

Preferred future-facing input:

```python
def extract_evidence_from_collection(
    collection_summary: dict[str, Any],
) -> dict[str, Any]:
    ...
```

This keeps Phase 2B aligned with Phase 2A.

### Option B: Artifact Paths List

Optional helper for easier isolated testing:

```python
def extract_evidence_from_artifacts(
    target: str,
    profile: str,
    raw_artifact_paths: list[str],
) -> dict[str, Any]:
    ...
```

Either approach is acceptable as long as the module clearly supports the collection output produced in Phase 2A.

## 9. Output Contract

The extractor should return a structured evidence bundle compatible with the current evidence pipeline.

Suggested top-level shape:

```json
{
  "target": "http://127.0.0.1:5000",
  "scenario_hint": "upload_to_native_parser",
  "findings": [
    {
      "finding_type": "upload",
      "evidence_text": "Upload triggered file-processing behavior and parser-like backend handling.",
      "confidence": "medium",
      "artifact_path": "C:/absolute/path/to/raw_response_success.json",
      "source_stage": "Web Recon",
      "suggested_target": "C:/absolute/path/to/native_parser.bin",
      "indicators": {
        "conversion_behavior_seen": true,
        "file_processing_delay_seen": true,
        "parser_error_seen": false
      }
    }
  ]
}
```

This output should be compatible with:

- `tools/evidence_normalizer.py`
- `tools/bridge_analyzer.py`
- the current `main.py` evidence-driven flow

## 10. Extraction Principle

Phase 2B should follow this rule:

```text
infer findings from observed response behavior, not from scenario labels alone
```

That means:

- `scenario_hint` may appear in the bundle as fallback context
- but findings must come from raw artifact contents
- no finding should be invented solely because the profile name sounds like a certain scenario

## 11. First Supported Extraction Profiles

Phase 2B should keep its first implementation small and deterministic.

Recommended support:

### 11.1 `upload_demo`

Supported routes:

- `/upload`
- `/upload-weak`

Expected extraction outputs:

- success path -> one `upload` finding with meaningful processing indicators
- weak path -> one `upload` finding with weak indicators

### 11.2 `basic_http`

Supported routes:

- `/`
- optional `/health`

Expected extraction outputs:

- usually no bridge-relevant findings
- empty findings bundle is valid

This is important because not all collected material should automatically become evidence.

## 12. Raw Artifact Assumptions

Phase 2A raw artifacts should include at least:

- request metadata
- response status code
- response headers
- response body
- timestamp

Phase 2B may assume those fields exist for supported Phase 2A outputs.

If fields are missing, the extractor should fail gracefully or skip unsupported artifacts instead of crashing unpredictably.

## 13. Initial Extraction Rules

## 13.1 Upload Demo Success Rule

If the response body indicates:

- `status = processed`
- `processor_mode = parser_like`
- `processing_delay_seen = true`

then produce a finding with:

- `finding_type = upload`
- `confidence = medium`
- indicators such as:
  - `conversion_behavior_seen = true`
  - `file_processing_delay_seen = true`
  - `parser_error_seen = false`

If the response body also exposes a downstream processor object or placeholder target, that value should be propagated into `suggested_target`.

## 13.2 Upload Demo Weak Rule

If the response body indicates:

- `status = stored_only`
- `processor_mode = none` or equivalent weak storage-only behavior
- no processing delay

then produce a finding with:

- `finding_type = upload`
- `confidence = low`
- indicators such as:
  - `conversion_behavior_seen = false`
  - `file_processing_delay_seen = false`
  - `parser_error_seen = false`

This allows bridge analysis to reject the handoff later without Phase 2B itself making the bridge decision.

## 13.3 Basic HTTP Rule

If the collected materials are only baseline root or health responses with no bridge-relevant content:

- return an evidence bundle with `findings = []`

This is a valid and important outcome.

## 14. Confidence Assignment In Phase 2B

Phase 2B may assign only coarse finding-level confidence:

- `low`
- `medium`
- `high`

This confidence should describe confidence in the **finding**, not confidence in the bridge.

Bridge confidence remains the responsibility of bridge analysis.

For the first implementation:

- upload success -> `medium`
- upload weak -> `low`
- empty findings -> no finding confidence needed

## 15. `scenario_hint` Rules

`scenario_hint` may be included in the evidence bundle, but it should be treated as metadata only.

Allowed uses:

- preserving collection context
- aiding later human inspection
- supporting fallback paths in later stages

Disallowed use:

- forcing a finding when the raw artifact does not support one

## 16. Suggested Target Propagation

If the raw artifact contains a plausible downstream target clue, such as:

- `processor_result.suggested_target`

then the extractor should preserve it in the structured finding as:

- `suggested_target`

This is useful because bridge analysis and downstream triage can later consume that value.

If no such clue exists, the extractor should omit `suggested_target` rather than inventing one.

## 17. Artifact Path Rules

The `artifact_path` stored in extracted findings should use absolute paths.

This must remain consistent with Phase 2A artifact path guidance.

That consistency matters because later stages will consume those paths directly.

## 18. Error Handling

Phase 2B should handle these cases clearly:

- missing raw artifact file
- invalid raw artifact JSON
- unsupported artifact structure
- unsupported profile

Suggested behavior:

- return a structured extraction failure result
- or raise a clear, explicit error that the caller can catch

Suggested failure shape:

```json
{
  "target": "http://127.0.0.1:5000",
  "scenario_hint": "upload_to_native_parser",
  "findings": [],
  "status": "extraction_failed",
  "error": "Raw artifact file could not be parsed."
}
```

This is optional in exact wording, but failure handling should be explicit and machine-readable.

## 19. Output Stability Requirements

Phase 2B output should be stable enough that later integration can treat it as a standard evidence input.

That means:

- no random field naming
- no profile-specific one-off bundle shapes
- no mixing summary-only structures with finding bundles

The extractor should always output a recognizable evidence-bundle-like object.

## 20. Relationship To Existing Evidence Pipeline

The ideal Phase 2B result should be consumable by the current system with minimal adaptation.

That means the output should be ready for:

- `normalize_evidence_bundle(...)`
- then the existing bridge analysis flow

If a future refactor bypasses re-normalization for already extracted evidence, that is acceptable later, but Phase 2B should not depend on that assumption now.

## 21. Integration Guidance

Phase 2B does not need to fully rewire `main.py` yet unless that is explicitly chosen in the next stage.

At the end of this phase, it should be enough that:

- the extractor can be called independently
- its output can be inspected
- the output matches the current evidence schema

If light integration is added, it should remain focused and not collapse 2B into 2C.

## 22. Validation Cases

Phase 2B should be validated with at least the following cases.

### Case A: Upload Demo Success Artifact

Input:

- `raw_response_success.json`

Expected:

- one `upload` finding
- `confidence = medium`
- `conversion_behavior_seen = true`
- `file_processing_delay_seen = true`
- downstream `suggested_target` preserved if present

### Case B: Upload Demo Weak Artifact

Input:

- `raw_response_weak.json`

Expected:

- one `upload` finding
- `confidence = low`
- weak indicators preserved

### Case C: Basic HTTP Baseline Artifact

Input:

- root or health response with no bridge clues

Expected:

- valid output bundle
- `findings = []`

### Case D: Invalid Raw Artifact

Input:

- malformed or unsupported artifact file

Expected:

- explicit extraction failure behavior

## 23. Recommended Development Order

Implement Phase 2B in this order:

1. create `tools/evidence_extractor.py`
2. define the evidence bundle output contract
3. implement artifact loading helpers
4. implement upload demo success extraction
5. implement upload demo weak extraction
6. implement empty-findings behavior for non-bridge-relevant material
7. add validation for malformed input
8. verify compatibility with the current evidence normalization pipeline

## 24. Deliverables

At the end of Phase 2B, the repository should have:

1. `tools/evidence_extractor.py`
2. extraction support for the current minimal upload demo
3. a stable evidence bundle output contract
4. validation for success, weak, empty, and malformed cases

## 25. Conclusion

Phase 2B is the layer that turns:

```text
collected raw Web materials
```

into:

```text
structured evidence the workflow can reason about
```

This step is what moves the project closer to the long-term goal of:

> giving the system a website and letting it begin testing,

because it removes one more manual handoff between raw interaction and workflow reasoning.
