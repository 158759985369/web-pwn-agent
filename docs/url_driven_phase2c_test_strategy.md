# URL-Driven Input Phase 2C Development Document

## 1. Purpose

This document defines Phase 2C of the URL-driven workflow expansion for `web-pwn-agent`.

Phase 2A introduced raw Web collection.
Phase 2B introduced evidence extraction from raw materials.

Phase 2C adds the missing orchestration layer between:

```text
target URL
  -> choose what to test
  -> run collection
  -> extract evidence
  -> continue the existing workflow
```

This phase is about deciding **how to start testing a website** in a controlled, reproducible way.

It should not attempt full autonomous vulnerability discovery. Instead, it should provide a structured test-planning layer that chooses a small, deterministic collection profile based on the target context.

## 2. Phase 2C Goal

Phase 2C is complete when the system can:

1. accept a target URL and a lightweight profile hint
2. decide which deterministic collection strategy to use
3. invoke Phase 2A collection using that strategy
4. invoke Phase 2B extraction on the collected artifacts
5. produce a ready-to-analyze evidence bundle
6. hand the bundle off to the existing evidence-driven workflow

In short:

```text
target URL
  -> strategy selection
  -> raw collection
  -> evidence extraction
  -> existing workflow continuation
```

## 3. Why Phase 2C Is Needed

The project is now able to:

- collect raw Web materials from controlled requests
- convert those materials into structured evidence
- analyze evidence for bridge relevance

What it still does not do is decide **which collection strategy to use first** when given a URL.

Without this layer, the system still depends too much on manual hinting or preselected profiles.

Phase 2C should therefore make the system more URL-driven by adding a small and explicit strategy selection layer.

## 4. Scope

### 4.1 In Scope

Phase 2C includes:

- a lightweight Web testing strategy module
- target-aware profile selection
- collection orchestration across Phase 2A and Phase 2B
- output of a structured evidence bundle
- compatibility with the existing bridge-driven main workflow

### 4.2 Out Of Scope

Phase 2C does **not** include:

- general autonomous crawler behavior
- browser automation
- vulnerability fuzzing
- recursive discovery across arbitrary site structures
- exploit generation
- changes to bridge rules
- changes to Pwn triage logic

The goal is not to create a scanner. The goal is to create a controlled strategy layer for beginning testing.

## 5. Current Baseline

The project already has:

- `state.md` and `state.json`
- evidence normalization
- evidence-driven bridge analysis
- structured Pwn triage
- a minimal upload demo
- Phase 2A raw collection
- Phase 2B evidence extraction

This means Phase 2C should not invent new downstream data shapes.

It should orchestrate the existing collection and extraction layers into a coherent URL-driven entry point.

## 6. New File To Add

Add:

`tools/web_strategy.py`

This module should decide which collection profile to use for a target URL.

It should not itself perform collection or extraction. It is a planning layer.

## 7. Core Responsibility Of `web_strategy.py`

The strategy layer should answer:

> Given a target URL and minimal hints, what should the system test first?

It should:

- inspect the target URL
- inspect any hint profile
- choose a deterministic collection profile
- return a clear plan object

It should not:

- make bridge decisions
- produce evidence
- parse raw Web artifacts
- update state directly

## 8. Strategy Input

The strategy layer should accept:

- `target_url`
- optional `profile_hint`
- optional `collection_preferences`

Suggested public interface:

```python
def choose_collection_strategy(
    target_url: str,
    profile_hint: str | None = None,
    collection_preferences: dict[str, Any] | None = None,
) -> dict[str, Any]:
    ...
```

## 9. Strategy Output

The strategy layer should return a structured plan object.

Suggested shape:

```json
{
  "target": "http://127.0.0.1:5000",
  "selected_profile": "upload_demo",
  "reason": "The target appears to match the upload-to-parser demo path.",
  "requested_routes": [
    "/upload",
    "/upload-weak"
  ],
  "collection_mode": "deterministic",
  "notes": [
    "Chosen because the upload story best matches the current demo and bridge rules."
  ]
}
```

This is not evidence and not a final report. It is a test plan.

## 10. Recommended Strategy Modes

Phase 2C should keep the strategy layer intentionally small.

Recommended first modes:

### 10.1 `upload_demo`

Use when:

- the URL is meant to support the current upload-to-parser demo
- the profile hint suggests upload or parser-like processing

Planned requests:

- `/upload`
- `/upload-weak`

### 10.2 `basic_http`

Use when:

- the target is just a baseline Web service
- the system only needs reachability and light response collection

Planned requests:

- `GET /`
- optional `GET /health` when explicitly enabled

## 11. Strategy Selection Rules

Phase 2C should use simple, deterministic selection logic.

Suggested initial rules:

### Rule A: Explicit Hint Wins

If the caller provides a supported profile hint, use it when valid.

Example supported hints:

- `upload_demo`
- `basic_http`

### Rule B: Upload Story Defaults

If the target is the local upload demo or the URL is clearly meant for the current demo path, choose `upload_demo`.

### Rule C: Safe Baseline Fallback

If the target is reachable but no stronger profile hint exists, choose `basic_http`.

### Rule D: Unsupported Hint Fails Safe

If the profile hint is unsupported, return a structured plan error or fallback to a safe baseline profile rather than guessing wildly.

The first version should stay deterministic and easy to explain.

## 12. Phase 2C And Phase 2A / 2B Relationship

Phase 2C does not replace Phase 2A or Phase 2B.

Instead, it orchestrates them:

1. choose a collection strategy
2. run Phase 2A collection
3. run Phase 2B extraction
4. return a structured evidence bundle

This should keep the layers clean:

- Phase 2A = raw collection
- Phase 2B = evidence extraction
- Phase 2C = strategy and orchestration

## 13. Suggested New Orchestrator Entry

The project should eventually expose a URL-driven entrypoint that can use Phase 2C.

Suggested future entry signature:

```python
def run_url_driven_collection(
    target_url: str,
    profile_hint: str | None,
    artifact_dir: str,
) -> dict[str, Any]:
    ...
```

That function should:

1. choose strategy
2. call the collector
3. call the extractor
4. return a structured evidence bundle

## 14. Output Contract For Phase 2C

The Phase 2C runner should return something like:

```json
{
  "target": "http://127.0.0.1:5000",
  "strategy": {
    "selected_profile": "upload_demo",
    "reason": "The target appears to match the upload-to-parser demo path."
  },
  "collection_summary": {
    "...": "..."
  },
  "extracted_evidence": {
    "findings": [
      {
        "finding_type": "upload",
        "confidence": "medium"
      }
    ]
  },
  "status": "completed"
}
```

This output should be suitable for feeding into the current evidence normalization and bridge workflow.

## 15. Error Handling

Phase 2C should fail clearly when strategy selection or orchestration cannot proceed.

Examples:

- unreachable target
- invalid profile hint
- missing demo prerequisites
- collector failure

Suggested behavior:

- return a structured error state
- do not invent findings
- do not bypass Phase 2A or Phase 2B failure signals

Suggested failure shape:

```json
{
  "target": "http://127.0.0.1:5000",
  "status": "collection_planning_failed",
  "error": "Unsupported profile hint: foo_bar"
}
```

## 16. State Integration

Phase 2C should keep the current state model intact.

If state is updated in this phase, it should record:

- which strategy was chosen
- which collection path was used
- whether collection and extraction completed

This is optional in the first implementation, but if added, it must remain light and consistent with the existing state layer.

## 17. Validation Cases

Phase 2C should be validated with at least these cases.

### Case A: Upload Demo Strategy

Input:

- target URL for the local demo
- hint or default path supporting upload

Expected:

- strategy chooses `upload_demo`
- Phase 2A collection runs
- Phase 2B extraction runs
- structured evidence bundle is returned

### Case B: Basic HTTP Strategy

Input:

- a simple reachable endpoint

Expected:

- strategy chooses `basic_http`
- collection runs deterministically
- extracted findings are empty or minimal

### Case C: Unsupported Hint

Input:

- invalid or unsupported profile hint

Expected:

- structured failure or safe fallback

### Case D: Unreachable Target

Input:

- invalid local address or non-listening target

Expected:

- collection fails safely
- no fake evidence is generated

## 18. Recommended Development Order

Implement Phase 2C in this order:

1. create `tools/web_strategy.py`
2. define the strategy plan output
3. implement deterministic profile selection
4. connect strategy output to Phase 2A collector
5. connect collector output to Phase 2B extractor
6. define the combined URL-driven orchestration function
7. validate upload and basic HTTP cases

## 19. Deliverables

At the end of Phase 2C, the repository should have:

1. a URL-driven strategy layer
2. collection + extraction orchestration
3. a clear entrypoint for beginning tests from a target URL
4. validation for success, fallback, and failure cases

## 20. Conclusion

Phase 2C is the final layer needed to move the project from:

```text
manual profile selection
```

to:

```text
URL-driven testing initiation
```

It does not make the system fully autonomous yet, but it makes the system able to begin testing a URL in a controlled and explainable way.
