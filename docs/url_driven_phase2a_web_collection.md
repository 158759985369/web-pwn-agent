# URL-Driven Input Phase 2A Development Document

## 1. Purpose

This document defines Phase 2A of the next project expansion for `web-pwn-agent`.

The long-term goal has shifted from:

```text
give the system structured evidence
```

to:

```text
give the system a target URL and let it begin testing
```

Phase 2A is the first step toward that goal.

Its purpose is to introduce a **Web collection layer** that can actively request a target URL, collect raw materials, and save those materials as artifacts for later evidence extraction.

This phase is intentionally limited in scope. It should not yet attempt to perform evidence extraction, bridge analysis redesign, or major orchestrator refactoring beyond what is necessary to support collection.

## 2. Phase 2A Goal

Phase 2A is complete when the system can:

1. accept a target URL
2. execute a small set of deterministic Web requests
3. save raw request/response artifacts under the current run directory
4. summarize the collected materials in a machine-readable structure
5. stop there, without yet claiming extracted findings

In short:

```text
target URL
  -> controlled Web collection
  -> raw materials
  -> saved artifacts
```

This phase is about **collecting** raw materials, not yet **understanding** them.

## 3. Why Phase 2A Must Be Separate

The current system already handles:

- evidence loading
- evidence normalization
- bridge analysis
- Pwn triage
- state and report output

What it still lacks is the front-end collection layer that turns a URL into raw analysis materials.

If collection, evidence extraction, workflow integration, and validation are all implemented in one step, the development surface becomes too large and difficult to debug.

Phase 2A therefore focuses only on:

- URL input
- Web request execution
- raw artifact persistence
- collection summary output

This keeps the layer clean and reusable for later extraction logic.

## 4. Scope

### 4.1 In Scope

Phase 2A includes:

- a new Web collection module
- deterministic request execution against a target URL
- raw request/response artifact saving
- a collection summary structure
- optional integration points for future evidence extraction

### 4.2 Out Of Scope

Phase 2A does **not** include:

- extracting findings from responses
- producing evidence bundles
- bridge analysis changes
- Pwn triage changes
- multi-agent execution
- dynamic crawling of arbitrary application graphs
- full fuzzing or scanner behavior
- browser automation

This phase should stay narrow.

## 5. Relationship To Later Phases

Phase 2A will produce the inputs needed for:

- Phase 2B: evidence extraction
- later URL-driven workflow execution
- future WebReconAgent behavior

This means the output of Phase 2A should be:

- stable
- machine-readable
- artifact-backed

but not yet interpreted into security findings.

## 6. Current Baseline

The project already contains:

- evidence-driven bridge logic
- machine-readable `state.json`
- human-readable `state.md`
- a minimal upload demo
- a working orchestrator

The new collection layer should fit into this architecture rather than bypass it.

The most important architectural rule is:

> raw collection output is not yet evidence

That distinction should remain clear in both code and documentation.

## 7. File To Add

Add a new collection module:

`tools/web_collector.py`

This file should become the Phase 2A entrypoint for URL-driven raw Web collection.

## 8. Primary Responsibility Of `web_collector.py`

`web_collector.py` should do exactly these things:

1. accept a target URL and a small collection profile
2. issue a known set of HTTP requests
3. capture request metadata and response metadata
4. save raw results as artifacts
5. return a structured collection summary

It should not:

- infer `finding_type`
- assign bridge confidence
- produce `evidence.json`
- make Pwn decisions

## 9. Design Principle

Phase 2A should follow this rule:

```text
collect first, interpret later
```

That means:

- collection output should be descriptive, not analytical
- artifacts should be preserved as close to the original response as practical
- later evidence extraction should be able to consume the raw material directly

## 10. Supported Collection Modes

The first implementation should be intentionally small.

Recommended support:

### 10.1 `basic_http`

Requests:

- `GET /`
- optionally `GET /health` only when explicitly enabled by the profile configuration

Purpose:

- establish reachability
- capture baseline HTTP behavior

### 10.2 `upload_demo`

Requests:

- `POST /upload`
- `POST /upload-weak`

Purpose:

- support the existing minimal upload-to-parser demo
- produce raw success and weak-case materials

These modes are enough for Phase 2A.

## 11. Collection Profiles

To keep request generation controlled, collection should be profile-driven.

Suggested profile names:

- `basic_http`
- `upload_demo`

For P2A, profile behavior should be deterministic.

Recommended rule:

- `basic_http` requests `GET /` by default
- `GET /health` is requested only when the profile explicitly enables it, for example through an `include_health` flag
- `upload_demo` always requests both `POST /upload` and `POST /upload-weak`

Suggested future profile examples:

- `ssrf_demo`
- `api_json_probe`

For Phase 2A, only the first two need to exist.

## 12. Target Input

The collector should accept:

- `target_url`
- `profile`
- optional output directory

Suggested top-level function:

```python
def collect_web_materials(
    target_url: str,
    profile: str,
    artifact_dir: str,
) -> dict[str, Any]:
    ...
```

## 13. Collection Output Contract

The collector should return a structured summary object.

Suggested top-level shape:

```json
{
  "target": "http://127.0.0.1:5000",
  "profile": "upload_demo",
  "status": "completed",
  "requests_made": 2,
  "artifacts": [
    {
      "name": "raw_response_success.json",
      "path": "C:/absolute/path/to/runs/.../artifacts/raw_response_success.json",
      "route": "/upload",
      "method": "POST"
    }
  ],
  "notes": [
    "Collected raw upload demo responses successfully."
  ]
}
```

This structure is not yet evidence. It is a collection summary.

For Phase 2A, artifact paths in the collection summary should use absolute paths to avoid ambiguity for later consumers.

## 14. Raw Artifact Format

Each raw artifact should include enough request/response detail to support later extraction.

Suggested structure:

```json
{
  "request": {
    "method": "POST",
    "url": "http://127.0.0.1:5000/upload",
    "headers": {
      "Content-Type": "multipart/form-data"
    },
    "body_description": "Uploaded sample_upload.txt"
  },
  "response": {
    "status_code": 200,
    "headers": {
      "Content-Type": "application/json"
    },
    "body": {
      "status": "processed",
      "processor_mode": "parser_like",
      "processing_delay_seen": true
    }
  },
  "timestamp": "2026-05-30T12:00:00+00:00"
}
```

For Phase 2A, storing the response body and enough request metadata is sufficient.

If raw artifacts include any embedded file references, those references should also use absolute paths for consistency with later evidence extraction.

## 15. Artifact Naming Rules

Use deterministic artifact names whenever possible.

For `upload_demo`, recommended names are:

- `raw_response_success.json`
- `raw_response_weak.json`

For `basic_http`, recommended names are:

- `raw_root_response.json`
- `raw_health_response.json`

Avoid random names in Phase 2A because predictable filenames simplify testing and later extraction.

## 16. Request Strategy

The collector should use a small, deterministic request strategy.

### 16.1 For `basic_http`

- request `GET /`
- optionally request `GET /health`, but only when explicitly enabled by the profile configuration

### 16.2 For `upload_demo`

- upload `examples/demo_upload_to_native_parser/inputs/sample_upload.txt` to `/upload`
- upload the same file to `/upload-weak`

The collector may assume that the upload demo profile is only used against the local demo service unless later generalized.

For Phase 2A, all demo input paths should be resolved relative to the repository root or normalized into absolute paths before request execution. The collector should not depend on the caller's current working directory matching the demo directory.

## 17. Error Handling

Phase 2A should handle collection errors clearly.

Examples:

- target unreachable
- timeout
- invalid HTTP response
- missing demo input file
- unsupported collection profile

Suggested behavior:

- return a structured failure summary
- save whatever partial artifacts are available
- do not attempt evidence extraction in this phase

Suggested failure shape:

```json
{
  "target": "http://127.0.0.1:5000",
  "profile": "upload_demo",
  "status": "collection_failed",
  "requests_made": 1,
  "artifacts": [],
  "notes": [
    "Connection to /upload-weak failed."
  ],
  "error": "Target refused connection."
}
```

## 18. State Integration

Phase 2A should not fully rewire the orchestrator yet, but it should remain compatible with the state layer.

At minimum, the future integration path should be obvious:

- collection summary can be saved as an artifact
- collection notes can later be written into `state.json`
- raw response artifacts can later become the input to evidence extraction

If a light state integration is added in this phase, it should remain limited to recording that collection occurred.

## 19. README Impact

Once Phase 2A is implemented, the README should eventually mention that the project now supports:

- URL-driven raw Web collection
- raw response artifact preservation

But README updates do not need to happen before the collector itself is working.

## 20. Suggested Development Order

Implement Phase 2A in this order:

1. create `tools/web_collector.py`
2. define collection profile handling
3. implement `basic_http`
4. implement `upload_demo`
5. define raw artifact format
6. define collection summary format
7. save raw artifacts into a target artifact directory
8. test success and failure cases

## 21. Validation Cases

Phase 2A should be validated with at least these cases.

### Case A: Local Demo Success Collection

Target:

- `http://127.0.0.1:5000`

Profile:

- `upload_demo`

Expected:

- two raw response artifacts are created
- collection summary shows `status = completed`
- response bodies match the demo service behavior

### Case B: Basic HTTP Collection

Target:

- a reachable local endpoint

Profile:

- `basic_http`

Expected:

- root response artifact created
- optional health artifact created
- collection summary is valid

### Case C: Unreachable Target

Target:

- an invalid or non-listening local address

Profile:

- `basic_http`

Expected:

- collection summary shows failure
- error is explicit
- no fake evidence is generated

### Case D: Unsupported Profile

Profile:

- any undefined profile string

Expected:

- clear structured error

## 22. Deliverables

At the end of Phase 2A, the repository should have:

1. `tools/web_collector.py`
2. deterministic raw collection artifacts
3. a stable collection summary format
4. validation for at least the local demo case

## 23. Conclusion

Phase 2A is the missing front-end layer between:

```text
give the system structured evidence
```

and:

```text
give the system a target URL and let it start collecting
```

It should be implemented as a clean collection layer, not as a mixed collection-and-analysis shortcut.

That separation is what will make the later evidence extraction layer and future agent roles much cleaner.
