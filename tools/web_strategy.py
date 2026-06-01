"""URL-driven collection strategy and Phase 2C orchestration."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import urlparse

try:
    from .evidence_extractor import extract_evidence_from_collection
    from .web_collector import collect_web_materials
except ImportError:  # pragma: no cover - supports direct tools/ sys.path imports
    from evidence_extractor import extract_evidence_from_collection
    from web_collector import collect_web_materials


SUPPORTED_PROFILES = {"upload_demo", "basic_http"}


def choose_collection_strategy(
    target_url: str,
    profile_hint: str | None = None,
    collection_preferences: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Choose a deterministic Phase 2A collection profile for a target URL."""

    target = _normalize_target(target_url)
    preferences = collection_preferences if isinstance(collection_preferences, dict) else {}

    target_validation_error = _validate_target_url(target)
    if target_validation_error:
        return {
            "target": target,
            "status": "strategy_selection_failed",
            "error": target_validation_error,
            "notes": ["Strategy selection failed closed before Web collection."],
        }

    if profile_hint:
        hint = profile_hint.strip()
        if hint not in SUPPORTED_PROFILES:
            return {
                "target": target,
                "status": "strategy_selection_failed",
                "error": f"Unsupported profile hint: {hint}",
                "notes": ["Strategy selection failed closed before Web collection."],
            }
        return _build_plan(
            target=target,
            collection_target=_collection_base_url(target),
            selected_profile=hint,
            reason=f"Explicit profile hint `{hint}` was provided and is supported.",
            preferences=preferences,
        )

    if _looks_like_upload_demo_target(target):
        return _build_plan(
            target=target,
            collection_target=_collection_base_url(target),
            selected_profile="upload_demo",
            reason="The target appears to match the local upload-to-parser demo path.",
            preferences=preferences,
        )

    return _build_plan(
        target=target,
        collection_target=_collection_base_url(target),
        selected_profile="basic_http",
        reason="No stronger URL or profile hint was present, so the safe baseline HTTP profile was selected.",
        preferences=preferences,
    )


def run_url_driven_collection(
    target_url: str,
    profile_hint: str | None,
    artifact_dir: str,
    collection_preferences: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Run Phase 2C strategy selection, Phase 2A collection, and Phase 2B extraction."""

    strategy = choose_collection_strategy(
        target_url=target_url,
        profile_hint=profile_hint,
        collection_preferences=collection_preferences,
    )
    if strategy.get("status") != "planned":
        error = str(strategy.get("error", "Strategy selection failed."))
        return {
            "target": _normalize_target(target_url),
            "strategy": strategy,
            "collection_summary": None,
            "extracted_evidence": _empty_failure_evidence(_normalize_target(target_url), error),
            "status": "collection_planning_failed",
            "error": error,
        }

    artifact_root = Path(artifact_dir).resolve()
    collection_summary = collect_web_materials(
        target_url=strategy["collection_target"],
        profile=strategy["collector_profile"],
        artifact_dir=artifact_root,
    )
    extracted_evidence = extract_evidence_from_collection(collection_summary)

    return {
        "target": _normalize_target(target_url),
        "strategy": strategy,
        "collection_summary": collection_summary,
        "extracted_evidence": extracted_evidence,
        "status": _orchestration_status(collection_summary, extracted_evidence),
    }


def _build_plan(
    target: str,
    collection_target: str,
    selected_profile: str,
    reason: str,
    preferences: dict[str, Any],
) -> dict[str, Any]:
    requested_routes = ["/upload", "/upload-weak"] if selected_profile == "upload_demo" else ["/"]
    collector_profile: str | dict[str, Any] = selected_profile

    if selected_profile == "basic_http" and preferences.get("include_health") is True:
        requested_routes.append("/health")
        collector_profile = {"name": "basic_http", "include_health": True}

    return {
        "target": target,
        "collection_target": collection_target,
        "status": "planned",
        "selected_profile": selected_profile,
        "reason": reason,
        "requested_routes": requested_routes,
        "collection_mode": "deterministic",
        "collector_profile": collector_profile,
        "notes": [_profile_note(selected_profile)],
    }


def _looks_like_upload_demo_target(target: str) -> bool:
    parsed = urlparse(target)
    path = parsed.path.rstrip("/")
    return path in {"/upload", "/upload-weak"}


def _collection_base_url(target: str) -> str:
    parsed = urlparse(target)
    return f"{parsed.scheme}://{parsed.netloc}"


def _orchestration_status(
    collection_summary: dict[str, Any],
    extracted_evidence: dict[str, Any],
) -> str:
    if collection_summary.get("status") != "completed":
        return "collection_failed"
    if extracted_evidence.get("status") != "completed":
        return "extraction_failed"
    return "completed"


def _empty_failure_evidence(target: str, error: str) -> dict[str, Any]:
    return {
        "target": target,
        "scenario_hint": "",
        "findings": [],
        "status": "extraction_failed",
        "error": error,
    }


def _profile_note(selected_profile: str) -> str:
    if selected_profile == "upload_demo":
        return "Chosen to exercise the deterministic upload-to-parser demo collection routes."
    return "Chosen to establish baseline reachability without claiming bridge evidence."


def _normalize_target(target_url: str) -> str:
    return target_url.strip() if isinstance(target_url, str) else ""


def _validate_target_url(target: str) -> str | None:
    if not target:
        return "A target URL is required."
    parsed = urlparse(target)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return f"Target must be a valid http or https URL: {target}"
    return None
