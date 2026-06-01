# MVP P0 Run Report: upload_to_native_parser

## Summary

This MVP P0 report captures external evidence ingestion, normalized bridge analysis, fail-closed workflow behavior, and downstream triage output when justified.

## Run Context

- Target: `http://demo.lab.local`
- Scenario: `upload_to_native_parser`
- Bridge status: `bridge_selected`

## Evidence Summary

{
  "target": "http://demo.lab.local",
  "scheme": "http",
  "host": "demo.lab.local",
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
      "evidence_text": "Observed upload processing behavior that triggered conversion-like server-side work.",
      "confidence": "medium",
      "artifact_path": "artifacts/upload_request_01.json",
      "source_stage": "Web Recon",
      "indicators": {
        "conversion_behavior_seen": true,
        "file_processing_delay_seen": true
      },
      "state_evidence_id": "E-001"
    }
  ],
  "findings_source": "external_evidence",
  "external_evidence_bundle": {
    "target": "http://demo.lab.local",
    "scenario_hint": "upload_to_native_parser",
    "findings": [
      {
        "finding_type": "upload",
        "evidence_text": "Observed upload processing behavior that triggered conversion-like server-side work.",
        "confidence": "medium",
        "artifact_path": "artifacts/upload_request_01.json",
        "source_stage": "Web Recon",
        "indicators": {
          "conversion_behavior_seen": true,
          "file_processing_delay_seen": true
        },
        "state_evidence_id": "E-001"
      }
    ]
  }
}

## Bridge Analysis

{
  "target": "http://demo.lab.local",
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
        "artifacts/upload_request_01.json"
      ],
      "reasoning": "Uploaded content appears to trigger server-side processing consistent with a native parser or converter path.",
      "next_steps": [
        "Collect the parser binary, conversion worker, or file-processing service details.",
        "Preserve sample uploads and processing-related error artifacts."
      ],
      "suggested_target": "native_parser.bin"
    }
  ],
  "selected_bridge": {
    "bridge_type": "upload_to_native_parser",
    "confidence": "high",
    "supported_by": [
      "E-001",
      "artifacts/upload_request_01.json"
    ],
    "reasoning": "Uploaded content appears to trigger server-side processing consistent with a native parser or converter path.",
    "next_steps": [
      "Collect the parser binary, conversion worker, or file-processing service details.",
      "Preserve sample uploads and processing-related error artifacts."
    ],
    "suggested_target": "native_parser.bin"
  },
  "status": "bridge_selected",
  "reason": ""
}

## Pwn Triage

{
  "target_kind": "parser",
  "target_path_or_endpoint": "native_parser.bin",
  "exists": false,
  "basic_metadata": {
    "path": "native_parser.bin",
    "exists": false,
    "size_bytes": null,
    "suffix": ".bin",
    "platform_hint": "Windows",
    "notes": [
      "Confirm how this object became reachable from the Web layer.",
      "Record hashes or provenance later if reproducibility requires them.",
      "This metadata alone is not enough to claim exploitability."
    ]
  },
  "protection_summary": {
    "checksec_available": false,
    "checksec_result": null,
    "note": "Binary path does not exist yet; collect the artifact first, then rerun protection checks."
  },
  "triage_notes": [
    "Target classified heuristically as `parser`.",
    "This is an MVP-level triage profile, not a deep exploitability assessment.",
    "The target hint suggests a parser or converter surface exposed through content processing."
  ],
  "limitations": [
    "The suggested downstream target does not exist locally yet.",
    "Binary path does not exist yet; collect the artifact first, then rerun protection checks."
  ],
  "recommended_next_step": "Collect the real binary or service object and rerun triage with richer artifacts.",
  "scenario": "upload_to_native_parser",
  "target": "http://demo.lab.local",
  "selected_bridge": "upload_to_native_parser"
}

## Confidence And Gaps

- Selected bridge: `upload_to_native_parser`
- Bridge confidence: `high`
- Unresolved gaps:
  - The suggested downstream target does not exist locally yet.
  - Binary path does not exist yet; collect the artifact first, then rerun protection checks.

## Artifacts

- `web_recon`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs\20260519-002736-p0-upload-success\artifacts\web_recon.json`
- `bridge_analysis`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs\20260519-002736-p0-upload-success\artifacts\bridge_analysis.json`
- `pwn_triage`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs\20260519-002736-p0-upload-success\artifacts\pwn_triage.json`
