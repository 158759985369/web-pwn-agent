"""Parser-like downstream processor for the minimal upload demo."""

from __future__ import annotations

import hashlib
import time
from pathlib import Path
from typing import Any


PROCESSOR_DIR = Path(__file__).resolve().parent
NATIVE_PARSER_PLACEHOLDER = PROCESSOR_DIR / "native_parser.bin"


def process_file(file_path: str, mode: str = "success") -> dict[str, Any]:
    """Simulate a parser-like backend handling step."""

    path = Path(file_path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()

    if mode == "weak":
        return {
            "processed": False,
            "mode": "stored_only",
            "processing_delay_seen": False,
            "parser_error_seen": False,
            "processor_log": "File stored but no parser-like backend processing was triggered.",
            "suggested_target": str(NATIVE_PARSER_PLACEHOLDER.resolve()),
            "sha256": digest,
        }

    time.sleep(0.2)
    return {
        "processed": True,
        "mode": "parser_like",
        "processing_delay_seen": True,
        "parser_error_seen": False,
        "processor_log": "Simulated parser worker accepted the file and completed backend processing.",
        "suggested_target": str(NATIVE_PARSER_PLACEHOLDER.resolve()),
        "sha256": digest,
    }
