"""Debugger-facing stubs for crash triage and backtrace capture."""

from __future__ import annotations

import json
from pathlib import Path
from shutil import which
from typing import Any

from web_tools import run_command


def run_gdb_backtrace(
    binary_path: str,
    input_path: str | None = None,
    timeout: int = 20,
) -> dict[str, Any]:
    """Capture a best-effort batch-mode backtrace.

    TODO:
    - add stdin/file redirection helpers;
    - support pwndbg/gef-specific adapters;
    - package generated logs as artifacts automatically.
    """

    gdb_path = which("gdb")
    if not gdb_path:
        return {
            "binary_path": binary_path,
            "input_path": input_path,
            "available": False,
            "note": "gdb is not installed in this environment.",
        }

    binary = Path(binary_path)
    if not binary.exists():
        return {
            "binary_path": binary_path,
            "input_path": input_path,
            "available": True,
            "error": "Binary path does not exist.",
        }

    command = [gdb_path, "--batch", "-ex", "run", "-ex", "bt"]
    if input_path:
        command.extend(["--args", str(binary), str(Path(input_path))])
    else:
        command.append(str(binary))

    result = run_command(command, timeout=timeout)
    return {
        "binary_path": binary_path,
        "input_path": input_path,
        "available": True,
        "result": result,
    }


if __name__ == "__main__":
    import sys

    demo_binary = sys.argv[1] if len(sys.argv) > 1 else "sample.bin"
    demo_input = sys.argv[2] if len(sys.argv) > 2 else None
    print(json.dumps(run_gdb_backtrace(demo_binary, demo_input), indent=2))
