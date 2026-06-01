# MVP P0 Run Report: upload_to_native_parser

## Summary

This MVP P0 report captures external evidence ingestion, normalized bridge analysis, fail-closed workflow behavior, and downstream triage output when justified.

## Run Context

- Target: `http://127.0.0.1:5000`
- Scenario: `upload_to_native_parser`
- Bridge status: `no_confident_bridge`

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
      "evidence_text": "Upload succeeded, but no parser-like processing behavior was observed.",
      "confidence": "low",
      "artifact_path": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\generated\\raw_response_weak.json",
      "source_stage": "Web Recon",
      "indicators": {
        "conversion_behavior_seen": false,
        "file_processing_delay_seen": false,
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
        "evidence_text": "Upload succeeded, but no parser-like processing behavior was observed.",
        "confidence": "low",
        "artifact_path": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\generated\\raw_response_weak.json",
        "source_stage": "Web Recon",
        "indicators": {
          "conversion_behavior_seen": false,
          "file_processing_delay_seen": false,
          "parser_error_seen": false
        },
        "suggested_target": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\examples\\demo_upload_to_native_parser\\app\\processor\\native_parser.bin",
        "state_evidence_id": "E-001"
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
  "candidates": [],
  "selected_bridge": null,
  "status": "no_confident_bridge",
  "reason": "No bridge rule had enough supporting evidence.",
  "recommended_next_evidence": [
    "Look for parser-like error responses, conversion behavior, or worker hints after upload.",
    "Preserve upload samples and processing-related output."
  ]
}

## Pwn Triage

No downstream triage was executed because the workflow failed closed before Pwn handoff.

## Confidence And Gaps

- Selected bridge: none
- Bridge confidence: `low`
- Unresolved gaps:
  - Look for parser-like error responses, conversion behavior, or worker hints after upload.
  - Preserve upload samples and processing-related output.

## Artifacts

- `web_recon`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs\20260519-021457-demo-upload-weak\artifacts\web_recon.json`
- `bridge_analysis`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs\20260519-021457-demo-upload-weak\artifacts\bridge_analysis.json`
