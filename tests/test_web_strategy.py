import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = REPO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from web_strategy import choose_collection_strategy, run_url_driven_collection


class WebStrategyTests(unittest.TestCase):
    def test_explicit_supported_hint_selects_profile(self) -> None:
        plan = choose_collection_strategy(
            target_url="http://example.test/app",
            profile_hint="upload_demo",
        )

        self.assertEqual(plan["status"], "planned")
        self.assertEqual(plan["target"], "http://example.test/app")
        self.assertEqual(plan["selected_profile"], "upload_demo")
        self.assertEqual(plan["requested_routes"], ["/upload", "/upload-weak"])
        self.assertEqual(plan["collection_mode"], "deterministic")
        self.assertIn("Explicit", plan["reason"])

    def test_local_upload_demo_url_defaults_to_upload_strategy(self) -> None:
        plan = choose_collection_strategy(
            target_url="http://127.0.0.1:5000/upload",
        )

        self.assertEqual(plan["status"], "planned")
        self.assertEqual(plan["target"], "http://127.0.0.1:5000/upload")
        self.assertEqual(plan["collection_target"], "http://127.0.0.1:5000")
        self.assertEqual(plan["selected_profile"], "upload_demo")
        self.assertEqual(plan["requested_routes"], ["/upload", "/upload-weak"])

    def test_local_root_url_falls_back_to_basic_http(self) -> None:
        plan = choose_collection_strategy(target_url="http://127.0.0.1:5000/")

        self.assertEqual(plan["status"], "planned")
        self.assertEqual(plan["selected_profile"], "basic_http")
        self.assertEqual(plan["requested_routes"], ["/"])

    def test_unknown_target_falls_back_to_basic_http(self) -> None:
        plan = choose_collection_strategy(target_url="http://example.test/")

        self.assertEqual(plan["status"], "planned")
        self.assertEqual(plan["selected_profile"], "basic_http")
        self.assertEqual(plan["requested_routes"], ["/"])
        self.assertIn("baseline", plan["reason"].lower())

    def test_basic_http_preferences_can_include_health(self) -> None:
        plan = choose_collection_strategy(
            target_url="http://example.test/",
            profile_hint="basic_http",
            collection_preferences={"include_health": True},
        )

        self.assertEqual(plan["status"], "planned")
        self.assertEqual(plan["selected_profile"], "basic_http")
        self.assertEqual(plan["requested_routes"], ["/", "/health"])
        self.assertEqual(plan["collector_profile"], {"name": "basic_http", "include_health": True})

    def test_unsupported_hint_fails_closed(self) -> None:
        plan = choose_collection_strategy(
            target_url="http://example.test/",
            profile_hint="aggressive_scan",
        )

        self.assertEqual(plan["status"], "strategy_selection_failed")
        self.assertEqual(plan["target"], "http://example.test/")
        self.assertIn("Unsupported profile hint", plan["error"])
        self.assertNotIn("selected_profile", plan)

    def test_blank_target_url_fails_closed(self) -> None:
        plan = choose_collection_strategy(target_url="   ")

        self.assertEqual(plan["status"], "strategy_selection_failed")
        self.assertEqual(plan["target"], "")
        self.assertIn("target URL is required", plan["error"])

    def test_non_url_target_fails_closed(self) -> None:
        plan = choose_collection_strategy(target_url="not a url")

        self.assertEqual(plan["status"], "strategy_selection_failed")
        self.assertEqual(plan["target"], "not a url")
        self.assertIn("valid http or https URL", plan["error"])

    def test_runner_orchestrates_strategy_collection_and_extraction(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            collection_summary = {
                "target": "http://127.0.0.1:5000",
                "profile": "upload_demo",
                "status": "completed",
                "requests_made": 2,
                "artifacts": [
                    {
                        "name": "raw_response_success.json",
                        "path": str((Path(temp_dir) / "raw_response_success.json").resolve()),
                        "route": "/upload",
                        "method": "POST",
                    }
                ],
                "notes": ["Collected raw upload demo responses successfully."],
            }
            evidence_bundle = {
                "target": "http://127.0.0.1:5000",
                "scenario_hint": "upload_to_native_parser",
                "findings": [{"finding_type": "upload", "confidence": "medium"}],
                "status": "completed",
            }

            with patch("web_strategy.collect_web_materials", return_value=collection_summary) as collector:
                with patch(
                    "web_strategy.extract_evidence_from_collection",
                    return_value=evidence_bundle,
                ) as extractor:
                    result = run_url_driven_collection(
                        target_url="http://127.0.0.1:5000/upload",
                        profile_hint=None,
                        artifact_dir=temp_dir,
                    )

            self.assertEqual(result["status"], "completed")
            self.assertEqual(result["target"], "http://127.0.0.1:5000/upload")
            self.assertEqual(result["strategy"]["selected_profile"], "upload_demo")
            self.assertEqual(result["collection_summary"], collection_summary)
            self.assertEqual(result["extracted_evidence"], evidence_bundle)
            collector.assert_called_once()
            collector_args = collector.call_args.kwargs
            self.assertEqual(collector_args["target_url"], "http://127.0.0.1:5000")
            self.assertEqual(collector_args["profile"], "upload_demo")
            self.assertEqual(Path(collector_args["artifact_dir"]), Path(temp_dir).resolve())
            extractor.assert_called_once_with(collection_summary)

    def test_runner_stops_before_collection_when_strategy_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch("web_strategy.collect_web_materials") as collector:
                result = run_url_driven_collection(
                    target_url="http://example.test/",
                    profile_hint="aggressive_scan",
                    artifact_dir=temp_dir,
                )

            self.assertEqual(result["status"], "collection_planning_failed")
            self.assertEqual(result["extracted_evidence"]["findings"], [])
            self.assertIn("Unsupported profile hint", result["error"])
            collector.assert_not_called()

    def test_runner_stops_before_collection_for_invalid_target_url(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch("web_strategy.collect_web_materials") as collector:
                result = run_url_driven_collection(
                    target_url="not a url",
                    profile_hint=None,
                    artifact_dir=temp_dir,
                )

            self.assertEqual(result["status"], "collection_planning_failed")
            self.assertEqual(result["extracted_evidence"]["findings"], [])
            self.assertIn("valid http or https URL", result["error"])
            collector.assert_not_called()

    def test_runner_passes_normalized_target_to_collector(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            collection_summary = {
                "target": "http://127.0.0.1:5000/",
                "profile": "basic_http",
                "status": "completed",
                "requests_made": 1,
                "artifacts": [],
                "notes": [],
            }
            evidence_bundle = {
                "target": "http://127.0.0.1:5000/",
                "scenario_hint": "basic_http",
                "findings": [],
                "status": "completed",
            }

            with patch("web_strategy.collect_web_materials", return_value=collection_summary) as collector:
                with patch(
                    "web_strategy.extract_evidence_from_collection",
                    return_value=evidence_bundle,
                ):
                    result = run_url_driven_collection(
                        target_url="  http://127.0.0.1:5000/  ",
                        profile_hint=None,
                        artifact_dir=temp_dir,
                    )

            self.assertEqual(result["status"], "completed")
            collector.assert_called_once()
            self.assertEqual(
                collector.call_args.kwargs["target_url"],
                "http://127.0.0.1:5000",
            )
            self.assertEqual(result["target"], "http://127.0.0.1:5000/")

    def test_runner_reports_collection_failure_without_fake_findings(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            collection_summary = {
                "target": "http://127.0.0.1:59999",
                "profile": "basic_http",
                "status": "collection_failed",
                "requests_made": 1,
                "artifacts": [],
                "error": "Target refused connection.",
            }
            evidence_bundle = {
                "target": "http://127.0.0.1:59999",
                "scenario_hint": "basic_http",
                "findings": [],
                "status": "extraction_failed",
                "error": "Collection failed before evidence extraction. Target refused connection.",
            }

            with patch("web_strategy.collect_web_materials", return_value=collection_summary):
                with patch(
                    "web_strategy.extract_evidence_from_collection",
                    return_value=evidence_bundle,
                ):
                    result = run_url_driven_collection(
                        target_url="http://127.0.0.1:59999",
                        profile_hint="basic_http",
                        artifact_dir=temp_dir,
                    )

            self.assertEqual(result["status"], "collection_failed")
            self.assertEqual(result["extracted_evidence"]["findings"], [])
            self.assertEqual(result["collection_summary"]["error"], "Target refused connection.")


if __name__ == "__main__":
    unittest.main()
