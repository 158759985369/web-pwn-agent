"""Generate raw response and evidence artifacts for the minimal upload demo."""

from __future__ import annotations

import json
from pathlib import Path
from urllib import request


DEMO_DIR = Path(__file__).resolve().parent
INPUT_FILE = DEMO_DIR / "inputs" / "sample_upload.txt"
GENERATED_DIR = DEMO_DIR / "generated"
TARGET = "http://127.0.0.1:5000"
SUGGESTED_TARGET = str((DEMO_DIR / "app" / "processor" / "native_parser.bin").resolve())


def main() -> None:
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)

    success_response = _upload_file("/upload")
    weak_response = _upload_file("/upload-weak")

    success_raw_path = GENERATED_DIR / "raw_response_success.json"
    weak_raw_path = GENERATED_DIR / "raw_response_weak.json"
    success_raw_path.write_text(json.dumps(success_response, indent=2), encoding="utf-8")
    weak_raw_path.write_text(json.dumps(weak_response, indent=2), encoding="utf-8")

    success_evidence = {
        "target": TARGET,
        "scenario_hint": "upload_to_native_parser",
        "findings": [
            {
                "finding_type": "upload",
                "evidence_text": "Upload triggered file-processing behavior and parser-like backend handling.",
                "confidence": "medium",
                "artifact_path": str(success_raw_path.resolve()),
                "source_stage": "Web Recon",
                "suggested_target": SUGGESTED_TARGET,
                "indicators": {
                    "conversion_behavior_seen": True,
                    "file_processing_delay_seen": bool(success_response.get("processing_delay_seen")),
                    "parser_error_seen": False,
                },
            }
        ],
    }
    weak_evidence = {
        "target": TARGET,
        "scenario_hint": "upload_to_native_parser",
        "findings": [
            {
                "finding_type": "upload",
                "evidence_text": "Upload succeeded, but no parser-like processing behavior was observed.",
                "confidence": "low",
                "artifact_path": str(weak_raw_path.resolve()),
                "source_stage": "Web Recon",
                "suggested_target": SUGGESTED_TARGET,
                "indicators": {
                    "conversion_behavior_seen": False,
                    "file_processing_delay_seen": bool(weak_response.get("processing_delay_seen")),
                    "parser_error_seen": False,
                },
            }
        ],
    }

    (GENERATED_DIR / "evidence_success.json").write_text(
        json.dumps(success_evidence, indent=2), encoding="utf-8"
    )
    (GENERATED_DIR / "evidence_weak.json").write_text(
        json.dumps(weak_evidence, indent=2), encoding="utf-8"
    )


def _upload_file(route: str) -> dict[str, object]:
    boundary = "----webpwnagentdemo"
    file_bytes = INPUT_FILE.read_bytes()
    payload = (
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="file"; filename="sample_upload.txt"\r\n'
        "Content-Type: text/plain\r\n\r\n"
    ).encode("utf-8") + file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")

    req = request.Request(
        TARGET + route,
        data=payload,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with request.urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


if __name__ == "__main__":
    main()
