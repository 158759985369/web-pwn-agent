import json
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = REPO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from evidence_extractor import extract_evidence_from_artifacts, extract_evidence_from_collection
from evidence_normalizer import normalize_evidence_bundle


class EvidenceExtractorTests(unittest.TestCase):
    def _write_artifact(
        self,
        directory: str,
        name: str,
        route: str,
        body_value: object,
        method: str = "POST",
        status_code: int = 200,
    ) -> Path:
        artifact_path = Path(directory) / name
        artifact_path.write_text(
            json.dumps(
                {
                    "request": {
                        "method": method,
                        "url": f"http://127.0.0.1:5000{route}",
                        "headers": {"Content-Type": "application/json"},
                        "body_description": "Test request.",
                    },
                    "response": {
                        "status_code": status_code,
                        "headers": {"Content-Type": "application/json"},
                        "body": {"kind": "json", "value": body_value},
                    },
                    "timestamp": "2026-05-31T00:00:00+00:00",
                }
            ),
            encoding="utf-8",
        )
        return artifact_path

    def test_extracts_upload_success_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_path = Path(temp_dir) / "raw_response_success.json"
            suggested_target = str((Path(temp_dir) / "native_parser.bin").resolve())
            artifact_path.write_text(
                json.dumps(
                    {
                        "request": {
                            "method": "POST",
                            "url": "http://127.0.0.1:5000/upload",
                            "headers": {"Content-Type": "multipart/form-data"},
                            "body_description": "Uploaded sample_upload.txt",
                        },
                        "response": {
                            "status_code": 200,
                            "headers": {"Content-Type": "application/json"},
                            "body": {
                                "kind": "json",
                                "value": {
                                    "status": "processed",
                                    "processor_mode": "parser_like",
                                    "processing_delay_seen": True,
                                    "processor_result": {
                                        "parser_error_seen": False,
                                        "suggested_target": suggested_target,
                                    },
                                },
                            },
                        },
                        "timestamp": "2026-05-31T00:00:00+00:00",
                    }
                ),
                encoding="utf-8",
            )

            bundle = extract_evidence_from_artifacts(
                target="http://127.0.0.1:5000",
                profile="upload_demo",
                raw_artifact_paths=[str(artifact_path)],
            )

            self.assertEqual(bundle["target"], "http://127.0.0.1:5000")
            self.assertEqual(bundle["scenario_hint"], "upload_to_native_parser")
            self.assertEqual(bundle["status"], "completed")
            self.assertEqual(len(bundle["findings"]), 1)
            finding = bundle["findings"][0]
            self.assertEqual(finding["finding_type"], "upload")
            self.assertEqual(finding["confidence"], "medium")
            self.assertEqual(finding["artifact_path"], str(artifact_path.resolve()))
            self.assertEqual(finding["source_stage"], "Web Recon")
            self.assertEqual(finding["suggested_target"], suggested_target)
            self.assertEqual(
                finding["indicators"],
                {
                    "conversion_behavior_seen": True,
                    "file_processing_delay_seen": True,
                    "parser_error_seen": False,
                },
            )

    def test_extracts_upload_weak_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            suggested_target = str((Path(temp_dir) / "native_parser.bin").resolve())
            artifact_path = self._write_artifact(
                directory=temp_dir,
                name="raw_response_weak.json",
                route="/upload-weak",
                body_value={
                    "status": "stored_only",
                    "processor_mode": "stored_only",
                    "processing_delay_seen": False,
                    "processor_result": {
                        "parser_error_seen": False,
                        "suggested_target": suggested_target,
                    },
                },
            )

            bundle = extract_evidence_from_artifacts(
                target="http://127.0.0.1:5000",
                profile="upload_demo",
                raw_artifact_paths=[str(artifact_path)],
            )

            self.assertEqual(bundle["status"], "completed")
            self.assertEqual(len(bundle["findings"]), 1)
            finding = bundle["findings"][0]
            self.assertEqual(finding["finding_type"], "upload")
            self.assertEqual(finding["confidence"], "low")
            self.assertEqual(
                finding["evidence_text"],
                "Upload succeeded, but no parser-like processing behavior was observed.",
            )
            self.assertEqual(finding["suggested_target"], suggested_target)
            self.assertEqual(
                finding["indicators"],
                {
                    "conversion_behavior_seen": False,
                    "file_processing_delay_seen": False,
                    "parser_error_seen": False,
                },
            )

    def test_basic_http_returns_empty_findings_for_baseline_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_path = self._write_artifact(
                directory=temp_dir,
                name="raw_root_response.json",
                route="/",
                body_value={"message": "not found"},
                method="GET",
                status_code=404,
            )

            bundle = extract_evidence_from_artifacts(
                target="http://127.0.0.1:5000",
                profile="basic_http",
                raw_artifact_paths=[str(artifact_path)],
            )

            self.assertEqual(bundle["target"], "http://127.0.0.1:5000")
            self.assertEqual(bundle["scenario_hint"], "basic_http")
            self.assertEqual(bundle["status"], "completed")
            self.assertEqual(bundle["findings"], [])

    def test_basic_http_does_not_apply_upload_extraction_rules(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_path = self._write_artifact(
                directory=temp_dir,
                name="raw_root_response.json",
                route="/",
                body_value={
                    "status": "processed",
                    "processor_mode": "parser_like",
                    "processing_delay_seen": True,
                    "processor_result": {"parser_error_seen": False},
                },
                method="GET",
            )

            bundle = extract_evidence_from_artifacts(
                target="http://127.0.0.1:5000",
                profile="basic_http",
                raw_artifact_paths=[str(artifact_path)],
            )

            self.assertEqual(bundle["status"], "completed")
            self.assertEqual(bundle["findings"], [])

    def test_upload_demo_ignores_artifacts_from_unsupported_routes(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_path = self._write_artifact(
                directory=temp_dir,
                name="raw_admin_response.json",
                route="/admin",
                body_value={
                    "status": "processed",
                    "processor_mode": "parser_like",
                    "processing_delay_seen": True,
                    "processor_result": {"parser_error_seen": False},
                },
                method="GET",
            )

            bundle = extract_evidence_from_artifacts(
                target="http://127.0.0.1:5000",
                profile="upload_demo",
                raw_artifact_paths=[str(artifact_path)],
            )

            self.assertEqual(bundle["status"], "completed")
            self.assertEqual(bundle["findings"], [])

    def test_extracts_from_collection_summary(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_path = self._write_artifact(
                directory=temp_dir,
                name="raw_response_success.json",
                route="/upload",
                body_value={
                    "status": "processed",
                    "processor_mode": "parser_like",
                    "processing_delay_seen": True,
                    "processor_result": {"parser_error_seen": False},
                },
            )
            collection_summary = {
                "target": "http://127.0.0.1:5000",
                "profile": "upload_demo",
                "status": "completed",
                "requests_made": 1,
                "artifacts": [
                    {
                        "name": "raw_response_success.json",
                        "path": str(artifact_path),
                        "route": "/upload",
                        "method": "POST",
                    }
                ],
            }

            bundle = extract_evidence_from_collection(collection_summary)

            self.assertEqual(bundle["status"], "completed")
            self.assertEqual(bundle["target"], "http://127.0.0.1:5000")
            self.assertEqual(bundle["scenario_hint"], "upload_to_native_parser")
            self.assertEqual(len(bundle["findings"]), 1)

    def test_failed_collection_summary_returns_extraction_failure(self) -> None:
        collection_summary = {
            "target": "http://127.0.0.1:5000",
            "profile": "upload_demo",
            "status": "collection_failed",
            "requests_made": 0,
            "artifacts": [],
            "error": "Target refused connection.",
        }

        bundle = extract_evidence_from_collection(collection_summary)

        self.assertEqual(bundle["target"], "http://127.0.0.1:5000")
        self.assertEqual(bundle["scenario_hint"], "upload_to_native_parser")
        self.assertEqual(bundle["status"], "extraction_failed")
        self.assertEqual(bundle["findings"], [])
        self.assertIn("Collection failed", bundle["error"])
        self.assertIn("Target refused connection.", bundle["error"])

    def test_unknown_collection_status_returns_extraction_failure(self) -> None:
        collection_summary = {
            "target": "http://127.0.0.1:5000",
            "profile": "upload_demo",
            "status": "unexpected_status",
            "requests_made": 0,
            "artifacts": [],
        }

        bundle = extract_evidence_from_collection(collection_summary)

        self.assertEqual(bundle["target"], "http://127.0.0.1:5000")
        self.assertEqual(bundle["scenario_hint"], "upload_to_native_parser")
        self.assertEqual(bundle["status"], "extraction_failed")
        self.assertEqual(bundle["findings"], [])
        self.assertIn("Unsupported collection status", bundle["error"])

    def test_missing_raw_artifact_returns_extraction_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            missing_path = Path(temp_dir) / "missing.json"

            bundle = extract_evidence_from_artifacts(
                target="http://127.0.0.1:5000",
                profile="upload_demo",
                raw_artifact_paths=[str(missing_path)],
            )

            self.assertEqual(bundle["status"], "extraction_failed")
            self.assertEqual(bundle["findings"], [])
            self.assertIn("could not be found", bundle["error"])

    def test_invalid_raw_artifact_json_returns_extraction_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_path = Path(temp_dir) / "bad.json"
            artifact_path.write_text("{not json", encoding="utf-8")

            bundle = extract_evidence_from_artifacts(
                target="http://127.0.0.1:5000",
                profile="upload_demo",
                raw_artifact_paths=[str(artifact_path)],
            )

            self.assertEqual(bundle["status"], "extraction_failed")
            self.assertEqual(bundle["findings"], [])
            self.assertIn("could not be parsed", bundle["error"])

    def test_non_object_raw_artifact_returns_extraction_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_path = Path(temp_dir) / "array.json"
            artifact_path.write_text(json.dumps([1, 2, 3]), encoding="utf-8")

            bundle = extract_evidence_from_artifacts(
                target="http://127.0.0.1:5000",
                profile="upload_demo",
                raw_artifact_paths=[str(artifact_path)],
            )

            self.assertEqual(bundle["status"], "extraction_failed")
            self.assertEqual(bundle["findings"], [])
            self.assertIn("unsupported artifact structure", bundle["error"])

    def test_unsupported_artifact_structure_returns_extraction_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_path = Path(temp_dir) / "bad_structure.json"
            artifact_path.write_text(json.dumps({"response": {}}), encoding="utf-8")

            bundle = extract_evidence_from_artifacts(
                target="http://127.0.0.1:5000",
                profile="upload_demo",
                raw_artifact_paths=[str(artifact_path)],
            )

            self.assertEqual(bundle["status"], "extraction_failed")
            self.assertEqual(bundle["findings"], [])
            self.assertIn("unsupported artifact structure", bundle["error"])

    def test_unsupported_profile_returns_extraction_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_path = self._write_artifact(
                directory=temp_dir,
                name="raw_response.json",
                route="/",
                body_value={"status": "ok"},
                method="GET",
            )

            bundle = extract_evidence_from_artifacts(
                target="http://127.0.0.1:5000",
                profile="not_a_profile",
                raw_artifact_paths=[str(artifact_path)],
            )

            self.assertEqual(bundle["status"], "extraction_failed")
            self.assertEqual(bundle["findings"], [])
            self.assertIn("Unsupported extraction profile", bundle["error"])

    def test_extracted_bundle_is_normalizer_compatible(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_path = self._write_artifact(
                directory=temp_dir,
                name="raw_response_success.json",
                route="/upload",
                body_value={
                    "status": "processed",
                    "processor_mode": "parser_like",
                    "processing_delay_seen": True,
                    "processor_result": {
                        "parser_error_seen": False,
                        "suggested_target": str((Path(temp_dir) / "native_parser.bin").resolve()),
                    },
                },
            )

            bundle = extract_evidence_from_artifacts(
                target="http://127.0.0.1:5000",
                profile="upload_demo",
                raw_artifact_paths=[str(artifact_path)],
            )
            normalized = normalize_evidence_bundle(bundle)

            self.assertEqual(normalized["target"], "http://127.0.0.1:5000")
            self.assertEqual(normalized["scenario_hint"], "upload_to_native_parser")
            self.assertEqual(len(normalized["findings"]), 1)
            self.assertEqual(normalized["findings"][0]["finding_type"], "upload")
            self.assertEqual(normalized["findings"][0]["confidence"], "medium")
            self.assertTrue(normalized["findings"][0]["indicators"]["conversion_behavior_seen"])


if __name__ == "__main__":
    unittest.main()
