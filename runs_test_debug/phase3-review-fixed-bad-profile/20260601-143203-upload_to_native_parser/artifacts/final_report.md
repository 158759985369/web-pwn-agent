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
  "findings": [],
  "url_driven_phase2d": {
    "target": "http://127.0.0.1:5000",
    "strategy": {
      "target": "http://127.0.0.1:5000",
      "status": "strategy_selection_failed",
      "error": "Unsupported profile hint: bad_hint",
      "notes": [
        "Strategy selection failed closed before Web collection."
      ]
    },
    "collection_summary": {
      "target": "http://127.0.0.1:5000",
      "profile": "",
      "status": "collection_planning_failed",
      "requests_made": 0,
      "artifacts": [],
      "error": "Unsupported profile hint: bad_hint",
      "strategy": {
        "target": "http://127.0.0.1:5000",
        "status": "strategy_selection_failed",
        "error": "Unsupported profile hint: bad_hint",
        "notes": [
          "Strategy selection failed closed before Web collection."
        ]
      },
      "notes": [
        "Collection stopped before issuing any requests."
      ]
    },
    "extracted_evidence": {
      "target": "http://127.0.0.1:5000",
      "scenario_hint": "",
      "findings": [],
      "status": "extraction_failed",
      "error": "Unsupported profile hint: bad_hint"
    },
    "status": "collection_planning_failed",
    "error": "Unsupported profile hint: bad_hint",
    "artifact_paths": {
      "collection_summary": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\runs_test_debug\\phase3-review-fixed-bad-profile\\20260601-143203-upload_to_native_parser\\artifacts\\collection_summary.json",
      "extracted_evidence": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\runs_test_debug\\phase3-review-fixed-bad-profile\\20260601-143203-upload_to_native_parser\\artifacts\\extracted_evidence.json"
    }
  },
  "url_driven_phase2c": {
    "target": "http://127.0.0.1:5000",
    "strategy": {
      "target": "http://127.0.0.1:5000",
      "status": "strategy_selection_failed",
      "error": "Unsupported profile hint: bad_hint",
      "notes": [
        "Strategy selection failed closed before Web collection."
      ]
    },
    "collection_summary": {
      "target": "http://127.0.0.1:5000",
      "profile": "",
      "status": "collection_planning_failed",
      "requests_made": 0,
      "artifacts": [],
      "error": "Unsupported profile hint: bad_hint",
      "strategy": {
        "target": "http://127.0.0.1:5000",
        "status": "strategy_selection_failed",
        "error": "Unsupported profile hint: bad_hint",
        "notes": [
          "Strategy selection failed closed before Web collection."
        ]
      },
      "notes": [
        "Collection stopped before issuing any requests."
      ]
    },
    "extracted_evidence": {
      "target": "http://127.0.0.1:5000",
      "scenario_hint": "",
      "findings": [],
      "status": "extraction_failed",
      "error": "Unsupported profile hint: bad_hint"
    },
    "status": "collection_planning_failed",
    "error": "Unsupported profile hint: bad_hint",
    "artifact_paths": {
      "collection_summary": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\runs_test_debug\\phase3-review-fixed-bad-profile\\20260601-143203-upload_to_native_parser\\artifacts\\collection_summary.json",
      "extracted_evidence": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\runs_test_debug\\phase3-review-fixed-bad-profile\\20260601-143203-upload_to_native_parser\\artifacts\\extracted_evidence.json"
    }
  },
  "findings_source": "url_driven_phase2d",
  "external_evidence_bundle": {
    "target": "http://127.0.0.1:5000",
    "scenario_hint": "",
    "findings": []
  }
}

## Bridge Analysis

{
  "target": "http://127.0.0.1:5000",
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

- `web_recon`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs_test_debug\phase3-review-fixed-bad-profile\20260601-143203-upload_to_native_parser\artifacts\web_recon.json`
- `bridge_analysis`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs_test_debug\phase3-review-fixed-bad-profile\20260601-143203-upload_to_native_parser\artifacts\bridge_analysis.json`
- `collection_summary`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs_test_debug\phase3-review-fixed-bad-profile\20260601-143203-upload_to_native_parser\artifacts\collection_summary.json`
- `extracted_evidence`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs_test_debug\phase3-review-fixed-bad-profile\20260601-143203-upload_to_native_parser\artifacts\extracted_evidence.json`
