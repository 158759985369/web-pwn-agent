"""Minimal local upload demo service for the Web-Pwn workflow."""

from __future__ import annotations

from pathlib import Path

from flask import Flask, jsonify, request

from processor.parser_runner import process_file


APP_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = APP_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)


@app.get("/health")
def health() -> tuple[dict[str, str], int]:
    return {"status": "ok"}, 200


@app.post("/upload")
def upload() -> tuple[object, int]:
    return _handle_upload(mode="success")


@app.post("/upload-weak")
def upload_weak() -> tuple[object, int]:
    return _handle_upload(mode="weak")


def _handle_upload(mode: str) -> tuple[object, int]:
    uploaded = request.files.get("file")
    if uploaded is None or not uploaded.filename:
        return jsonify({"status": "error", "message": "No upload file provided."}), 400

    save_path = UPLOAD_DIR / uploaded.filename
    uploaded.save(save_path)

    processor_result = process_file(str(save_path), mode=mode)
    response = {
        "status": "processed" if processor_result["processed"] else "stored_only",
        "saved_path": str(save_path.relative_to(APP_DIR)),
        "processor_mode": processor_result["mode"],
        "processing_delay_seen": processor_result["processing_delay_seen"],
        "processor_result": processor_result,
    }
    return jsonify(response), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
