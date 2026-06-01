"""External evidence loading helpers for the Web-Pwn MVP P0 flow."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_evidence_file(path: str) -> dict[str, Any]:
    """Load a JSON evidence file and return the parsed object unchanged."""

    evidence_path = Path(path)
    if not evidence_path.exists():
        raise FileNotFoundError(f"Evidence file does not exist: {evidence_path}")
    if evidence_path.suffix.lower() != ".json":
        raise ValueError("P0 only supports JSON evidence files.")

    try:
        return json.loads(evidence_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON evidence file: {evidence_path}") from exc
