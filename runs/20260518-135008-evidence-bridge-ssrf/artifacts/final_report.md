# Run Summary: ssrf_to_internal_pwn

## Summary

This report summarizes a prototype run that collected structured Web evidence, selected an evidence-backed bridge candidate, and produced a first-pass native triage artifact.

## Web Recon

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
      "evidence_text": "Observed SSRF-like reachability toward a private network address with service-specific response clues.",
      "confidence": "medium",
      "artifact_path": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\runs\\20260518-135008-evidence-bridge-ssrf\\artifacts\\web_recon.json",
      "source_stage": "Web Recon",
      "indicators": {
        "internal_host_reached": true,
        "private_ip_seen": true,
        "loopback_seen": false,
        "service_banner_seen": true,
        "protocol_hint": "custom tcp service",
        "non_http_response_seen": true
      },
      "state_evidence_id": "E-001"
    }
  ]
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
        "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\runs\\20260518-135008-evidence-bridge-ssrf\\artifacts\\web_recon.json"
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
      "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\runs\\20260518-135008-evidence-bridge-ssrf\\artifacts\\web_recon.json"
    ],
    "reasoning": "The SSRF evidence suggests reachability into an internal service boundary with native-service characteristics.",
    "next_steps": [
      "Preserve the internal response artifacts and any service banners.",
      "Identify the reachable internal endpoint, protocol, or binary-backed service object."
    ],
    "suggested_target": "internal_service.bin"
  },
  "status": "bridge_selected"
}

## Pwn Triage

{
  "scenario": "ssrf_to_internal_pwn",
  "target": "http://demo.lab.local",
  "selected_bridge": "ssrf_to_internal_service",
  "binary_info": {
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
  "checksec": {
    "binary_path": "internal_service.bin",
    "available": false,
    "result": null,
    "note": "Binary path does not exist yet; collect the artifact first, then rerun protection checks."
  }
}
