# Minimal Demo Development Document

## 1. Purpose

This document defines the implementation plan for the first minimal end-to-end demo of `web-pwn-agent`.

The goal of this demo is not to simulate a fully autonomous exploit chain.

The goal is to produce a small, runnable, explainable scenario that demonstrates the current MVP baseline in a concrete workflow:

```text
Web behavior
  -> evidence generation
  -> evidence-driven bridge analysis
  -> optional Pwn triage
  -> state and report outputs
```

This demo should be small enough to implement quickly, but real enough that a reviewer can watch the workflow run and understand how the repository is supposed to work.

## 2. Demo Objective

The minimal demo should prove that the current project can:

1. interact with a real local Web endpoint
2. observe Web-side behavior that suggests a downstream native or parser-style target
3. represent that behavior as evidence input
4. run the existing orchestrator on that evidence
5. produce a bridge decision
6. enter structured Pwn triage when justified
7. save state and report artifacts

The demo does not need to contain a real vulnerability. It needs to contain a credible, observable `Web -> Bridge -> Pwn` workflow.

## 3. Demo Theme

The first minimal demo should use the `upload_to_native_parser` story.

## 3.1 Why This Theme

This is the best first demo because:

- it is easy to explain
- it matches the current bridge analyzer well
- it avoids the complexity of real SSRF or RCE infrastructure
- it allows the downstream object to be a simple parser-like processor
- it shows clearly why a Web finding can lead into native triage

## 3.2 Story To Demonstrate

The demo story should be:

1. a local Web service accepts a file upload
2. the service forwards the uploaded file to a backend processor
3. the processor behaves like a parser or converter
4. the resulting behavior is captured as evidence
5. `web-pwn-agent` analyzes that evidence
6. the workflow selects an upload-to-parser bridge
7. the workflow produces downstream triage and a final report

## 4. Demo Scope

### 4.1 In Scope

- a minimal local Web upload endpoint
- a minimal downstream processor object
- generated evidence files for successful and weak cases
- integration with the existing `main.py`
- a README explaining how to run the demo

### 4.2 Out Of Scope

The minimal demo does not need:

- a real exploitable parser
- a real native crash
- a real shell or privilege escalation
- a full fuzzing environment
- automatic browser interaction
- production-quality UI

## 5. Recommended Directory Layout

The demo should live under:

`examples/demo_upload_to_native_parser/`

Recommended structure:

```text
examples/demo_upload_to_native_parser/
├── README.md
├── app/
│   ├── server.py
│   ├── uploads/
│   └── processor/
│       ├── parser_runner.py
│       └── native_parser.bin
├── inputs/
│   └── sample_upload.txt
└── generated/
    ├── raw_response_success.json
    ├── raw_response_weak.json
    ├── evidence_success.json
    └── evidence_weak.json
```

Notes:

- `native_parser.bin` may be a placeholder file if the first demo only needs a parser-like target object
- `generated/` may initially be produced manually or semi-manually
- `inputs/` should contain at least one upload sample used during the demo

## 6. Demo Components

The demo should be built from three small parts:

1. a local Web service
2. a downstream processor
3. evidence and orchestration integration

## 7. Component One: Local Web Service

## 7.1 File To Add

Add:

`examples/demo_upload_to_native_parser/app/server.py`

## 7.2 Purpose

This service exists only to make the Web side of the chain concrete.

It should expose a simple upload route and produce observable behavior that can later be translated into bridge-relevant evidence.

## 7.3 Recommended Stack

Use a lightweight Python stack such as Flask.

P0 and the minimal demo do not require a framework more complex than this.

## 7.4 Required Route

At minimum, implement:

- `POST /upload`

Optional:

- `GET /health`

For the minimal demo, use a fixed local target:

- `http://127.0.0.1:5000`

This should be treated as the default demo port unless a later revision explicitly changes it.

## 7.5 Required Behavior

The upload route should:

1. accept a file from the request
2. save it to the local `uploads/` directory
3. call the downstream processor with the uploaded file path
4. return a JSON response that reflects processing behavior

The minimal demo should support two observable modes:

- success mode
- weak-evidence mode

To avoid ambiguity, use one of the following concrete patterns:

- `POST /upload` for the success case and `POST /upload-weak` for the weak case
  or
- `POST /upload?mode=weak` for the weak case

The implementation should pick one pattern and document it in the demo README.

For the first implementation, the preferred choice is:

- `POST /upload`
- `POST /upload-weak`

## 7.6 Response Shape

Suggested success response:

```json
{
  "status": "processed",
  "saved_path": "uploads/sample_upload.txt",
  "processor_mode": "parser_like",
  "processing_delay_seen": true
}
```

Suggested weak response:

```json
{
  "status": "stored_only",
  "saved_path": "uploads/sample_upload.txt",
  "processor_mode": "none",
  "processing_delay_seen": false
}
```

The exact response format can vary, but it must be easy to interpret into evidence.

## 8. Component Two: Downstream Processor

## 8.1 Files To Add

Add:

- `examples/demo_upload_to_native_parser/app/processor/parser_runner.py`
- optionally `examples/demo_upload_to_native_parser/app/processor/native_parser.bin`

## 8.2 Purpose

This component gives the upload route a downstream object that resembles a parser, converter, or native processing target.

It does not need to be vulnerable.

It only needs to behave in a way that credibly supports the bridge story.

## 8.3 Required Behavior

The processor should:

- accept a file path
- simulate file handling
- optionally sleep briefly to mimic processing delay
- optionally return parser-like processing metadata
- optionally emit a parser-style failure message in a weak or alternate mode

## 8.4 Recommended Minimal API

Suggested function:

```python
def process_file(file_path: str, mode: str = "success") -> dict[str, Any]:
    ...
```

Suggested output:

```json
{
  "processed": true,
  "mode": "parser_like",
  "processing_delay_seen": true,
  "parser_error_seen": false,
  "suggested_target": "native_parser.bin"
}
```

## 8.5 Why This Is Enough

The processor does not need to be realistic at the binary level yet.

It only needs to provide:

- a plausible downstream processing clue
- a stable target name or file path
- enough information to generate bridge-relevant evidence

For the first minimal demo:

- `parser_runner.py` is required
- `native_parser.bin` is optional

The first implementation should not block on creating a real binary file if the parser-like downstream object can already be represented clearly by `parser_runner.py`.

## 9. Component Three: Evidence Generation

## 9.1 Goal

The demo needs evidence files that can be fed into `main.py`.

At this stage, the evidence generation can be manual or semi-manual.

The important thing is that the evidence should clearly come from demo behavior, not from unrelated seed files.

For the first implementation, this rule is fixed:

- `raw_response_success.json` must come from a real success-case interaction with the local demo service
- `raw_response_weak.json` must come from a real weak-case interaction with the local demo service
- `evidence_success.json` must be derived from `raw_response_success.json`
- `evidence_weak.json` must be derived from `raw_response_weak.json`

This means the first version may still be semi-manual, but it should not invent evidence that has no raw demo response behind it.

## 9.2 Evidence Files To Produce

Under:

`examples/demo_upload_to_native_parser/generated/`

Create:

- `raw_response_success.json`
- `raw_response_weak.json`
- `evidence_success.json`
- `evidence_weak.json`

## 9.3 Recommended Meaning

### `raw_response_success.json`

Store the observable success-case output from the upload service.

### `raw_response_weak.json`

Store the observable weak-case output from the upload service.

### `evidence_success.json`

Store the structured evidence used by the orchestrator for the successful bridge case.

### `evidence_weak.json`

Store the structured evidence used by the orchestrator for the fail-closed case.

## 9.4 Suggested Success Evidence

Example:

```json
{
  "target": "http://127.0.0.1:5000",
  "scenario_hint": "upload_to_native_parser",
  "findings": [
    {
      "finding_type": "upload",
      "evidence_text": "Upload triggered file-processing behavior and parser-like backend handling.",
      "confidence": "medium",
      "artifact_path": "examples/demo_upload_to_native_parser/generated/raw_response_success.json",
      "source_stage": "Web Recon",
      "indicators": {
        "conversion_behavior_seen": true,
        "file_processing_delay_seen": true,
        "parser_error_seen": false
      }
    }
  ]
}
```

## 9.5 Suggested Weak Evidence

Example:

```json
{
  "target": "http://127.0.0.1:5000",
  "scenario_hint": "upload_to_native_parser",
  "findings": [
    {
      "finding_type": "upload",
      "evidence_text": "Upload succeeded, but no parser-like processing behavior was observed.",
      "confidence": "low",
      "artifact_path": "examples/demo_upload_to_native_parser/generated/raw_response_weak.json",
      "source_stage": "Web Recon",
      "indicators": {
        "conversion_behavior_seen": false,
        "file_processing_delay_seen": false,
        "parser_error_seen": false
      }
    }
  ]
}
```

## 10. Orchestrator Integration

Once the evidence files exist, the demo should use the normal project entrypoint:

```powershell
python main.py --target http://127.0.0.1:5000 --scenario upload_to_native_parser --input-evidence examples\demo_upload_to_native_parser\generated\evidence_success.json --strict-fail-closed
```

For the weak case:

```powershell
python main.py --target http://127.0.0.1:5000 --scenario upload_to_native_parser --input-evidence examples\demo_upload_to_native_parser\generated\evidence_weak.json --strict-fail-closed
```

## 11. Demo Success Criteria

The demo is successful if the success case shows:

- a real local Web route
- an upload action
- generated evidence from the upload flow
- bridge selected
- Pwn triage executed
- `state.md` written
- artifacts written
- final report generated

The demo is also successful if the weak case shows:

- upload behavior exists
- evidence is too weak
- `no_confident_bridge`
- no meaningful Pwn triage
- fail-closed report and state output

## 12. Development Order

Implement the demo in this order:

1. add `app/server.py`
2. add `app/processor/parser_runner.py`
3. add `inputs/sample_upload.txt`
4. run the service locally
5. produce `raw_response_success.json`
6. produce `raw_response_weak.json`
7. create `evidence_success.json`
8. create `evidence_weak.json`
9. update `examples/demo_upload_to_native_parser/README.md`
10. validate success and weak orchestrator runs

## 13. Validation Checklist

At minimum, validate:

### Success Path

1. start the local server
2. upload `sample_upload.txt`
3. confirm processor-like response behavior
4. generate or confirm `evidence_success.json`
5. run `main.py`
6. confirm:
   - `bridge_selected`
   - `pwn_triage.json`
   - `final_report.md`

### Weak Path

1. start the local server in weak mode or use weak response material
2. upload `sample_upload.txt`
3. confirm storage without processing indicators
4. generate or confirm `evidence_weak.json`
5. run `main.py`
6. confirm:
   - `no_confident_bridge`
   - no meaningful Pwn triage
   - fail-closed report output

## 14. README Requirements

The demo README should explain:

- what the scenario is
- how to start the local server
- how to trigger the upload
- where evidence files are stored
- how to run the orchestrator on the success case
- how to run the orchestrator on the weak case
- what outputs to inspect

It should also explicitly tell the reviewer to inspect at least:

- `generated/raw_response_success.json`
- `generated/raw_response_weak.json`
- `generated/evidence_success.json`
- `generated/evidence_weak.json`
- `runs/.../state.md`
- `runs/.../artifacts/bridge_analysis.json`
- `runs/.../artifacts/final_report.md`

and, for the success path:

- `runs/.../artifacts/pwn_triage.json`

## 15. Conclusion

This minimal demo should not try to prove exploitation depth.

It should prove workflow credibility.

If a reviewer can watch a local upload endpoint trigger evidence generation, then watch `web-pwn-agent` select or reject a bridge and record the result cleanly, the demo will have achieved its purpose.
