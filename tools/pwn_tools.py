"""Lightweight Pwn-side tool skeletons for the phase-1 prototype."""

from __future__ import annotations

import json
import platform
from dataclasses import asdict, dataclass, field
from pathlib import Path
from shutil import which
from typing import Any

from web_tools import run_command


@dataclass
class BinaryInfo:
    """Minimal binary metadata for early triage."""

    path: str
    exists: bool
    size_bytes: int | None
    suffix: str
    platform_hint: str
    notes: list[str] = field(default_factory=list)


def collect_binary_info(binary_path: str) -> dict[str, Any]:
    """Collect basic local metadata about a candidate binary or parser."""

    path = Path(binary_path)
    exists = path.exists()
    size = path.stat().st_size if exists and path.is_file() else None

    notes = [
        "Confirm how this object became reachable from the Web layer.",
        "Record hashes or provenance later if reproducibility requires them.",
        "This metadata alone is not enough to claim exploitability.",
    ]

    return asdict(
        BinaryInfo(
            path=str(path),
            exists=exists,
            size_bytes=size,
            suffix=path.suffix,
            platform_hint=platform.system(),
            notes=notes,
        )
    )


def collect_target_profile(target_hint: str) -> dict[str, Any]:
    """Collect a structured downstream target profile for P0 triage."""

    target_kind = _classify_target_kind(target_hint)
    basic_metadata = collect_binary_info(target_hint)
    checksec_result = run_checksec(target_hint)
    exists = basic_metadata["exists"]

    limitations = []
    if not exists:
        limitations.append("The suggested downstream target does not exist locally yet.")
    if not checksec_result.get("available", False):
        note = checksec_result.get("note")
        if note:
            limitations.append(note)

    triage_notes = [
        f"Target classified heuristically as `{target_kind}`.",
        "This is an MVP-level triage profile, not a deep exploitability assessment.",
    ]
    if target_kind == "internal_service":
        triage_notes.append("The target hint looks like a service-style object or endpoint rather than a local file.")
    elif target_kind == "parser":
        triage_notes.append("The target hint suggests a parser or converter surface exposed through content processing.")
    elif target_kind == "binary":
        triage_notes.append("The target hint looks like a binary path or executable-style artifact.")
    else:
        triage_notes.append("The target kind could not be classified beyond a generic downstream object.")

    protection_summary = {
        "checksec_available": checksec_result.get("available", False),
        "checksec_result": checksec_result.get("result"),
        "note": checksec_result.get("note", ""),
    }

    return {
        "target_kind": target_kind,
        "target_path_or_endpoint": target_hint,
        "exists": exists,
        "basic_metadata": basic_metadata,
        "protection_summary": protection_summary,
        "triage_notes": triage_notes,
        "limitations": limitations,
        "recommended_next_step": (
            "Collect the real binary or service object and rerun triage with richer artifacts."
            if not exists
            else "Extend triage with crash, parser, or protocol analysis artifacts."
        ),
    }


def run_checksec(binary_path: str) -> dict[str, Any]:
    """Run `checksec` when available, otherwise return a structured stub.

    TODO:
    - support platform-specific alternatives;
    - normalize output into named fields such as NX, PIE, RELRO, Canary.
    """

    path = Path(binary_path)
    if not path.exists():
        return {
            "binary_path": binary_path,
            "available": False,
            "result": None,
            "note": "Binary path does not exist yet; collect the artifact first, then rerun protection checks.",
        }

    tool = which("checksec")
    if not tool:
        return {
            "binary_path": binary_path,
            "available": False,
            "result": None,
            "note": "checksec is not installed in this environment; capture protections manually or add an adapter later.",
        }

    result = run_command([tool, "--file", binary_path])
    return {
        "binary_path": binary_path,
        "available": True,
        "result": result,
    }


def _classify_target_kind(target_hint: str) -> str:
    hint = target_hint.lower()
    if any(token in hint for token in ("service", "endpoint", "rpc", "tcp")):
        return "internal_service"
    if any(token in hint for token in ("parser", "convert", "decoder")):
        return "parser"
    if Path(target_hint).suffix or hint.endswith(".bin"):
        return "binary"
    return "unknown"


def _demo_output(binary_path: str) -> dict[str, Any]:
    return {
        "binary_info": collect_binary_info(binary_path),
        "checksec": run_checksec(binary_path),
        "target_profile": collect_target_profile(binary_path),
    }


if __name__ == "__main__":
    import sys

    demo_path = sys.argv[1] if len(sys.argv) > 1 else "sample.bin"
    print(json.dumps(_demo_output(demo_path), indent=2))
