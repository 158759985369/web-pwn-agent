"""Artifact helpers for state-centric workflow runs."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def save_artifact(
    artifact_name: str,
    content: str | dict[str, Any],
    artifact_dir: str = "artifacts",
) -> dict[str, Any]:
    """Save a text or JSON artifact and return structured metadata.

    TODO:
    - support binary blobs;
    - add hashing and indexing;
    - wire this into `state.md` auto-updates in a later phase.
    """

    base_dir = Path(artifact_dir)
    base_dir.mkdir(parents=True, exist_ok=True)

    safe_name = artifact_name.replace(" ", "_")
    path = base_dir / safe_name

    if isinstance(content, dict):
        if path.suffix != ".json":
            path = path.with_suffix(".json")
        path.write_text(json.dumps(content, indent=2), encoding="utf-8")
        artifact_type = "json"
    else:
        path.write_text(content, encoding="utf-8")
        artifact_type = "text"

    return {
        "artifact_name": artifact_name,
        "artifact_type": artifact_type,
        "path": str(path),
        "saved_at": datetime.now(timezone.utc).isoformat(),
    }


if __name__ == "__main__":
    demo = save_artifact(
        artifact_name="demo_observation.txt",
        content="TODO: replace with real captured evidence.",
    )
    print(json.dumps(demo, indent=2))
