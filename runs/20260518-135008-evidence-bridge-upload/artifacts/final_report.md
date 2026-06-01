# Run Summary: upload_to_native_parser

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
      "finding_type": "upload",
      "evidence_text": "Observed an upload behavior that appears to trigger server-side file processing.",
      "confidence": "medium",
      "artifact_path": "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\runs\\20260518-135008-evidence-bridge-upload\\artifacts\\web_recon.json",
      "source_stage": "Web Recon",
      "indicators": {
        "accepted_extensions": [
          "jpg",
          "png"
        ],
        "content_type_behavior": "multipart/form-data accepted",
        "parser_error_seen": false,
        "conversion_behavior_seen": true,
        "file_processing_delay_seen": true,
        "worker_or_queue_hint_seen": false
      },
      "state_evidence_id": "E-001"
    }
  ]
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
        "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\runs\\20260518-135008-evidence-bridge-upload\\artifacts\\web_recon.json"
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
      "C:\\Users\\sliverhand\\Desktop\\web-pwn-agent\\runs\\20260518-135008-evidence-bridge-upload\\artifacts\\web_recon.json"
    ],
    "reasoning": "Uploaded content appears to trigger server-side processing consistent with a native parser or converter path.",
    "next_steps": [
      "Collect the parser binary, conversion worker, or file-processing service details.",
      "Preserve sample uploads and processing-related error artifacts."
    ],
    "suggested_target": "native_parser.bin"
  },
  "status": "bridge_selected"
}

## Pwn Triage

{
  "scenario": "upload_to_native_parser",
  "target": "http://demo.lab.local",
  "selected_bridge": "upload_to_native_parser",
  "binary_info": {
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
  "checksec": {
    "binary_path": "native_parser.bin",
    "available": false,
    "result": null,
    "note": "Binary path does not exist yet; collect the artifact first, then rerun protection checks."
  }
}
