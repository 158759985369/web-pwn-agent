# MVP P0 Run Report: upload_to_native_parser

## Summary

This MVP P0 report captures external evidence ingestion, normalized bridge analysis, fail-closed workflow behavior, and downstream triage output when justified.

## Run Context

- Target: `http://demo.lab.local`
- Scenario: `upload_to_native_parser`
- Bridge status: `no_confident_bridge`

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
  "findings": [],
  "findings_source": "external_evidence",
  "external_evidence_bundle": {
    "target": "http://demo.lab.local",
    "scenario_hint": "upload_to_native_parser",
    "findings": []
  }
}

## Bridge Analysis

{
  "target": "http://demo.lab.local",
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

- `web_recon`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs\20260519-002736-p0-empty-findings\artifacts\web_recon.json`
- `bridge_analysis`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs\20260519-002736-p0-empty-findings\artifacts\bridge_analysis.json`
