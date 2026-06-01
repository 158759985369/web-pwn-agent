"""Deterministic URL-driven raw Web collection for Phase 2A."""

from __future__ import annotations

import json
import mimetypes
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib import error, request
from urllib.parse import urljoin


REPO_ROOT = Path(__file__).resolve().parents[1]


def collect_web_materials(
    target_url: str,
    profile: str | dict[str, Any],
    artifact_dir: str,
) -> dict[str, Any]:
    artifact_root = Path(artifact_dir).resolve()
    artifact_root.mkdir(parents=True, exist_ok=True)

    profile_config, profile_error = _normalize_profile(profile)
    profile_name = profile_config["name"]

    if profile_error:
        return _failure_summary(
            target=target_url,
            profile=profile_name,
            requests_made=0,
            artifacts=[],
            error_message=profile_error,
            notes=["Collection stopped before issuing any requests."],
        )

    if profile_name not in {"basic_http", "upload_demo"}:
        return _failure_summary(
            target=target_url,
            profile=profile_name,
            requests_made=0,
            artifacts=[],
            error_message=f"Unsupported collection profile: {profile_name}",
            notes=["Collection stopped before issuing any requests."],
        )

    try:
        if profile_name == "basic_http":
            return _collect_basic_http(
                target_url=target_url,
                artifact_root=artifact_root,
                profile_config=profile_config,
            )
        return _collect_upload_demo(target_url=target_url, artifact_root=artifact_root)
    except FileNotFoundError as exc:
        return _failure_summary(
            target=target_url,
            profile=profile_name,
            requests_made=0,
            artifacts=[],
            error_message=str(exc),
            notes=["Required local demo input file was not found."],
        )


def _collect_basic_http(
    target_url: str,
    artifact_root: Path,
    profile_config: dict[str, Any],
) -> dict[str, Any]:
    artifacts: list[dict[str, Any]] = []
    requests_made = 0
    try:
        requests_made += 1
        payload = _issue_request(
            method="GET",
            url=urljoin(_ensure_trailing_slash(target_url), ""),
        )
        artifact = _save_raw_artifact(
            artifact_root=artifact_root,
            artifact_name="raw_root_response.json",
            route="/",
            method="GET",
            payload=payload,
        )
        artifacts.append(artifact)
    except Exception as exc:  # pragma: no cover - exercised by tests via summary shape
        return _failure_summary(
            target=target_url,
            profile="basic_http",
            requests_made=max(requests_made, 1),
            artifacts=artifacts,
            error_message=str(exc),
            notes=["Failed while collecting the baseline root response."],
        )

    if profile_config.get("include_health"):
        try:
            requests_made += 1
            payload = _issue_request(
                method="GET",
                url=urljoin(_ensure_trailing_slash(target_url), "health"),
            )
            artifact = _save_raw_artifact(
                artifact_root=artifact_root,
                artifact_name="raw_health_response.json",
                route="/health",
                method="GET",
                payload=payload,
            )
            artifacts.append(artifact)
        except Exception as exc:  # pragma: no cover
            return _failure_summary(
                target=target_url,
                profile="basic_http",
                requests_made=max(requests_made, 1),
                artifacts=artifacts,
                error_message=str(exc),
                notes=["Failed while collecting the optional health response."],
            )

    return {
        "target": target_url,
        "profile": "basic_http",
        "status": "completed",
        "requests_made": requests_made,
        "artifacts": artifacts,
        "notes": ["Collected the baseline root response successfully."],
    }


def _collect_upload_demo(target_url: str, artifact_root: Path) -> dict[str, Any]:
    sample_path = (
        REPO_ROOT
        / "examples"
        / "demo_upload_to_native_parser"
        / "inputs"
        / "sample_upload.txt"
    ).resolve()
    if not sample_path.exists():
        raise FileNotFoundError(f"Missing demo upload input file: {sample_path}")

    collection_plan = [
        ("raw_response_success.json", "/upload"),
        ("raw_response_weak.json", "/upload-weak"),
    ]
    artifacts: list[dict[str, Any]] = []
    requests_made = 0
    for artifact_name, route in collection_plan:
        try:
            requests_made += 1
            payload = _issue_upload_request(
                url=urljoin(_ensure_trailing_slash(target_url), route.lstrip("/")),
                upload_path=sample_path,
            )
            artifact = _save_raw_artifact(
                artifact_root=artifact_root,
                artifact_name=artifact_name,
                route=route,
                method="POST",
                payload=payload,
            )
            artifacts.append(artifact)
            if payload["response"]["status_code"] >= 400:
                return _failure_summary(
                    target=target_url,
                profile="upload_demo",
                requests_made=requests_made,
                artifacts=artifacts,
                error_message=(
                    f"Request to {route} returned HTTP {payload['response']['status_code']} {payload['response'].get('reason', '')}.".strip()
                ),
                notes=[f"Collection failed while requesting {route}."],
            )
        except Exception as exc:  # pragma: no cover - summary path validated via tests
            return _failure_summary(
                target=target_url,
                profile="upload_demo",
                requests_made=max(requests_made, 1),
                artifacts=artifacts,
                error_message=str(exc),
                notes=[f"Collection failed while requesting {route}."],
            )

    return {
        "target": target_url,
        "profile": "upload_demo",
        "status": "completed",
        "requests_made": requests_made,
        "artifacts": artifacts,
        "notes": ["Collected raw upload demo responses successfully."],
    }


def _issue_request(method: str, url: str) -> dict[str, Any]:
    http_request = request.Request(url=url, method=method)
    try:
        with request.urlopen(http_request, timeout=10) as response:
            body_bytes = response.read()
            return _build_payload(
                method=method,
                url=url,
                request_headers=dict(http_request.header_items()),
                body_description="No request body.",
                response=response,
                response_body=body_bytes,
            )
    except error.HTTPError as exc:
        body_bytes = exc.read()
        return _build_error_payload(
            method=method,
            url=url,
            request_headers=dict(http_request.header_items()),
            body_description="No request body.",
            status_code=exc.code,
            reason=str(exc.reason),
            response_headers=dict(exc.headers.items()) if exc.headers else {},
            response_body=body_bytes,
        )
    except error.URLError as exc:
        raise RuntimeError(f"Request to {url} failed: {_stringify_error(exc.reason)}") from exc


def _issue_upload_request(url: str, upload_path: Path) -> dict[str, Any]:
    boundary = "----WebPwnAgentPhase2ABoundary"
    filename = upload_path.name
    mime_type = mimetypes.guess_type(filename)[0] or "text/plain"
    file_bytes = upload_path.read_bytes()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: {mime_type}\r\n\r\n"
    ).encode("utf-8") + file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")

    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    http_request = request.Request(url=url, method="POST", data=body, headers=headers)
    try:
        with request.urlopen(http_request, timeout=10) as response:
            body_bytes = response.read()
            return _build_payload(
                method="POST",
                url=url,
                request_headers=headers,
                body_description=f"Uploaded {filename}",
                response=response,
                response_body=body_bytes,
            )
    except error.HTTPError as exc:
        body_bytes = exc.read()
        return _build_error_payload(
            method="POST",
            url=url,
            request_headers=headers,
            body_description=f"Uploaded {filename}",
            status_code=exc.code,
            reason=str(exc.reason),
            response_headers=dict(exc.headers.items()) if exc.headers else {},
            response_body=body_bytes,
        )
    except error.URLError as exc:
        raise RuntimeError(f"Request to {url} failed: {_stringify_error(exc.reason)}") from exc


def _build_payload(
    method: str,
    url: str,
    request_headers: dict[str, str],
    body_description: str,
    response: Any,
    response_body: bytes,
) -> dict[str, Any]:
    response_body_value: Any = _normalize_response_body(response_body)

    return {
        "request": {
            "method": method,
            "url": url,
            "headers": request_headers,
            "body_description": body_description,
        },
        "response": {
            "status_code": response.status,
            "headers": dict(response.headers.items()),
            "body": response_body_value,
            "reason": getattr(response, "reason", ""),
        },
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def _save_raw_artifact(
    artifact_root: Path,
    artifact_name: str,
    route: str,
    method: str,
    payload: dict[str, Any],
) -> dict[str, Any]:
    path = (artifact_root / artifact_name).resolve()
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return {
        "name": artifact_name,
        "path": str(path),
        "route": route,
        "method": method,
    }


def _failure_summary(
    target: str,
    profile: str,
    requests_made: int,
    artifacts: list[dict[str, Any]],
    error_message: str,
    notes: list[str],
) -> dict[str, Any]:
    return {
        "target": target,
        "profile": profile,
        "status": "collection_failed",
        "requests_made": requests_made,
        "artifacts": artifacts,
        "notes": notes,
        "error": error_message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def _ensure_trailing_slash(url: str) -> str:
    return url if url.endswith("/") else f"{url}/"


def _normalize_profile(profile: str | dict[str, Any]) -> tuple[dict[str, Any], str | None]:
    if isinstance(profile, str):
        return {"name": profile}, None
    if isinstance(profile, dict):
        name = profile.get("name")
        if not isinstance(name, str) or not name.strip():
            return {"name": ""}, "Invalid collection profile configuration: missing profile name."
        include_health = profile.get("include_health", False)
        if not isinstance(include_health, bool):
            return (
                {"name": name.strip()},
                "Invalid collection profile configuration: `include_health` must be a boolean.",
            )
        return {"name": name.strip(), "include_health": include_health}, None
    return {"name": ""}, "Invalid collection profile configuration: profile must be a string or object."


def _stringify_error(value: Any) -> str:
    return str(value)


def _normalize_response_body(response_body: bytes) -> Any:
    try:
        decoded_body = response_body.decode("utf-8")
    except UnicodeDecodeError:
        return {
            "kind": "binary",
            "encoding": "base64",
            "value": base64_encode(response_body),
        }

    try:
        return {
            "kind": "json",
            "value": json.loads(decoded_body),
        }
    except json.JSONDecodeError:
        return {
            "kind": "text",
            "encoding": "utf-8",
            "value": decoded_body,
        }


def base64_encode(value: bytes) -> str:
    import base64

    return base64.b64encode(value).decode("ascii")


def _build_error_payload(
    method: str,
    url: str,
    request_headers: dict[str, str],
    body_description: str,
    status_code: int,
    reason: str,
    response_headers: dict[str, str],
    response_body: bytes,
) -> dict[str, Any]:
    return {
        "request": {
            "method": method,
            "url": url,
            "headers": request_headers,
            "body_description": body_description,
        },
        "response": {
            "status_code": status_code,
            "headers": response_headers,
            "body": _normalize_response_body(response_body),
            "reason": reason,
        },
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
