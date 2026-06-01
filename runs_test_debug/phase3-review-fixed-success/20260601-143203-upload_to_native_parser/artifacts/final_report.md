# MVP P0 Run Report: upload_to_native_parser

## Summary

This MVP P0 report captures external evidence ingestion, normalized bridge analysis, fail-closed workflow behavior, and downstream triage output when justified.

## Run Context

- Target: `http://127.0.0.1:5000`
- Scenario: `upload_to_native_parser`
- Bridge status: `bridge_selected`

## Evidence Summary

{
  "target": "http://127.0.0.1:5000",
  "scheme": "http",
  "host": "127.0.0.1:5000",
  "path": "/",
  "notes": [
    "Record the authorization scope before active testing.",
    "Capture route observations, upload points, and auth boundaries as artifacts.",
    "Do not escalate into bridge analysis without a confirmed Web-side finding."
  ],
  "next_questions": [
    "Which routes or parameters are observable?",
    "Is there evidence of file upload, file read, SSRF, or RCE behavior?",
    "What backend clues can be justified from responses or leaked assets?"
  ],
  "findings": [
    {
      "finding_type": "upload",
      "evidence_text": "Upload triggered file-processing behavior and parser-like backend handling.",
      "confidence": "medium",
      "artifact_path": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\generated\\raw_response_success.json",
      "source_stage": "Web Recon",
      "indicators": {
        "conversion_behavior_seen": true,
        "file_processing_delay_seen": true,
        "parser_error_seen": false
      },
      "suggested_target": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\app\\processor\\native_parser.bin",
      "state_evidence_id": "E-001"
    }
  ],
  "findings_source": "external_evidence",
  "external_evidence_bundle": {
    "target": "http://127.0.0.1:5000",
    "scenario_hint": "upload_to_native_parser",
    "findings": [
      {
        "finding_type": "upload",
        "evidence_text": "Upload triggered file-processing behavior and parser-like backend handling.",
        "confidence": "medium",
        "artifact_path": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\generated\\raw_response_success.json",
        "source_stage": "Web Recon",
        "suggested_target": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\app\\processor\\native_parser.bin",
        "indicators": {
          "conversion_behavior_seen": true,
          "file_processing_delay_seen": true,
          "parser_error_seen": false
        }
      }
    ]
  }
}

## Bridge Analysis

{
  "target": "http://127.0.0.1:5000",
  "scenario_hint": "upload_to_native_parser",
  "evidence_count": 1,
  "analyzed_finding_types": [
    "upload"
  ],
  "candidates": [
    {
      "bridge_type": "upload_to_native_parser",
      "confidence": "high",
      "supported_by": [
        "E-001",
        "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\generated\\raw_response_success.json"
      ],
      "reasoning": "Uploaded content appears to trigger server-side processing consistent with a native parser or converter path.",
      "next_steps": [
        "Collect the parser binary, conversion worker, or file-processing service details.",
        "Preserve sample uploads and processing-related error artifacts."
      ],
      "suggested_target": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\app\\processor\\native_parser.bin"
    }
  ],
  "selected_bridge": {
    "bridge_type": "upload_to_native_parser",
    "confidence": "high",
    "supported_by": [
      "E-001",
      "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\generated\\raw_response_success.json"
    ],
    "reasoning": "Uploaded content appears to trigger server-side processing consistent with a native parser or converter path.",
    "next_steps": [
      "Collect the parser binary, conversion worker, or file-processing service details.",
      "Preserve sample uploads and processing-related error artifacts."
    ],
    "suggested_target": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\app\\processor\\native_parser.bin"
  },
  "status": "bridge_selected",
  "reason": ""
}

## Pwn Triage

{
  "target_kind": "parser",
  "target_path_or_endpoint": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\app\\processor\\native_parser.bin",
  "exists": true,
  "basic_metadata": {
    "path": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\app\\processor\\native_parser.bin",
    "exists": true,
    "size_bytes": 74,
    "suffix": ".bin",
    "platform_hint": "Windows",
    "notes": [
      "Confirm how this object became reachable from the Web layer.",
      "Record hashes or provenance later if reproducibility requires them.",
      "This metadata alone is not enough to claim exploitability."
    ]
  },
  "protection_summary": {
    "checksec_available": true,
    "checksec_result": {
      "command": [
        "C:\\Users\\sliverhand\\AppData\\Local\\Programs\\Python\\Python312\\Scripts\\checksec.EXE",
        "--file",
        "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\app\\processor\\native_parser.bin"
      ],
      "returncode": 0,
      "stdout": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\app\\processor\\native_parser.bin: Magic number does not match",
      "stderr": "",
      "cwd": null
    },
    "note": ""
  },
  "triage_notes": [
    "Target classified heuristically as `parser`.",
    "This is an MVP-level triage profile, not a deep exploitability assessment.",
    "The target hint suggests a parser or converter surface exposed through content processing."
  ],
  "limitations": [],
  "recommended_next_step": "Extend triage with crash, parser, or protocol analysis artifacts.",
  "scenario": "upload_to_native_parser",
  "target": "http://127.0.0.1:5000",
  "selected_bridge": "upload_to_native_parser"
}

## Confidence And Gaps

- Selected bridge: `upload_to_native_parser`
- Bridge confidence: `high`
- Unresolved gaps:
  - No additional unresolved gaps recorded.

## Artifacts

- `web_recon`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs_test_debug\phase3-review-fixed-success\20260601-143203-upload_to_native_parser\artifacts\web_recon.json`
- `bridge_analysis`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs_test_debug\phase3-review-fixed-success\20260601-143203-upload_to_native_parser\artifacts\bridge_analysis.json`
- `pwn_triage`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs_test_debug\phase3-review-fixed-success\20260601-143203-upload_to_native_parser\artifacts\pwn_triage.json`
