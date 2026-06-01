"""Evidence extraction from Phase 2A raw Web collection artifacts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


PROFILE_SCENARIO_HINTS = {
    "upload_demo": "upload_to_native_parser",
    "basic_http": "basic_http",
}


def extract_evidence_from_collection(collection_summary: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(collection_summary, dict):
        return _failure_bundle("", "", "Collection summary must be a JSON object.")

    target = _optional_string(collection_summary.get("target"))
    profile = _optional_string(collection_summary.get("profile"))
    collection_status = _optional_string(collection_summary.get("status"))
    artifacts = collection_summary.get("artifacts")

    if not target:
        return _failure_bundle(target, profile, "Collection summary is missing target.")
    if collection_status not in {"completed", "collection_failed"}:
        return _failure_bundle(target, profile, f"Unsupported collection status: {collection_status or '<missing>'}")
    if collection_status == "collection_failed":
        collection_error = _optional_string(collection_summary.get("error"))
        error = "Collection failed before evidence extraction."
        if collection_error:
            error = f"{error} {collection_error}"
        return _failure_bundle(target, profile, error)
    if not isinstance(artifacts, list):
        return _failure_bundle(target, profile, "Collection summary has an invalid artifacts list.")

    raw_artifact_paths: list[str] = []
    for artifact in artifacts:
        if not isinstance(artifact, dict):
            return _failure_bundle(target, profile, "Collection summary contains an unsupported artifact entry.")
        artifact_path = _optional_string(artifact.get("path"))
        if not artifact_path:
            return _failure_bundle(target, profile, "Collection summary contains an artifact without a path.")
        raw_artifact_paths.append(artifact_path)

    return extract_evidence_from_artifacts(
        target=target,
        profile=profile,
        raw_artifact_paths=raw_artifact_paths,
    )


def extract_evidence_from_artifacts(
    target: str,
    profile: str,
    raw_artifact_paths: list[str],
) -> dict[str, Any]:
    if profile not in PROFILE_SCENARIO_HINTS:
        return _failure_bundle(target, profile, f"Unsupported extraction profile: {profile}")

    findings: list[dict[str, Any]] = []

    for raw_path in raw_artifact_paths:
        try:
            artifact_path = Path(raw_path).resolve()
            artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return _failure_bundle(target, profile, f"Raw artifact file could not be found: {raw_path}")
        except json.JSONDecodeError as exc:
            return _failure_bundle(target, profile, f"Raw artifact file could not be parsed: {raw_path} ({exc.msg})")
        except OSError as exc:
            return _failure_bundle(target, profile, f"Raw artifact file could not be read: {raw_path} ({exc})")

        if not isinstance(artifact, dict):
            return _failure_bundle(target, profile, f"unsupported artifact structure in {raw_path}")

        body = _response_body_value(artifact)
        if body is None:
            return _failure_bundle(target, profile, f"unsupported artifact structure in {raw_path}")

        if profile == "upload_demo" and _artifact_route(artifact) in {"/upload", "/upload-weak"}:
            finding = _extract_upload_finding(body, artifact_path)
            if finding:
                findings.append(finding)

    return {
        "target": target,
        "scenario_hint": PROFILE_SCENARIO_HINTS.get(profile, profile),
        "findings": findings,
        "status": "completed",
    }


def _response_body_value(artifact: dict[str, Any]) -> dict[str, Any] | None:
    response = artifact.get("response")
    if not isinstance(response, dict):
        return None
    body = response.get("body")
    if isinstance(body, dict) and body.get("kind") == "json":
        value = body.get("value")
        return value if isinstance(value, dict) else None
    return body if isinstance(body, dict) else None


def _artifact_route(artifact: dict[str, Any]) -> str:
    request = artifact.get("request")
    if not isinstance(request, dict):
        return ""
    url = request.get("url")
    if not isinstance(url, str):
        return ""
    return urlparse(url).path


def _extract_upload_finding(
    body: dict[str, Any],
    artifact_path: Path,
) -> dict[str, Any] | None:
    if (
        body.get("status") == "processed"
        and body.get("processor_mode") == "parser_like"
        and body.get("processing_delay_seen") is True
    ):
        return _build_upload_finding(
            evidence_text="Upload triggered file-processing behavior and parser-like backend handling.",
            confidence="medium",
            artifact_path=artifact_path,
            conversion_behavior_seen=True,
            file_processing_delay_seen=True,
            processor_result=body.get("processor_result"),
        )

    if (
        body.get("status") == "stored_only"
        and body.get("processor_mode") in {"stored_only", "none", None}
        and body.get("processing_delay_seen") is False
    ):
        return _build_upload_finding(
            evidence_text="Upload succeeded, but no parser-like processing behavior was observed.",
            confidence="low",
            artifact_path=artifact_path,
            conversion_behavior_seen=False,
            file_processing_delay_seen=False,
            processor_result=body.get("processor_result"),
        )

    return None


def _build_upload_finding(
    evidence_text: str,
    confidence: str,
    artifact_path: Path,
    conversion_behavior_seen: bool,
    file_processing_delay_seen: bool,
    processor_result: Any,
) -> dict[str, Any]:
    if not isinstance(processor_result, dict):
        processor_result = {}

    finding: dict[str, Any] = {
        "finding_type": "upload",
        "evidence_text": evidence_text,
        "confidence": confidence,
        "artifact_path": str(artifact_path),
        "source_stage": "Web Recon",
        "indicators": {
            "conversion_behavior_seen": conversion_behavior_seen,
            "file_processing_delay_seen": file_processing_delay_seen,
            "parser_error_seen": bool(processor_result.get("parser_error_seen", False)),
        },
    }
    suggested_target = processor_result.get("suggested_target")
    if isinstance(suggested_target, str) and suggested_target.strip():
        finding["suggested_target"] = suggested_target.strip()
    return finding


def _failure_bundle(target: str, profile: str, error: str) -> dict[str, Any]:
    return {
        "target": target,
        "scenario_hint": PROFILE_SCENARIO_HINTS.get(profile, profile),
        "findings": [],
        "status": "extraction_failed",
        "error": error,
    }


def _optional_string(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""
