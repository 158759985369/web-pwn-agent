"""Lightweight Web-side tool skeletons for the phase-1 prototype."""

from __future__ import annotations

import json
import subprocess
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlparse


@dataclass
class CommandResult:
    """Simple structured wrapper for local command execution."""

    command: list[str]
    returncode: int
    stdout: str
    stderr: str
    cwd: str | None = None


@dataclass
class WebInfo:
    """Summary of a target Web surface for later workflow stages."""

    target: str
    scheme: str
    host: str
    path: str
    notes: list[str] = field(default_factory=list)
    next_questions: list[str] = field(default_factory=list)
    findings: list[dict[str, Any]] = field(default_factory=list)


SCENARIO_FINDING_SEEDS: dict[str, list[dict[str, Any]]] = {
    "upload_to_native_parser": [
        {
            "finding_type": "upload",
            "evidence_text": "Observed an upload behavior that appears to trigger server-side file processing.",
            "confidence": "medium",
            "artifact_path": "",
            "source_stage": "Web Recon",
            "indicators": {
                "accepted_extensions": ["jpg", "png"],
                "content_type_behavior": "multipart/form-data accepted",
                "parser_error_seen": False,
                "conversion_behavior_seen": True,
                "file_processing_delay_seen": True,
                "worker_or_queue_hint_seen": False,
            },
        }
    ],
    "ssrf_to_internal_pwn": [
        {
            "finding_type": "ssrf",
            "evidence_text": "Observed SSRF-like reachability toward a private network address with service-specific response clues.",
            "confidence": "medium",
            "artifact_path": "",
            "source_stage": "Web Recon",
            "indicators": {
                "internal_host_reached": True,
                "private_ip_seen": True,
                "loopback_seen": False,
                "service_banner_seen": True,
                "protocol_hint": "custom tcp service",
                "non_http_response_seen": True,
            },
        }
    ],
    "web_rce_to_local_pwn": [
        {
            "finding_type": "rce",
            "evidence_text": "Observed a Web-side execution primitive that leaks local filesystem and process context.",
            "confidence": "medium",
            "artifact_path": "",
            "source_stage": "Web Recon",
            "indicators": {
                "command_output_seen": True,
                "filesystem_path_seen": True,
                "process_name_seen": True,
                "binary_name_seen": True,
                "privileged_helper_seen": False,
                "service_control_hint_seen": False,
            },
        }
    ],
}


def run_command(
    command: Iterable[str],
    cwd: str | None = None,
    timeout: int = 15,
) -> dict[str, Any]:
    """Run a local command and return a dictionary-shaped result.

    TODO:
    - add richer stderr/stdout truncation rules;
    - add safe allowlists for higher-risk environments;
    - attach artifact saving hooks.
    """

    command_list = list(command)
    completed = subprocess.run(
        command_list,
        cwd=cwd,
        timeout=timeout,
        capture_output=True,
        text=True,
        check=False,
    )
    return asdict(
        CommandResult(
            command=command_list,
            returncode=completed.returncode,
            stdout=completed.stdout.strip(),
            stderr=completed.stderr.strip(),
            cwd=cwd,
        )
    )


def collect_web_info(target: str, scenario_hint: str | None = None) -> dict[str, Any]:
    """Return a readable Web-side summary for state tracking.

    This phase-1 implementation intentionally does not scan or exploit
    anything. It only normalizes target metadata and prompts the analyst
    toward the next evidence-backed questions.

    The optional `scenario_hint` keeps the prototype demo-friendly by seeding
    structured findings that the bridge analyzer can later interpret.
    """

    parsed = urlparse(target)
    scheme = parsed.scheme or "http"
    host = parsed.netloc or parsed.path
    path = parsed.path if parsed.netloc else "/"

    notes = [
        "Record the authorization scope before active testing.",
        "Capture route observations, upload points, and auth boundaries as artifacts.",
        "Do not escalate into bridge analysis without a confirmed Web-side finding.",
    ]
    next_questions = [
        "Which routes or parameters are observable?",
        "Is there evidence of file upload, file read, SSRF, or RCE behavior?",
        "What backend clues can be justified from responses or leaked assets?",
    ]
    findings = [dict(item) for item in SCENARIO_FINDING_SEEDS.get(scenario_hint or "", [])]

    return asdict(
        WebInfo(
            target=target,
            scheme=scheme,
            host=host,
            path=path or "/",
            notes=notes,
            next_questions=next_questions,
            findings=findings,
        )
    )


def _demo_output(target: str, scenario_hint: str | None = None) -> dict[str, Any]:
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "web_info": collect_web_info(target, scenario_hint=scenario_hint),
        "example_artifact_dir": str(Path("artifacts") / "web"),
    }


if __name__ == "__main__":
    import sys

    demo_target = sys.argv[1] if len(sys.argv) > 1 else "https://demo.lab.local"
    demo_scenario = sys.argv[2] if len(sys.argv) > 2 else None
    print(json.dumps(_demo_output(demo_target, demo_scenario), indent=2))
