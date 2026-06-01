# MVP P0 Run Report: ssrf_to_internal_pwn

## Summary

This MVP P0 report captures external evidence ingestion, normalized bridge analysis, fail-closed workflow behavior, and downstream triage output when justified.

## Run Context

- Target: `http://demo.lab.local`
- Scenario: `ssrf_to_internal_pwn`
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
      "finding_type": "ssrf",
      "evidence_text": "Observed SSRF reachability to a private network address with a non-HTTP service response.",
      "confidence": "medium",
      "artifact_path": "artifacts/ssrf_probe_01.json",
      "source_stage": "Web Recon",
      "indicators": {
        "internal_host_reached": true,
        "private_ip_seen": true,
        "service_banner_seen": true,
        "non_http_response_seen": true,
        "protocol_hint": "custom tcp banner"
      },
      "state_evidence_id": "E-001"
    }
  ],
  "findings_source": "external_evidence",
  "external_evidence_bundle": {
    "target": "http://demo.lab.local",
    "scenario_hint": "ssrf_to_internal_pwn",
    "findings": [
      {
        "finding_type": "ssrf",
        "evidence_text": "Observed SSRF reachability to a private network address with a non-HTTP service response.",
        "confidence": "medium",
        "artifact_path": "artifacts/ssrf_probe_01.json",
        "source_stage": "Web Recon",
        "indicators": {
          "internal_host_reached": true,
          "private_ip_seen": true,
          "service_banner_seen": true,
          "non_http_response_seen": true,
          "protocol_hint": "custom tcp banner"
        },
        "state_evidence_id": "E-001"
      }
    ]
  }
}

## Bridge Analysis

{
  "target": "http://demo.lab.local",
  "scenario_hint": "ssrf_to_internal_pwn",
  "evidence_count": 1,
  "analyzed_finding_types": [
    "ssrf"
  ],
  "candidates": [
    {
      "bridge_type": "ssrf_to_internal_service",
      "confidence": "high",
      "supported_by": [
        "E-001",
        "artifacts/ssrf_probe_01.json"
      ],
      "reasoning": "The SSRF evidence suggests reachability into an internal service boundary with native-service characteristics.",
      "next_steps": [
        "Preserve the internal response artifacts and any service banners.",
        "Identify the reachable internal endpoint, protocol, or binary-backed service object."
      ],
      "suggested_target": "internal_service.bin"
    }
  ],
  "selected_bridge": {
    "bridge_type": "ssrf_to_internal_service",
    "confidence": "high",
    "supported_by": [
      "E-001",
      "artifacts/ssrf_probe_01.json"
    ],
    "reasoning": "The SSRF evidence suggests reachability into an internal service boundary with native-service characteristics.",
    "next_steps": [
      "Preserve the internal response artifacts and any service banners.",
      "Identify the reachable internal endpoint, protocol, or binary-backed service object."
    ],
    "suggested_target": "internal_service.bin"
  },
  "status": "bridge_selected",
  "reason": ""
}

## Pwn Triage

{
  "target_kind": "internal_service",
  "target_path_or_endpoint": "internal_service.bin",
  "exists": false,
  "basic_metadata": {
    "path": "internal_service.bin",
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
    "Target classified heuristically as `internal_service`.",
    "This is an MVP-level triage profile, not a deep exploitability assessment.",
    "The target hint looks like a service-style object or endpoint rather than a local file."
  ],
  "limitations": [
    "The suggested downstream target does not exist locally yet.",
    "Binary path does not exist yet; collect the artifact first, then rerun protection checks."
  ],
  "recommended_next_step": "Collect the real binary or service object and rerun triage with richer artifacts.",
  "scenario": "ssrf_to_internal_pwn",
  "target": "http://demo.lab.local",
  "selected_bridge": "ssrf_to_internal_service"
}

## Confidence And Gaps

- Selected bridge: `ssrf_to_internal_service`
- Bridge confidence: `high`
- Unresolved gaps:
  - The suggested downstream target does not exist locally yet.
  - Binary path does not exist yet; collect the artifact first, then rerun protection checks.

## Artifacts

- `web_recon`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs\20260519-002736-p0-ssrf-success\artifacts\web_recon.json`
- `bridge_analysis`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs\20260519-002736-p0-ssrf-success\artifacts\bridge_analysis.json`
- `pwn_triage`: `C:\Users\sliverhand\Desktop\web-pwn-agent\runs\20260519-002736-p0-ssrf-success\artifacts\pwn_triage.json`
