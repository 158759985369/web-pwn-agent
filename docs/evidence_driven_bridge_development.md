# Evidence-Driven Bridge Analysis Development Document

## 1. Purpose

This document defines the next development step for `web-pwn-agent` after the minimal orchestrator and state manager have been introduced.

The goal of this stage is to upgrade bridge analysis from a scenario-driven placeholder into an evidence-driven prototype mechanism.

The current repository can already:

- accept a target and scenario type;
- create a run directory;
- generate a working `state.md`;
- execute a staged prototype flow;
- save structured artifacts;
- update `state.md` automatically.

However, the current `Bridge Analysis` phase still relies primarily on the declared `scenario` rather than the collected evidence.

This document specifies how to change that.

## 2. Problem Statement

At the moment, bridge analysis behaves roughly like this:

```text
scenario -> predefined bridge conclusion
```

This is useful for demo scaffolding, but it is not enough for a credible analysis assistant.

The next stage should move the system toward:

```text
evidence -> bridge candidates -> confidence -> next actions
```

That change is important because the core claim of the project is not just that Web and Pwn belong in one repository, but that the transition from Web findings to Pwn triage should be justified by evidence.

## 3. Stage Goal

This development step should introduce a bridge-analysis layer that:

- consumes structured Web-side evidence;
- identifies one or more plausible downstream bridge candidates;
- explains why each candidate is supported;
- assigns a confidence level;
- fails closed when bridge evidence is too weak;
- writes the decision path into `state.md`.

This is still a prototype stage. The goal is not to build a perfect inference engine. The goal is to replace hardcoded scenario transitions with transparent, evidence-backed rules.

## 4. Core Design Shift

### 4.1 From Scenario-Driven To Evidence-Driven

Current model:

- `upload_to_native_parser`
  always maps to a parser-oriented bridge
- `ssrf_to_internal_pwn`
  always maps to an internal-service bridge
- `web_rce_to_local_pwn`
  always maps to a local-binary bridge

Target model:

- the Web stage emits structured evidence and signals;
- bridge analysis evaluates those signals against explicit rules;
- the system produces bridge candidates only when evidence supports them;
- the selected bridge is justified and traceable.

### 4.2 Why This Matters

This is the point where the project starts to feel more like an actual analysis assistant and less like a static walkthrough.

It also moves the project closer to future agent decomposition:

- Web-side collection becomes responsible for evidence production;
- bridge analysis becomes responsible for evidence interpretation;
- Pwn triage becomes responsible for downstream object inspection.

## 5. In Scope / Out Of Scope

### 5.1 In Scope

- define a structured evidence schema for Web findings;
- add a new bridge analysis module;
- replace most scenario-driven bridge selection in `main.py`;
- update `state.md` writing so bridge decisions include evidence references;
- save bridge-analysis artifacts with candidate and confidence data;
- preserve fallback behavior for prototype runs when evidence is incomplete.

### 5.2 Out Of Scope

This stage should not include:

- LLM-based freeform bridge inference;
- full exploit validation logic;
- deep protocol fingerprinting;
- full integration with external scanners;
- multi-agent execution;
- a persistent rule database;
- probabilistic learning or scoring models.

## 6. High-Level Architecture Change

The recommended runtime model becomes:

```text
Web Recon
  -> structured evidence signals
  -> bridge analyzer
  -> ranked bridge candidates
  -> selected bridge or fail-closed result
  -> Pwn triage handoff
```

Recommended code changes:

- extend `tools/web_tools.py`
- add `tools/bridge_analyzer.py`
- update `main.py`
- optionally extend `tools/state_manager.py`

## 7. Evidence Model

## 7.1 Goal Of The Evidence Schema

The system needs a consistent way to represent what the Web phase observed.

The schema should be:

- simple;
- explicit;
- serializable to JSON;
- easy to save as artifacts;
- easy to reference from `state.md`;
- rich enough to support bridge rules.

## 7.2 Recommended Evidence Record Shape

Each evidence record should use a structure similar to:

```json
{
  "finding_type": "upload",
  "evidence_text": "The server accepted a user-controlled file and returned a processing-related response.",
  "confidence": "medium",
  "artifact_path": "runs/.../artifacts/request_01.json",
  "source_stage": "Web Recon",
  "indicators": {
    "accepted_extensions": ["jpg", "png"],
    "parser_error_seen": true,
    "conversion_behavior_seen": false
  }
}
```

## 7.3 Required Common Fields

Each evidence item should include:

- `finding_type`
  A coarse category such as `upload`, `ssrf`, `file_read`, `rce`, `source_leak`
- `evidence_text`
  A short factual description
- `confidence`
  `low`, `medium`, or `high`
- `artifact_path`
  Path to the supporting artifact
- `source_stage`
  Usually `Web Recon` or `Web Exploit`
- `indicators`
  A dictionary of finer-grained signals

## 7.4 Initial Finding Types

The first version should support these Web-oriented finding categories:

- `upload`
- `ssrf`
- `file_read`
- `rce`
- `source_leak`

Additional types can be added later, but these are enough to cover the main prototype bridge stories already present in the repository.

## 8. Suggested Indicator Sets

The bridge analyzer does not need deep semantic reasoning in this stage. It only needs structured signals that rules can inspect.

## 8.1 Upload Indicators

Suggested `indicators` for `finding_type = upload`:

- `accepted_extensions`
- `content_type_behavior`
- `parser_error_seen`
- `conversion_behavior_seen`
- `file_processing_delay_seen`
- `worker_or_queue_hint_seen`

## 8.2 SSRF Indicators

Suggested `indicators` for `finding_type = ssrf`:

- `internal_host_reached`
- `private_ip_seen`
- `loopback_seen`
- `service_banner_seen`
- `protocol_hint`
- `non_http_response_seen`

## 8.3 File-Read Indicators

Suggested `indicators` for `finding_type = file_read`:

- `config_file_seen`
- `binary_path_seen`
- `service_definition_seen`
- `container_manifest_seen`
- `supervisor_script_seen`
- `build_artifact_reference_seen`

## 8.4 RCE Indicators

Suggested `indicators` for `finding_type = rce`:

- `command_output_seen`
- `filesystem_path_seen`
- `process_name_seen`
- `binary_name_seen`
- `privileged_helper_seen`
- `service_control_hint_seen`

## 8.5 Source-Leak Indicators

Suggested `indicators` for `finding_type = source_leak`:

- `parser_reference_seen`
- `native_library_reference_seen`
- `internal_service_reference_seen`
- `build_script_seen`
- `dockerfile_seen`
- `binary_artifact_reference_seen`

## 9. New Bridge Analyzer Module

## 9.1 File To Add

Add:

`tools/bridge_analyzer.py`

## 9.2 Module Responsibility

The module should:

- accept a list of structured evidence items;
- evaluate them against explicit bridge rules;
- emit zero or more bridge candidates;
- rank or prioritize candidates;
- return a selected bridge if confidence is sufficient;
- return a fail-closed result otherwise.

## 9.3 Recommended Public Interface

Suggested top-level function:

```python
def analyze_bridge(
    evidence_items: list[dict[str, Any]],
    target: str,
    scenario_hint: str | None = None,
) -> dict[str, Any]:
    ...
```

### Inputs

- `evidence_items`
  Structured evidence emitted by the Web stage
- `target`
  The target URL or entrypoint
- `scenario_hint`
  Optional compatibility fallback for the prototype

### Output

Suggested structure:

```json
{
  "target": "http://demo.lab.local",
  "candidates": [
    {
      "bridge_type": "upload_to_native_parser",
      "confidence": "medium",
      "supported_by": ["E-002", "E-003"],
      "reasoning": "Uploaded files were accepted and parser-like error behavior was observed.",
      "next_steps": [
        "Collect the parser binary or worker details",
        "Preserve sample uploads and error artifacts"
      ],
      "suggested_target": "native_parser.bin"
    }
  ],
  "selected_bridge": {
    "bridge_type": "upload_to_native_parser",
    "confidence": "medium",
    "supported_by": ["E-002", "E-003"]
  },
  "status": "bridge_selected"
}
```

If no rule is strong enough:

```json
{
  "target": "http://demo.lab.local",
  "candidates": [],
  "selected_bridge": null,
  "status": "no_confident_bridge",
  "reason": "No bridge rule had enough supporting evidence."
}
```

## 10. Rule Design

## 10.1 Design Principle

The first version should use explicit, readable rules instead of open-ended inference.

Every rule should answer:

- what evidence types does it inspect;
- what indicators must be present;
- what bridge candidate does it produce;
- what confidence should it assign;
- what next steps should it recommend;
- when should it stay silent.

## 10.2 Initial Bridge Rules

### Rule A: Upload To Native Parser

Trigger conditions:

- at least one `upload` evidence item exists;
- and one or more of:
  - `parser_error_seen = true`
  - `conversion_behavior_seen = true`
  - `worker_or_queue_hint_seen = true`
  - `file_processing_delay_seen = true`

Result:

- candidate: `upload_to_native_parser`
- confidence:
  - `medium` if one strong indicator exists
  - `high` if two or more strong indicators exist

Reasoning example:

- uploaded content appears to trigger server-side processing consistent with a parser or converter workflow

### Rule B: SSRF To Internal Native Service

Trigger conditions:

- at least one `ssrf` evidence item exists;
- and one or more of:
  - `internal_host_reached = true`
  - `private_ip_seen = true`
  - `loopback_seen = true`
  - `service_banner_seen = true`
  - `non_http_response_seen = true`

Result:

- candidate: `ssrf_to_internal_service`
- confidence:
  - `medium` if internal reachability is indicated
  - `high` if service characteristics are also observed

### Rule C: Web RCE To Local Binary Surface

Trigger conditions:

- at least one `rce` evidence item exists;
- and one or more of:
  - `filesystem_path_seen = true`
  - `process_name_seen = true`
  - `binary_name_seen = true`
  - `privileged_helper_seen = true`

Result:

- candidate: `web_rce_to_local_binary`
- confidence based on how concrete the host-side object appears

### Rule D: File Read To Binary Or Service Artifact

Trigger conditions:

- at least one `file_read` evidence item exists;
- and one or more of:
  - `config_file_seen = true`
  - `binary_path_seen = true`
  - `service_definition_seen = true`
  - `container_manifest_seen = true`
  - `supervisor_script_seen = true`
  - `build_artifact_reference_seen = true`

Result:

- candidate: `artifact_leak_to_binary_target`
- confidence:
  - `medium` if a host-side artifact is exposed
  - `high` if the artifact directly names a binary or internal service

### Rule E: Source Leak To Native Surface

Trigger conditions:

- at least one `source_leak` evidence item exists;
- and one or more of:
  - `parser_reference_seen = true`
  - `native_library_reference_seen = true`
  - `internal_service_reference_seen = true`
  - `build_script_seen = true`
  - `binary_artifact_reference_seen = true`

Result:

- candidate: `source_disclosure_to_native_surface`
- confidence based on how directly the leak exposes a native component

## 10.3 Fail-Closed Requirement

If evidence is too weak, the analyzer must not invent a bridge.

It should return:

- `status = no_confident_bridge`
- no selected bridge
- a short reason
- recommended next evidence to collect

This is critical for keeping the system aligned with the repository’s evidence-first design.

## 11. Confidence Model

The first version does not need probabilistic scoring.

Use a small qualitative model:

- `low`
- `medium`
- `high`

Recommended interpretation:

- `low`
  weak or indirect support
- `medium`
  at least one credible bridge signal
- `high`
  multiple reinforcing signals

Confidence should be derived from indicator strength and evidence count, not from scenario labels alone.

## 12. Scenario Hint Fallback

This stage should not delete scenario support entirely.

Recommended behavior:

- prefer evidence-driven rule results;
- if evidence is missing or too weak, optionally use `scenario_hint` to produce:
  - a fallback candidate with explicitly lower confidence;
  - or a recommended next evidence collection step.

This keeps the prototype demo-friendly while moving the real logic toward evidence.

The fallback must be clearly labeled as a fallback, not a confirmed bridge.

## 13. Changes To `tools/web_tools.py`

## 13.1 Current Limitation

`collect_web_info()` currently returns general metadata and analyst prompts, but not structured bridge-relevant findings.

## 13.2 Required Upgrade

Extend `collect_web_info()` so it can emit a new field such as:

- `findings`
  or
- `evidence_signals`

Suggested shape:

```json
{
  "target": "http://demo.lab.local",
  "scheme": "http",
  "host": "demo.lab.local",
  "path": "/",
  "notes": [...],
  "next_questions": [...],
  "findings": [
    {
      "finding_type": "upload",
      "evidence_text": "Observed an upload endpoint that appears to trigger server-side file processing.",
      "confidence": "low",
      "artifact_path": "",
      "source_stage": "Web Recon",
      "indicators": {
        "accepted_extensions": ["jpg", "png"],
        "parser_error_seen": false,
        "conversion_behavior_seen": true
      }
    }
  ]
}
```

## 13.3 Prototype Strategy

The first implementation can still use scenario hints to generate these example findings, but the key change is that bridge analysis must consume structured findings rather than direct scenario labels.

This allows the bridge layer to be upgraded independently later.

## 14. Changes To `main.py`

## 14.1 Current Limitation

`run_bridge_analysis()` currently maps `scenario` directly to a bridge decision.

## 14.2 Required Change

Refactor `run_bridge_analysis()` to:

1. extract evidence items from the Web stage result;
2. pass them into `tools.bridge_analyzer.analyze_bridge(...)`;
3. save the bridge-analysis result as an artifact;
4. write candidates, selected bridge, confidence, and unresolved gaps to `state.md`.

## 14.3 Suggested Runtime Behavior

### If A Bridge Is Selected

- record it as a hypothesis
- save the bridge artifact
- update next steps
- pass the suggested target to Pwn triage

### If No Bridge Is Selected

- record a failed or incomplete bridge analysis
- update next steps with additional evidence collection guidance
- stop before Pwn triage, or continue only in placeholder mode if explicitly allowed by the prototype flow

The recommended default is to fail closed and stop before meaningful Pwn triage.

## 15. Changes To `tools/state_manager.py`

The current state manager already supports evidence, hypotheses, actions, and artifacts.

This stage should use it more deliberately in bridge analysis.

Recommended bridge-stage state updates:

- add hypothesis for each serious candidate, or at minimum for the selected bridge
- add evidence references for supporting artifacts
- add action summarizing the rule evaluation
- update next steps based on missing signals
- update confidence to reflect bridge quality

Optional future extension:

- add a dedicated helper such as `add_bridge_candidate(...)`

This is optional for this stage and should only be added if it clearly improves readability.

## 16. Artifact Design

The bridge-analysis artifact should become more informative than the current summary-only JSON.

Recommended content:

- input evidence list or evidence references
- candidate list
- selected bridge
- confidence
- reasoning
- next steps
- fail-closed reason when applicable

Recommended filename:

- `artifacts/bridge_analysis.json`

This artifact should become the primary explanation object for why the workflow moved from Web to Pwn.

## 17. Acceptance Criteria

This stage is successful if a reviewer can inspect a run and see:

### 17.1 Structured Web Evidence

The Web stage produces bridge-relevant evidence items rather than only freeform notes.

### 17.2 Rule-Based Bridge Candidates

The bridge stage produces candidates from evidence-backed rules.

### 17.3 Evidence References

The selected bridge points back to concrete evidence items or artifacts.

### 17.4 Fail-Closed Behavior

If the evidence is too weak, the system avoids claiming a downstream bridge.

### 17.5 Clear State Updates

`state.md` explains:

- what bridge was considered;
- what evidence supported it;
- what confidence was assigned;
- what remains uncertain;
- what should happen next.

### 17.6 Backward-Compatible Demo Use

The prototype still remains runnable even if evidence is partially scenario-seeded.

## 18. Recommended Development Order

Implement in this order:

1. define the structured evidence schema
2. extend `tools/web_tools.py` to emit evidence items
3. add `tools/bridge_analyzer.py`
4. implement the initial bridge rules
5. refactor `main.py` to call the analyzer
6. update state-writing behavior for bridge-stage evidence references
7. test both:
   - successful bridge selection
   - no-confident-bridge behavior
8. update README if the runtime behavior changes materially

## 19. Validation Plan

At minimum, validate these cases:

### Case A: Upload-Like Evidence

Expected result:

- `upload_to_native_parser` candidate produced
- selected bridge has `medium` or `high` confidence depending on signals

### Case B: SSRF-Like Evidence

Expected result:

- `ssrf_to_internal_service` candidate produced

### Case C: Weak Evidence

Expected result:

- no selected bridge
- clear stop reason
- state updated with recommended next evidence

### Case D: RCE-Like Evidence

Expected result:

- `web_rce_to_local_binary` candidate produced

## 20. Future Expansion After This Stage

Once this evidence-driven bridge layer exists, the project will be in a much stronger position to support later improvements such as:

- LLM-assisted bridge reasoning constrained by evidence;
- multiple candidate ranking strategies;
- bridge-specific handoff templates;
- richer internal-service and parser profiling;
- per-stage specialized agents.

## 21. Conclusion

This development step is the natural next move after the minimal orchestrator.

The orchestrator made the prototype runnable.
The evidence-driven bridge layer will make the prototype more believable.

Instead of saying:

`the scenario tells us where to go next`

the project will begin to say:

`the evidence tells us whether we are justified in going next`

That is the right direction for turning the current skeleton into a real analysis-assistance workflow.
