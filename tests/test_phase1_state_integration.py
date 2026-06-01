import json
import subprocess
import sys
import tempfile
import time
import unittest
import argparse
from pathlib import Path
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from main import (
    RunContext,
    build_run_context,
    parse_args,
    run_bridge_analysis,
    run_collection_stage,
    run_evidence_preparation_stage,
    run_extraction_stage,
    run_finish,
    run_pwn_triage,
    run_strategy_stage,
    run_web_recon,
)
from tools.state_manager import StateManager


class Phase1StateSuccessIntegrationTests(unittest.TestCase):
    def test_success_run_writes_bridge_and_triage_state(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output_root = Path(temp_dir) / "runs"
            result = subprocess.run(
                [
                    "python",
                    "main.py",
                    "--target",
                    "http://127.0.0.1:5000",
                    "--scenario",
                    "upload_to_native_parser",
                    "--input-evidence",
                    "examples/demo_upload_to_native_parser/generated/evidence_success.json",
                    "--output-dir",
                    str(output_root),
                ],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=True,
            )

            run_dirs = [path for path in output_root.iterdir() if path.is_dir()]
            self.assertEqual(len(run_dirs), 1)
            run_dir = run_dirs[0]
            state_json = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
            state_md = (run_dir / "state.md").read_text(encoding="utf-8")

            self.assertEqual(state_json["bridge_result"]["status"], "bridge_selected")
            self.assertIsNotNone(state_json["triage_result"])
            self.assertEqual(
                state_json["bridge_result"]["selected_bridge"]["bridge_type"],
                "upload_to_native_parser",
            )
            self.assertIn("Ran downstream target profiling and structured Pwn triage.", state_md)
            self.assertIn("Bridge analysis summary", state_md)
            self.assertIn("Summary JSON:", result.stdout)

    def test_binary_path_override_is_reflected_in_saved_bridge_state(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output_root = Path(temp_dir) / "runs"
            override_path = "C:\\demo\\override_parser.bin"
            subprocess.run(
                [
                    "python",
                    "main.py",
                    "--target",
                    "http://127.0.0.1:5000",
                    "--scenario",
                    "upload_to_native_parser",
                    "--input-evidence",
                    "examples/demo_upload_to_native_parser/generated/evidence_success.json",
                    "--binary-path",
                    override_path,
                    "--output-dir",
                    str(output_root),
                ],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=True,
            )

            run_dir = next(path for path in output_root.iterdir() if path.is_dir())
            state_json = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))

            self.assertEqual(
                state_json["bridge_result"]["selected_bridge"]["suggested_target"],
                override_path,
            )


class Phase1StateFailClosedIntegrationTests(unittest.TestCase):
    def test_fail_closed_run_records_no_confident_bridge_and_null_triage(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output_root = Path(temp_dir) / "runs"
            subprocess.run(
                [
                    "python",
                    "main.py",
                    "--target",
                    "http://127.0.0.1:5000",
                    "--scenario",
                    "upload_to_native_parser",
                    "--input-evidence",
                    "examples/demo_upload_to_native_parser/generated/evidence_weak.json",
                    "--output-dir",
                    str(output_root),
                    "--strict-fail-closed",
                ],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=True,
            )

            run_dir = next(path for path in output_root.iterdir() if path.is_dir())
            state_json = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
            state_md = (run_dir / "state.md").read_text(encoding="utf-8")

            self.assertEqual(state_json["bridge_result"]["status"], "no_confident_bridge")
            self.assertIsNone(state_json["triage_result"])
            self.assertGreaterEqual(len(state_json["failed_attempts"]), 1)
            self.assertIn("No bridge candidate met the confidence threshold", state_md)


class Phase2CMainIntegrationTests(unittest.TestCase):
    def test_parse_args_accepts_explicit_phase2d_auto_collect_mode(self) -> None:
        with patch.object(
            sys,
            "argv",
            [
                "main.py",
                "--target",
                "http://127.0.0.1:5000/upload",
                "--scenario",
                "upload_to_native_parser",
                "--auto-collect",
                "--strategy-profile",
                "upload_demo",
            ],
        ):
            args = parse_args()

        self.assertTrue(args.auto_collect)
        self.assertEqual(args.strategy_profile, "upload_demo")

    def test_build_run_context_maps_strategy_profile_to_context(self) -> None:
        args = argparse.Namespace(
            target="http://127.0.0.1:5000/upload",
            scenario="upload_to_native_parser",
            binary_path=None,
            input_evidence=None,
            auto_collect=True,
            strategy_profile="upload_demo",
            profile_hint=None,
            include_health=False,
            run_name="phase2d-test",
            strict_fail_closed=False,
            output_dir="runs_test_debug",
        )

        context = build_run_context(args)

        self.assertTrue(context.auto_collect)
        self.assertEqual(context.strategy_profile, "upload_demo")

    def test_strategy_stage_returns_contract_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            run_dir = Path(temp_dir)
            context = RunContext(
                target="http://127.0.0.1:5000/upload",
                scenario="upload_to_native_parser",
                run_dir=run_dir,
                artifact_dir=run_dir / "artifacts",
                state_path=run_dir / "state.md",
                state_json_path=run_dir / "state.json",
                auto_collect=True,
                strategy_profile="upload_demo",
            )
            context.artifact_dir.mkdir(parents=True, exist_ok=True)
            state = StateManager(
                state_path=context.state_path,
                template_path=REPO_ROOT / "templates" / "state.md",
                state_json_path=context.state_json_path,
            )
            state.create_state(
                target=context.target,
                scenario=context.scenario,
                authorization_scope="Authorized test.",
                environment_notes="Phase 3 strategy stage test.",
            )
            strategy_plan = {
                "target": context.target,
                "collection_target": "http://127.0.0.1:5000",
                "status": "planned",
                "selected_profile": "upload_demo",
                "reason": "Explicit profile hint `upload_demo` was provided and is supported.",
                "requested_routes": ["/upload", "/upload-weak"],
                "collection_mode": "deterministic",
                "collector_profile": "upload_demo",
                "notes": ["demo profile"],
            }

            with patch("main.choose_collection_strategy", return_value=strategy_plan) as strategy:
                stage = run_strategy_stage(context, state)

            strategy.assert_called_once_with(
                target_url=context.target,
                profile_hint="upload_demo",
                collection_preferences=None,
            )
            self.assertEqual(stage["contract"]["selected_profile"], "upload_demo")
            self.assertEqual(stage["contract"]["collection_target"], "http://127.0.0.1:5000")
            self.assertEqual(stage["strategy"], strategy_plan)
            state_json = json.loads(context.state_json_path.read_text(encoding="utf-8"))
            self.assertEqual(state_json["current_phase"], "Strategy Selection")
            self.assertTrue(
                any(action["action"] == "Selected Phase 3 Web collection strategy." for action in state_json["actions"])
            )

    def test_collection_stage_writes_contract_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            run_dir = Path(temp_dir)
            context = RunContext(
                target="http://127.0.0.1:5000/upload",
                scenario="upload_to_native_parser",
                run_dir=run_dir,
                artifact_dir=run_dir / "artifacts",
                state_path=run_dir / "state.md",
                state_json_path=run_dir / "state.json",
            )
            context.artifact_dir.mkdir(parents=True, exist_ok=True)
            state = StateManager(
                state_path=context.state_path,
                template_path=REPO_ROOT / "templates" / "state.md",
                state_json_path=context.state_json_path,
            )
            state.create_state(
                target=context.target,
                scenario=context.scenario,
                authorization_scope="Authorized test.",
                environment_notes="Phase 3 collection stage test.",
            )
            strategy_stage = {
                "strategy": {
                    "target": context.target,
                    "collection_target": "http://127.0.0.1:5000",
                    "status": "planned",
                    "selected_profile": "upload_demo",
                    "collector_profile": "upload_demo",
                },
                "contract": {
                    "target": context.target,
                    "collection_target": "http://127.0.0.1:5000",
                    "status": "planned",
                    "selected_profile": "upload_demo",
                    "collector_profile": "upload_demo",
                },
            }
            collection_summary = {
                "target": "http://127.0.0.1:5000",
                "profile": "upload_demo",
                "status": "completed",
                "requests_made": 2,
                "artifacts": [{"name": "raw_upload_response.json", "path": "raw.json"}],
                "notes": ["done"],
            }

            with patch("main.collect_web_materials", return_value=collection_summary) as collector:
                stage = run_collection_stage(context, state, strategy_stage)

            collector.assert_called_once_with(
                target_url="http://127.0.0.1:5000",
                profile="upload_demo",
                artifact_dir=context.artifact_dir,
            )
            self.assertEqual(stage["collection_summary"], collection_summary)
            self.assertEqual(stage["contract"]["status"], "completed")
            self.assertEqual(stage["contract"]["raw_artifacts"], collection_summary["artifacts"])
            self.assertTrue((context.artifact_dir / "collection_summary.json").exists())

    def test_extraction_stage_writes_contract_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            run_dir = Path(temp_dir)
            context = RunContext(
                target="http://127.0.0.1:5000/upload",
                scenario="upload_to_native_parser",
                run_dir=run_dir,
                artifact_dir=run_dir / "artifacts",
                state_path=run_dir / "state.md",
                state_json_path=run_dir / "state.json",
            )
            context.artifact_dir.mkdir(parents=True, exist_ok=True)
            state = StateManager(
                state_path=context.state_path,
                template_path=REPO_ROOT / "templates" / "state.md",
                state_json_path=context.state_json_path,
            )
            state.create_state(
                target=context.target,
                scenario=context.scenario,
                authorization_scope="Authorized test.",
                environment_notes="Phase 3 extraction stage test.",
            )
            collection_stage = {
                "collection_summary": {
                    "target": "http://127.0.0.1:5000",
                    "profile": "upload_demo",
                    "status": "completed",
                    "requests_made": 2,
                    "artifacts": [],
                    "notes": [],
                },
                "artifact": {"path": str(context.artifact_dir / "collection_summary.json")},
            }
            extracted_evidence = {
                "target": context.target,
                "scenario_hint": "upload_to_native_parser",
                "status": "completed",
                "findings": [{"finding_type": "upload"}],
            }

            with patch("main.extract_evidence_from_collection", return_value=extracted_evidence) as extractor:
                stage = run_extraction_stage(context, state, collection_stage)

            extractor.assert_called_once_with(collection_stage["collection_summary"])
            self.assertEqual(stage["extracted_evidence"], extracted_evidence)
            self.assertEqual(stage["contract"]["findings"], extracted_evidence["findings"])
            self.assertTrue((context.artifact_dir / "extracted_evidence.json").exists())

    def test_evidence_preparation_stage_handles_external_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            run_dir = Path(temp_dir)
            evidence_path = run_dir / "external_evidence.json"
            evidence_path.write_text(
                json.dumps(
                    {
                        "target": "http://127.0.0.1:5000",
                        "scenario_hint": "upload_to_native_parser",
                        "findings": [
                            {
                                "finding_type": "upload",
                                "evidence_text": "Upload triggered parser behavior.",
                                "confidence": "medium",
                                "artifact_path": "external/raw.json",
                                "indicators": {"conversion_behavior_seen": True},
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            context = RunContext(
                target="http://127.0.0.1:5000",
                scenario="upload_to_native_parser",
                run_dir=run_dir,
                artifact_dir=run_dir / "artifacts",
                state_path=run_dir / "state.md",
                state_json_path=run_dir / "state.json",
                input_evidence=str(evidence_path),
            )
            context.artifact_dir.mkdir(parents=True, exist_ok=True)
            state = StateManager(
                state_path=context.state_path,
                template_path=REPO_ROOT / "templates" / "state.md",
                state_json_path=context.state_json_path,
            )
            state.create_state(
                target=context.target,
                scenario=context.scenario,
                authorization_scope="Authorized test.",
                environment_notes="Phase 3 evidence preparation stage test.",
            )

            with patch("main.run_strategy_stage") as strategy_stage:
                stage = run_evidence_preparation_stage(context, state)

            strategy_stage.assert_not_called()
            self.assertEqual(stage["findings_source"], "external_evidence")
            self.assertEqual(stage["contract"]["findings_source"], "external_evidence")
            self.assertEqual(len(stage["findings"]), 1)
            self.assertTrue(stage["evidence_ids"])
            self.assertTrue((context.artifact_dir / "web_recon.json").exists())

    def test_cli_unsupported_profile_hint_records_structured_phase2c_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output_root = Path(temp_dir) / "runs"
            result = subprocess.run(
                [
                    "python",
                    "main.py",
                    "--target",
                    "http://127.0.0.1:5000",
                    "--scenario",
                    "upload_to_native_parser",
                    "--auto-collect",
                    "--profile-hint",
                    "bad_hint",
                    "--output-dir",
                    str(output_root),
                ],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=True,
            )

            run_dir = next(path for path in output_root.iterdir() if path.is_dir())
            web_recon = json.loads((run_dir / "artifacts" / "web_recon.json").read_text(encoding="utf-8"))
            state_json = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))

            self.assertIn("Web-Pwn prototype run complete.", result.stdout)
            self.assertEqual(web_recon["findings"], [])
            self.assertEqual(web_recon["url_driven_phase2d"]["status"], "collection_planning_failed")
            self.assertEqual(web_recon["url_driven_phase2c"], web_recon["url_driven_phase2d"])
            self.assertIn("Unsupported profile hint", web_recon["url_driven_phase2d"]["error"])
            collection_artifact = json.loads((run_dir / "artifacts" / "collection_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(collection_artifact["status"], "collection_planning_failed")
            self.assertIn("Unsupported profile hint", collection_artifact["error"])
            self.assertEqual(collection_artifact["strategy"]["status"], "strategy_selection_failed")
            self.assertEqual(state_json["bridge_result"]["status"], "no_confident_bridge")
            phase2d_action = next(
                action
                for action in state_json["actions"]
                if action["action"] == "Ran Phase 2D URL-driven Web strategy, collection, and extraction."
            )
            self.assertIn("collection_planning_failed", phase2d_action["result"])
            self.assertIn("Unsupported profile hint", phase2d_action["result"])

    def test_cli_without_input_evidence_runs_url_driven_phase2c(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output_root = Path(temp_dir) / "runs"
            server = subprocess.Popen(
                [
                    "python",
                    str(
                        REPO_ROOT
                        / "examples"
                        / "demo_upload_to_native_parser"
                        / "app"
                        / "server.py"
                    ),
                ],
                cwd=REPO_ROOT / "examples" / "demo_upload_to_native_parser" / "app",
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                time.sleep(1.5)
                result = subprocess.run(
                    [
                        "python",
                        "main.py",
                        "--target",
                        "http://127.0.0.1:5000/upload",
                        "--scenario",
                        "upload_to_native_parser",
                        "--auto-collect",
                        "--strategy-profile",
                        "upload_demo",
                        "--output-dir",
                        str(output_root),
                    ],
                    cwd=REPO_ROOT,
                    capture_output=True,
                    text=True,
                    check=True,
                )
            finally:
                server.terminate()
                server.wait(timeout=10)

            run_dir = next(path for path in output_root.iterdir() if path.is_dir())
            summary = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
            web_recon = json.loads((run_dir / "artifacts" / "web_recon.json").read_text(encoding="utf-8"))
            state_json = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))

            self.assertIn("Web-Pwn prototype run complete.", result.stdout)
            self.assertEqual(summary["bridge_status"], "bridge_selected")
            self.assertEqual(web_recon["findings_source"], "url_driven_phase2d")
            self.assertEqual(web_recon["url_driven_phase2d"]["strategy"]["selected_profile"], "upload_demo")
            self.assertEqual(web_recon["url_driven_phase2c"], web_recon["url_driven_phase2d"])
            self.assertEqual(web_recon["url_driven_phase2d"]["status"], "completed")
            self.assertNotIn("collection_artifact_path", web_recon["url_driven_phase2d"])
            self.assertNotIn("extracted_evidence_artifact_path", web_recon["url_driven_phase2d"])
            self.assertNotIn("artifact_paths", web_recon["url_driven_phase2d"])
            self.assertTrue((run_dir / "artifacts" / "collection_summary.json").exists())
            self.assertTrue((run_dir / "artifacts" / "extracted_evidence.json").exists())
            self.assertEqual(
                summary["artifacts"]["collection_summary"],
                str(run_dir / "artifacts" / "collection_summary.json"),
            )
            self.assertEqual(
                summary["artifacts"]["extracted_evidence"],
                str(run_dir / "artifacts" / "extracted_evidence.json"),
            )
            final_report = (run_dir / "artifacts" / "final_report.md").read_text(encoding="utf-8")
            self.assertIn("collection_summary", final_report)
            self.assertIn("extracted_evidence", final_report)
            self.assertIn(
                "Phase 2D selected `upload_demo`",
                (run_dir / "state.md").read_text(encoding="utf-8"),
            )
            self.assertIn("collection target `http://127.0.0.1:5000`", (run_dir / "state.md").read_text(encoding="utf-8"))
            self.assertEqual(state_json["bridge_result"]["status"], "bridge_selected")

    def test_web_recon_uses_url_driven_collection_when_no_input_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            run_dir = Path(temp_dir)
            context = RunContext(
                target="http://127.0.0.1:5000/upload",
                scenario="upload_to_native_parser",
                run_dir=run_dir,
                artifact_dir=run_dir / "artifacts",
                state_path=run_dir / "state.md",
                state_json_path=run_dir / "state.json",
                input_evidence=None,
                auto_collect=True,
                strategy_profile="upload_demo",
            )
            context.artifact_dir.mkdir(parents=True, exist_ok=True)
            state = StateManager(
                state_path=context.state_path,
                template_path=REPO_ROOT / "templates" / "state.md",
                state_json_path=context.state_json_path,
            )
            state.create_state(
                target=context.target,
                scenario=context.scenario,
                authorization_scope="Authorized test.",
                environment_notes="Phase 2C integration test.",
            )
            strategy_plan = {
                "target": "http://127.0.0.1:5000/upload",
                "collection_target": "http://127.0.0.1:5000",
                "status": "planned",
                "selected_profile": "upload_demo",
                "reason": "The target appears to match the local upload-to-parser demo path.",
                "requested_routes": ["/upload", "/upload-weak"],
                "collection_mode": "deterministic",
                "collector_profile": "upload_demo",
            }
            collection_summary = {
                "target": "http://127.0.0.1:5000",
                "profile": "upload_demo",
                "status": "completed",
                "requests_made": 2,
                "artifacts": [],
                "notes": [],
            }
            extracted_evidence = {
                "target": "http://127.0.0.1:5000/upload",
                "scenario_hint": "upload_to_native_parser",
                "status": "completed",
                "findings": [
                    {
                        "finding_type": "upload",
                        "evidence_text": "Upload triggered file-processing behavior.",
                        "confidence": "medium",
                        "artifact_path": str((context.artifact_dir / "raw_response_success.json").resolve()),
                        "source_stage": "Web Recon",
                        "indicators": {
                            "conversion_behavior_seen": True,
                            "file_processing_delay_seen": True,
                            "parser_error_seen": False,
                        },
                    }
                ],
            }

            with (
                patch("main.choose_collection_strategy", return_value=strategy_plan) as strategy,
                patch("main.collect_web_materials", return_value=collection_summary) as collector,
                patch("main.extract_evidence_from_collection", return_value=extracted_evidence) as extractor,
            ):
                web_stage = run_web_recon(context, state)

            strategy.assert_called_once_with(
                target_url="http://127.0.0.1:5000/upload",
                profile_hint="upload_demo",
                collection_preferences=None,
            )
            collector.assert_called_once_with(
                target_url="http://127.0.0.1:5000",
                profile="upload_demo",
                artifact_dir=context.artifact_dir,
            )
            extractor.assert_called_once_with(collection_summary)
            self.assertEqual(web_stage["findings_source"], "url_driven_phase2d")
            self.assertEqual(len(web_stage["findings"]), 1)
            self.assertEqual(web_stage["web_info"]["url_driven_phase2d"]["strategy"], strategy_plan)
            self.assertEqual(web_stage["web_info"]["url_driven_phase2c"], web_stage["web_info"]["url_driven_phase2d"])
            self.assertNotIn("external_evidence_bundle", web_stage["web_info"])
            self.assertNotIn("collection_artifact_path", web_stage["web_info"]["url_driven_phase2d"])
            self.assertNotIn("extracted_evidence_artifact_path", web_stage["web_info"]["url_driven_phase2d"])
            self.assertNotIn("artifact_paths", web_stage["web_info"]["url_driven_phase2d"])
            state_json = json.loads(context.state_json_path.read_text(encoding="utf-8"))
            phase2c_actions = [
                action
                for action in state_json["actions"]
                if "Ran Phase 2D URL-driven Web strategy" in action["action"]
            ]
            self.assertEqual(len(phase2c_actions), 1)
            self.assertIn("upload_demo", phase2c_actions[0]["result"])
            self.assertIn("http://127.0.0.1:5000", phase2c_actions[0]["result"])
            self.assertIn("completed", phase2c_actions[0]["result"])

            web_recon_artifact = json.loads((context.artifact_dir / "web_recon.json").read_text(encoding="utf-8"))
            self.assertEqual(web_recon_artifact["findings_source"], "url_driven_phase2d")
            self.assertEqual(web_recon_artifact["url_driven_phase2d"]["strategy"]["selected_profile"], "upload_demo")
            self.assertEqual(web_recon_artifact["url_driven_phase2c"], web_recon_artifact["url_driven_phase2d"])
            self.assertNotIn("external_evidence_bundle", web_recon_artifact)
            collection_artifact = json.loads((context.artifact_dir / "collection_summary.json").read_text(encoding="utf-8"))
            evidence_artifact = json.loads((context.artifact_dir / "extracted_evidence.json").read_text(encoding="utf-8"))
            self.assertEqual(collection_artifact["profile"], "upload_demo")
            self.assertEqual(evidence_artifact["scenario_hint"], "upload_to_native_parser")
            state_artifacts = {artifact["artifact"]: artifact["path"] for artifact in state_json["artifacts"]}
            self.assertIn("URL-driven collection summary", state_artifacts)
            self.assertIn("URL-driven extracted evidence bundle", state_artifacts)

    def test_web_recon_passes_basic_http_health_preference(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            run_dir = Path(temp_dir)
            context = RunContext(
                target="http://127.0.0.1:5000",
                scenario="upload_to_native_parser",
                run_dir=run_dir,
                artifact_dir=run_dir / "artifacts",
                state_path=run_dir / "state.md",
                state_json_path=run_dir / "state.json",
                input_evidence=None,
                auto_collect=True,
                strategy_profile="basic_http",
                include_health=True,
            )
            context.artifact_dir.mkdir(parents=True, exist_ok=True)
            state = StateManager(
                state_path=context.state_path,
                template_path=REPO_ROOT / "templates" / "state.md",
                state_json_path=context.state_json_path,
            )
            state.create_state(
                target=context.target,
                scenario=context.scenario,
                authorization_scope="Authorized test.",
                environment_notes="Phase 2C integration test.",
            )
            strategy_plan = {
                "target": "http://127.0.0.1:5000",
                "collection_target": "http://127.0.0.1:5000",
                "status": "planned",
                "selected_profile": "basic_http",
                "reason": "Explicit profile hint `basic_http` was provided and is supported.",
                "requested_routes": ["/", "/health"],
                "collection_mode": "deterministic",
                "collector_profile": {"name": "basic_http", "include_health": True},
            }
            collection_summary = {
                "target": "http://127.0.0.1:5000",
                "profile": "basic_http",
                "status": "completed",
                "requests_made": 2,
                "artifacts": [],
                "notes": [],
            }
            extracted_evidence = {
                "target": "http://127.0.0.1:5000",
                "scenario_hint": "basic_http",
                "status": "completed",
                "findings": [],
            }

            with (
                patch("main.choose_collection_strategy", return_value=strategy_plan) as strategy,
                patch("main.collect_web_materials", return_value=collection_summary),
                patch("main.extract_evidence_from_collection", return_value=extracted_evidence),
            ):
                run_web_recon(context, state)

            strategy.assert_called_once_with(
                target_url="http://127.0.0.1:5000",
                profile_hint="basic_http",
                collection_preferences={"include_health": True},
            )

    def test_web_recon_skips_phase2c_when_input_evidence_is_present(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            run_dir = Path(temp_dir)
            context = RunContext(
                target="http://127.0.0.1:5000",
                scenario="upload_to_native_parser",
                run_dir=run_dir,
                artifact_dir=run_dir / "artifacts",
                state_path=run_dir / "state.md",
                state_json_path=run_dir / "state.json",
                input_evidence=str(REPO_ROOT / "examples" / "demo_upload_to_native_parser" / "generated" / "evidence_success.json"),
            )
            context.artifact_dir.mkdir(parents=True, exist_ok=True)
            state = StateManager(
                state_path=context.state_path,
                template_path=REPO_ROOT / "templates" / "state.md",
                state_json_path=context.state_json_path,
            )
            state.create_state(
                target=context.target,
                scenario=context.scenario,
                authorization_scope="Authorized test.",
                environment_notes="Phase 2C integration test.",
            )

            with patch("main.run_strategy_stage") as strategy_stage:
                web_stage = run_web_recon(context, state)

            strategy_stage.assert_not_called()
            self.assertEqual(web_stage["findings_source"], "external_evidence")

    def test_web_recon_fails_closed_without_evidence_or_auto_collect(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            run_dir = Path(temp_dir)
            context = RunContext(
                target="http://127.0.0.1:5000",
                scenario="upload_to_native_parser",
                run_dir=run_dir,
                artifact_dir=run_dir / "artifacts",
                state_path=run_dir / "state.md",
                state_json_path=run_dir / "state.json",
                input_evidence=None,
                auto_collect=False,
            )
            context.artifact_dir.mkdir(parents=True, exist_ok=True)
            state = StateManager(
                state_path=context.state_path,
                template_path=REPO_ROOT / "templates" / "state.md",
                state_json_path=context.state_json_path,
            )
            state.create_state(
                target=context.target,
                scenario=context.scenario,
                authorization_scope="Authorized test.",
                environment_notes="Phase 2D explicit-mode integration test.",
            )

            with patch("main.run_strategy_stage") as strategy_stage:
                web_stage = run_web_recon(context, state)

            strategy_stage.assert_not_called()
            self.assertEqual(web_stage["findings"], [])
            self.assertEqual(web_stage["findings_source"], "no_evidence_input")
            web_recon_artifact = json.loads((context.artifact_dir / "web_recon.json").read_text(encoding="utf-8"))
            self.assertEqual(web_recon_artifact["findings"], [])
            self.assertNotIn("url_driven_phase2c", web_recon_artifact)

    def test_bridge_stage_returns_contract_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            run_dir = Path(temp_dir)
            context = RunContext(
                target="http://127.0.0.1:5000",
                scenario="upload_to_native_parser",
                run_dir=run_dir,
                artifact_dir=run_dir / "artifacts",
                state_path=run_dir / "state.md",
                state_json_path=run_dir / "state.json",
            )
            context.artifact_dir.mkdir(parents=True, exist_ok=True)
            state = StateManager(
                state_path=context.state_path,
                template_path=REPO_ROOT / "templates" / "state.md",
                state_json_path=context.state_json_path,
            )
            state.create_state(
                target=context.target,
                scenario=context.scenario,
                authorization_scope="Authorized test.",
                environment_notes="Phase 3 bridge contract test.",
            )
            bridge_result = {
                "target": context.target,
                "scenario_hint": context.scenario,
                "evidence_count": 0,
                "analyzed_finding_types": [],
                "candidates": [],
                "selected_bridge": None,
                "status": "no_confident_bridge",
                "reason": "No bridge rule had enough supporting evidence.",
                "recommended_next_evidence": ["Collect stronger evidence."],
            }

            with patch("main.analyze_bridge", return_value=bridge_result):
                stage = run_bridge_analysis(context, state, {"findings": []})

            self.assertEqual(stage["contract"]["bridge_result"], bridge_result)
            self.assertEqual(stage["contract"]["artifact_path"], stage["artifact"]["path"])

    def test_pwn_stage_returns_contract_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            run_dir = Path(temp_dir)
            context = RunContext(
                target="http://127.0.0.1:5000",
                scenario="upload_to_native_parser",
                run_dir=run_dir,
                artifact_dir=run_dir / "artifacts",
                state_path=run_dir / "state.md",
                state_json_path=run_dir / "state.json",
            )
            context.artifact_dir.mkdir(parents=True, exist_ok=True)
            state = StateManager(
                state_path=context.state_path,
                template_path=REPO_ROOT / "templates" / "state.md",
                state_json_path=context.state_json_path,
            )
            state.create_state(
                target=context.target,
                scenario=context.scenario,
                authorization_scope="Authorized test.",
                environment_notes="Phase 3 Pwn contract test.",
            )
            bridge_stage = {
                "bridge_result": {
                    "selected_bridge": {
                        "bridge_type": "upload_to_native_parser",
                        "suggested_target": "parser.bin",
                    }
                }
            }
            triage_result = {
                "target_kind": "file",
                "target_path_or_endpoint": "parser.bin",
                "basic_metadata": {},
                "protection_summary": {},
                "limitations": [],
                "triage_notes": [],
                "recommended_next_step": "Continue triage.",
            }

            with patch("main.collect_target_profile", return_value=triage_result):
                stage = run_pwn_triage(context, state, bridge_stage)

            self.assertEqual(stage["contract"]["triage_result"], stage["triage_result"])
            self.assertEqual(stage["contract"]["artifact_path"], stage["artifact"]["path"])

    def test_report_stage_returns_contract_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            run_dir = Path(temp_dir)
            context = RunContext(
                target="http://127.0.0.1:5000",
                scenario="upload_to_native_parser",
                run_dir=run_dir,
                artifact_dir=run_dir / "artifacts",
                state_path=run_dir / "state.md",
                state_json_path=run_dir / "state.json",
            )
            context.artifact_dir.mkdir(parents=True, exist_ok=True)
            state = StateManager(
                state_path=context.state_path,
                template_path=REPO_ROOT / "templates" / "state.md",
                state_json_path=context.state_json_path,
            )
            state.create_state(
                target=context.target,
                scenario=context.scenario,
                authorization_scope="Authorized test.",
                environment_notes="Phase 3 report contract test.",
            )
            web_stage = {
                "web_info": {"target": context.target, "host": "127.0.0.1:5000"},
                "artifact": {"path": str(context.artifact_dir / "web_recon.json")},
                "phase2d_artifacts": {},
            }
            bridge_stage = {
                "bridge_result": {
                    "status": "no_confident_bridge",
                    "selected_bridge": None,
                    "recommended_next_evidence": ["Collect stronger evidence."],
                },
                "artifact": {"path": str(context.artifact_dir / "bridge_analysis.json")},
            }

            stage = run_finish(context, state, web_stage, bridge_stage, None)

            self.assertEqual(stage["contract"]["report"], stage["report"])
            self.assertEqual(stage["contract"]["summary"], stage["summary"])
            self.assertEqual(stage["contract"]["summary_path"], stage["summary_path"])


if __name__ == "__main__":
    unittest.main()
