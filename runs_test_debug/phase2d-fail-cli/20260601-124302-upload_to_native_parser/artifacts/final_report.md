# MVP P0 Run Report: upload_to_native_parser

## Summary

This MVP P0 report captures external evidence ingestion, normalized bridge analysis, fail-closed workflow behavior, and downstream triage output when justified.

## Run Context

- Target: `http://127.0.0.1:59999`
- Scenario: `upload_to_native_parser`
- Bridge status: `no_confident_bridge`

## Evidence Summary

{
  "target": "http://127.0.0.1:59999",
  "scheme": "http",
  "host": "127.0.0.1:59999",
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
  "findings": [],
  "url_driven_phase2c": {
    "target": "http://127.0.0.1:59999",
    "strategy": {
      "target": "http://127.0.0.1:59999",
      "collection_target": "http://127.0.0.1:59999",
      "status": "planned",
      "selected_profile": "basic_http",
      "reason": "Explicit profile hint `basic_http` was provided and is supported.",
      "requested_routes": [
        "/"
      ],
      "collection_mode": "deterministic",
      "collector_profile": "basic_http",
      "notes": [
        "Chosen to establish baseline reachability without claiming bridge evidence."
      ]
    },
    "collection_summary": {
      "target": "http://127.0.0.1:59999",
      "profile": "basic_http",
      "status": "collection_failed",
      "requests_made": 1,
      "artifacts": [],
      "notes": [
        "Failed while collecting the baseline root response."
      ],
      "error": "Request to http://127.0.0.1:59999/ failed: [WinError 10061] \u7531\u4e8e\u76ee\u6807\u8ba1\u7b97\u673a\u79ef\u6781\u62d2\u7edd\uff0c\u65e0\u6cd5\u8fde\u63a5\u3002",
      "timestamp": "2026-06-01T04:43:04.855405+00:00"
    },
    "extracted_evidence": {
      "target": "http://127.0.0.1:59999",
      "scenario_hint": "basic_http",
      "findings": [],
      "status": "extraction_failed",
      "error": "Collection failed before evidence extraction. Request to http://127.0.0.1:59999/ failed: [WinError 10061] \u7531\u4e8e\u76ee\u6807\u8ba1\u7b97\u673a\u79ef\u6781\u62d2\u7edd\uff0c\u65e0\u6cd5\u8fde\u63a5\u3002"
    },
    "status": "collection_failed"
  },
  "findings_source": "url_driven_phase2d",
  "external_evidence_bundle": {
    "target": "http://127.0.0.1:59999",
    "scenario_hint": "basic_http",
    "findings": []
  }
}

## Bridge Analysis

{
  "target": "http://127.0.0.1:59999",
  "scenario_hint": "upload_to_native_parser",
  "evidence_count": 0,
  "analyzed_finding_types": [],
  "candidates": [],
  "selected_bridge": null,
  "status": "no_confident_bridge",
  "reason": "No bridge rule had enough supporting evidence.",
  "recommended_next_evidence": [
    "No structured Web findings were available yet for scenario hint `upload_to_native_parser`.",
    "Collect route-level observations, request/response artifacts, and one bridge-relevant Web finding before attempting Pwn triage."
  ]
}

## Pwn Triage

No downstream triage was executed because the workflow failed closed before Pwn handoff.

## Confidence And Gaps

- Selected bridge: none
- Bridge confidence: `low`
- Unresolved gaps:
  - No structured Web findings were available yet for scenario hint `upload_to_native_parser`.
  - Collect route-level observations, request/response artifacts, and one bridge-relevant Web finding before attempting Pwn triage.

## Artifacts

- `web_recon`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs_test_debug\phase2d-fail-cli\20260601-124302-upload_to_native_parser\artifacts\web_recon.json`
- `bridge_analysis`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs_test_debug\phase2d-fail-cli\20260601-124302-upload_to_native_parser\artifacts\bridge_analysis.json`
