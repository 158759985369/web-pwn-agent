"""Evidence-driven bridge analysis helpers for the Web-Pwn workflow prototype."""

from __future__ import annotations

from typing import Any


def analyze_bridge(
    evidence_items: list[dict[str, Any]],
    target: str,
    scenario_hint: str | None = None,
) -> dict[str, Any]:
    """Evaluate structured Web evidence and return bridge candidates.

    The first version uses explicit rules instead of open-ended inference.
    It should fail closed when the observed evidence is too weak.
    """

    candidates: list[dict[str, Any]] = []

    upload_candidate = _rule_upload_to_native_parser(evidence_items)
    if upload_candidate:
        candidates.append(upload_candidate)

    ssrf_candidate = _rule_ssrf_to_internal_service(evidence_items)
    if ssrf_candidate:
        candidates.append(ssrf_candidate)

    rce_candidate = _rule_web_rce_to_local_binary(evidence_items)
    if rce_candidate:
        candidates.append(rce_candidate)

    file_read_candidate = _rule_file_read_to_binary_target(evidence_items)
    if file_read_candidate:
        candidates.append(file_read_candidate)

    source_leak_candidate = _rule_source_leak_to_native_surface(evidence_items)
    if source_leak_candidate:
        candidates.append(source_leak_candidate)

    selected_bridge = _select_best_candidate(candidates)
    if selected_bridge:
        return {
            "target": target,
            "scenario_hint": scenario_hint,
            "evidence_count": len(evidence_items),
            "analyzed_finding_types": sorted(
                {item.get("finding_type", "unknown") for item in evidence_items}
            ),
            "candidates": candidates,
            "selected_bridge": selected_bridge,
            "status": "bridge_selected",
            "reason": "",
        }

    return {
        "target": target,
        "scenario_hint": scenario_hint,
        "evidence_count": len(evidence_items),
        "analyzed_finding_types": sorted(
            {item.get("finding_type", "unknown") for item in evidence_items}
        ),
        "candidates": [],
        "selected_bridge": None,
        "status": "no_confident_bridge",
        "reason": "No bridge rule had enough supporting evidence.",
        "recommended_next_evidence": _recommended_next_evidence(evidence_items, scenario_hint),
    }


def _rule_upload_to_native_parser(evidence_items: list[dict[str, Any]]) -> dict[str, Any] | None:
    matching = [item for item in evidence_items if item.get("finding_type") == "upload"]
    if not matching:
        return None

    strong_indicator_count = 0
    supported_by: list[str] = []
    for item in matching:
        indicators = item.get("indicators", {})
        local_count = sum(
            1
            for key in (
                "parser_error_seen",
                "conversion_behavior_seen",
                "worker_or_queue_hint_seen",
                "file_processing_delay_seen",
            )
            if indicators.get(key)
        )
        strong_indicator_count += local_count
        if local_count:
            supported_by.extend(_evidence_refs(item))

    if strong_indicator_count == 0:
        return None

    confidence = "high" if strong_indicator_count >= 2 else "medium"
    return {
        "bridge_type": "upload_to_native_parser",
        "confidence": confidence,
        "supported_by": _dedupe(supported_by),
        "reasoning": "Uploaded content appears to trigger server-side processing consistent with a native parser or converter path.",
        "next_steps": [
            "Collect the parser binary, conversion worker, or file-processing service details.",
            "Preserve sample uploads and processing-related error artifacts.",
        ],
        "suggested_target": _suggested_target_from_items(matching, "native_parser.bin"),
    }


def _rule_ssrf_to_internal_service(evidence_items: list[dict[str, Any]]) -> dict[str, Any] | None:
    matching = [item for item in evidence_items if item.get("finding_type") == "ssrf"]
    if not matching:
        return None

    supported_by: list[str] = []
    internal_reach = False
    service_characteristic = False
    for item in matching:
        indicators = item.get("indicators", {})
        if any(indicators.get(key) for key in ("internal_host_reached", "private_ip_seen", "loopback_seen")):
            internal_reach = True
            supported_by.extend(_evidence_refs(item))
        if any(indicators.get(key) for key in ("service_banner_seen", "non_http_response_seen")) or indicators.get("protocol_hint"):
            service_characteristic = True
            supported_by.extend(_evidence_refs(item))

    if not internal_reach:
        return None

    confidence = "high" if service_characteristic else "medium"
    return {
        "bridge_type": "ssrf_to_internal_service",
        "confidence": confidence,
        "supported_by": _dedupe(supported_by),
        "reasoning": "The SSRF evidence suggests reachability into an internal service boundary with native-service characteristics.",
        "next_steps": [
            "Preserve the internal response artifacts and any service banners.",
            "Identify the reachable internal endpoint, protocol, or binary-backed service object.",
        ],
        "suggested_target": _suggested_target_from_items(matching, "internal_service.bin"),
    }


def _rule_web_rce_to_local_binary(evidence_items: list[dict[str, Any]]) -> dict[str, Any] | None:
    matching = [item for item in evidence_items if item.get("finding_type") == "rce"]
    if not matching:
        return None

    supported_by: list[str] = []
    score = 0
    for item in matching:
        indicators = item.get("indicators", {})
        local_score = sum(
            1
            for key in (
                "filesystem_path_seen",
                "process_name_seen",
                "binary_name_seen",
                "privileged_helper_seen",
            )
            if indicators.get(key)
        )
        if local_score:
            score += local_score
            supported_by.extend(_evidence_refs(item))

    if score == 0:
        return None

    confidence = "high" if score >= 2 else "medium"
    return {
        "bridge_type": "web_rce_to_local_binary",
        "confidence": confidence,
        "supported_by": _dedupe(supported_by),
        "reasoning": "The Web-side execution evidence exposes concrete local paths, process names, or binary identifiers that justify host-side triage.",
        "next_steps": [
            "Map command output to a concrete executable, helper, or daemon.",
            "Preserve command output that names local paths, binaries, or service context.",
        ],
        "suggested_target": _suggested_target_from_items(matching, "local_helper.bin"),
    }


def _rule_file_read_to_binary_target(evidence_items: list[dict[str, Any]]) -> dict[str, Any] | None:
    matching = [item for item in evidence_items if item.get("finding_type") == "file_read"]
    if not matching:
        return None

    supported_by: list[str] = []
    medium_signal = False
    high_signal = False
    for item in matching:
        indicators = item.get("indicators", {})
        if any(
            indicators.get(key)
            for key in (
                "config_file_seen",
                "container_manifest_seen",
                "supervisor_script_seen",
            )
        ):
            medium_signal = True
            supported_by.extend(_evidence_refs(item))
        if any(
            indicators.get(key)
            for key in (
                "binary_path_seen",
                "service_definition_seen",
                "build_artifact_reference_seen",
            )
        ):
            high_signal = True
            supported_by.extend(_evidence_refs(item))

    if not medium_signal and not high_signal:
        return None

    confidence = "high" if high_signal else "medium"
    return {
        "bridge_type": "artifact_leak_to_binary_target",
        "confidence": confidence,
        "supported_by": _dedupe(supported_by),
        "reasoning": "The file-read evidence exposes host-side artifacts that point toward a local binary, service definition, or deployment object.",
        "next_steps": [
            "Preserve leaked configuration, manifest, or service-definition files.",
            "Extract concrete binary paths, service objects, or build outputs for triage.",
        ],
        "suggested_target": _suggested_target_from_items(matching, "leaked_binary_target.bin"),
    }


def _rule_source_leak_to_native_surface(evidence_items: list[dict[str, Any]]) -> dict[str, Any] | None:
    matching = [item for item in evidence_items if item.get("finding_type") == "source_leak"]
    if not matching:
        return None

    supported_by: list[str] = []
    score = 0
    for item in matching:
        indicators = item.get("indicators", {})
        local_score = sum(
            1
            for key in (
                "parser_reference_seen",
                "native_library_reference_seen",
                "internal_service_reference_seen",
                "build_script_seen",
                "binary_artifact_reference_seen",
            )
            if indicators.get(key)
        )
        if local_score:
            score += local_score
            supported_by.extend(_evidence_refs(item))

    if score == 0:
        return None

    confidence = "high" if score >= 2 else "medium"
    return {
        "bridge_type": "source_disclosure_to_native_surface",
        "confidence": confidence,
        "supported_by": _dedupe(supported_by),
        "reasoning": "The source disclosure exposes direct references to native parsing, service, library, or binary artifact components.",
        "next_steps": [
            "Extract parser names, internal services, or build outputs from the leaked source tree.",
            "Collect the concrete binary or library target referenced by the leak.",
        ],
        "suggested_target": _suggested_target_from_items(matching, "native_surface.bin"),
    }


def _select_best_candidate(candidates: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not candidates:
        return None
    confidence_rank = {"low": 0, "medium": 1, "high": 2}
    return max(
        candidates,
        key=lambda item: (
            confidence_rank.get(item.get("confidence", "low"), 0),
            len(item.get("supported_by", [])),
        ),
    )


def _recommended_next_evidence(
    evidence_items: list[dict[str, Any]],
    scenario_hint: str | None,
) -> list[str]:
    finding_types = {item.get("finding_type") for item in evidence_items}
    if not finding_types and scenario_hint:
        return [
            f"No structured Web findings were available yet for scenario hint `{scenario_hint}`.",
            "Collect route-level observations, request/response artifacts, and one bridge-relevant Web finding before attempting Pwn triage.",
        ]

    if "upload" in finding_types:
        return [
            "Look for parser-like error responses, conversion behavior, or worker hints after upload.",
            "Preserve upload samples and processing-related output.",
        ]
    if "ssrf" in finding_types:
        return [
            "Confirm internal address reachability and preserve response artifacts.",
            "Look for service banners, protocol hints, or non-HTTP behavior.",
        ]
    if "rce" in finding_types:
        return [
            "Capture command output that reveals file paths, binaries, or process names.",
            "Map execution context to a concrete host-side object before Pwn triage.",
        ]
    if "file_read" in finding_types or "source_leak" in finding_types:
        return [
            "Extract concrete binary paths, service definitions, or build artifacts from the leaked material.",
            "Preserve the exact leaked files that justify host-side triage.",
        ]

    return [
        "Collect at least one bridge-relevant Web finding with structured indicators.",
        "Do not proceed to Pwn triage until the downstream target is evidenced more concretely.",
    ]


def _evidence_refs(item: dict[str, Any]) -> list[str]:
    refs: list[str] = []
    for key in ("state_evidence_id", "artifact_path"):
        value = item.get(key)
        if value:
            refs.append(str(value))
    return refs


def _suggested_target_from_items(items: list[dict[str, Any]], default: str) -> str:
    for item in items:
        target = item.get("suggested_target")
        if isinstance(target, str) and target.strip():
            return target.strip()
    return default


def _dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    deduped: list[str] = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        deduped.append(value)
    return deduped
