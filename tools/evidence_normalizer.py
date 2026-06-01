"""Evidence normalization helpers for the Web-Pwn MVP P0 flow."""

from __future__ import annotations

from typing import Any


CANONICAL_FINDING_TYPES = {
    "upload": "upload",
    "ssrf": "ssrf",
    "file_read": "file_read",
    "fileread": "file_read",
    "rce": "rce",
    "source_leak": "source_leak",
    "sourceleak": "source_leak",
}
CANONICAL_CONFIDENCE = {"low", "medium", "high"}


def normalize_evidence_bundle(bundle: dict[str, Any]) -> dict[str, Any]:
    """Normalize a raw evidence bundle into the internal P0 schema."""

    if not isinstance(bundle, dict):
        raise ValueError("Evidence bundle must be a JSON object.")

    findings = bundle.get("findings", [])
    if findings is None:
        findings = []
    if not isinstance(findings, list):
        raise ValueError("Evidence bundle field `findings` must be a list when present.")

    normalized_findings = [normalize_finding(finding, index) for index, finding in enumerate(findings, start=1)]
    target = bundle.get("target")
    scenario_hint = bundle.get("scenario_hint")

    return {
        "target": str(target).strip() if isinstance(target, str) else "",
        "scenario_hint": str(scenario_hint).strip() if isinstance(scenario_hint, str) else "",
        "findings": normalized_findings,
    }


def normalize_finding(finding: dict[str, Any], index: int) -> dict[str, Any]:
    """Normalize a single finding into the internal schema."""

    if not isinstance(finding, dict):
        raise ValueError(f"Finding #{index} must be an object.")

    finding_type_raw = str(finding.get("finding_type", "")).strip().lower()
    finding_type = CANONICAL_FINDING_TYPES.get(finding_type_raw, finding_type_raw or "unknown")

    confidence_raw = str(finding.get("confidence", "low")).strip().lower()
    confidence = confidence_raw if confidence_raw in CANONICAL_CONFIDENCE else "low"

    evidence_text = finding.get("evidence_text")
    if evidence_text is None:
        evidence_text = f"Finding #{index} did not include an explicit evidence description."

    indicators = finding.get("indicators", {})
    if not isinstance(indicators, dict):
        indicators = {}

    normalized = {
        "finding_type": finding_type,
        "evidence_text": str(evidence_text).strip(),
        "confidence": confidence,
        "artifact_path": _optional_string(finding.get("artifact_path")),
        "source_stage": _optional_string(finding.get("source_stage")) or "Web Recon",
        "indicators": indicators,
    }

    if "raw_source" in finding:
        normalized["raw_source"] = _optional_string(finding.get("raw_source"))
    if "state_evidence_id" in finding:
        normalized["state_evidence_id"] = _optional_string(finding.get("state_evidence_id"))
    if "suggested_target" in finding:
        normalized["suggested_target"] = _optional_string(finding.get("suggested_target"))

    return normalized


def _optional_string(value: Any) -> str:
    return str(value).strip() if isinstance(value, str) else ""
