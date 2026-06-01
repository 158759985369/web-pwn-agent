import sys
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = REPO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from stage_contracts import (
    BridgeStageOutput,
    CollectionStageOutput,
    EvidencePreparationStageOutput,
    ExtractionStageOutput,
    PwnStageOutput,
    ReportStageOutput,
    StrategyStageOutput,
)


class StageContractTests(unittest.TestCase):
    def test_strategy_stage_output_serializes_contract_fields(self) -> None:
        output = StrategyStageOutput(
            target="http://127.0.0.1:5000/upload",
            selected_profile="upload_demo",
            reason="Explicit profile selected.",
            requested_routes=["/upload", "/upload-weak"],
            collection_mode="deterministic",
            collection_target="http://127.0.0.1:5000",
            collector_profile="upload_demo",
            status="planned",
            notes=["demo profile"],
        )

        self.assertEqual(
            output.to_dict(),
            {
                "target": "http://127.0.0.1:5000/upload",
                "selected_profile": "upload_demo",
                "reason": "Explicit profile selected.",
                "requested_routes": ["/upload", "/upload-weak"],
                "collection_mode": "deterministic",
                "collection_target": "http://127.0.0.1:5000",
                "collector_profile": "upload_demo",
                "status": "planned",
                "notes": ["demo profile"],
            },
        )

    def test_collection_stage_output_preserves_artifacts_and_error(self) -> None:
        output = CollectionStageOutput(
            target="http://127.0.0.1:5000/upload",
            profile="upload_demo",
            status="collection_failed",
            requests_made=1,
            raw_artifacts=[
                {
                    "name": "raw_upload_response.json",
                    "path": "artifacts/raw_upload_response.json",
                }
            ],
            notes=["one request completed"],
            error="HTTP 500",
        )

        self.assertEqual(output.to_dict()["raw_artifacts"][0]["name"], "raw_upload_response.json")
        self.assertEqual(output.to_dict()["error"], "HTTP 500")

    def test_artifact_path_contract_field_is_stable_when_empty(self) -> None:
        collection = CollectionStageOutput(
            target="http://127.0.0.1:5000/upload",
            profile="upload_demo",
            status="collection_failed",
            requests_made=0,
            raw_artifacts=[],
        )
        extraction = ExtractionStageOutput(
            target="http://127.0.0.1:5000/upload",
            scenario_hint="upload_to_native_parser",
            findings=[],
            status="extraction_failed",
        )

        self.assertEqual(collection.to_dict()["artifact_path"], "")
        self.assertEqual(extraction.to_dict()["artifact_path"], "")

    def test_evidence_and_extraction_stage_outputs_have_distinct_contracts(self) -> None:
        extraction = ExtractionStageOutput(
            target="http://127.0.0.1:5000/upload",
            scenario_hint="upload_to_native_parser",
            findings=[{"finding_type": "upload"}],
            status="completed",
            error="",
            artifact_path="artifacts/extracted_evidence.json",
        )
        preparation = EvidencePreparationStageOutput(
            target="http://127.0.0.1:5000/upload",
            scenario_hint="upload_to_native_parser",
            findings=[{"finding_type": "upload", "confidence": "medium"}],
            findings_source="url_driven_phase2d",
            evidence_ids=["E-001"],
            web_recon_artifact_path="artifacts/web_recon.json",
            phase_artifact_paths={
                "collection_summary": "artifacts/collection_summary.json",
                "extracted_evidence": "artifacts/extracted_evidence.json",
            },
        )

        self.assertEqual(extraction.to_dict()["status"], "completed")
        self.assertEqual(preparation.to_dict()["evidence_ids"], ["E-001"])
        self.assertIn("collection_summary", preparation.to_dict()["phase_artifact_paths"])

    def test_bridge_pwn_and_report_outputs_serialize_contract_fields(self) -> None:
        bridge = BridgeStageOutput(
            bridge_result={
                "status": "bridge_selected",
                "selected_bridge": {"bridge_type": "upload_to_native_parser"},
            },
            artifact_path="artifacts/bridge_analysis.json",
        )
        pwn = PwnStageOutput(
            triage_result={
                "target_kind": "file",
                "target_path_or_endpoint": "parser.bin",
            },
            artifact_path="artifacts/pwn_triage.json",
        )
        report = ReportStageOutput(
            report={"output_path": "artifacts/final_report.md"},
            summary={"bridge_status": "bridge_selected"},
            summary_path="runs/demo/summary.json",
        )

        self.assertEqual(bridge.to_dict()["artifact_path"], "artifacts/bridge_analysis.json")
        self.assertEqual(pwn.to_dict()["triage_result"]["target_kind"], "file")
        self.assertEqual(report.to_dict()["summary"]["bridge_status"], "bridge_selected")


if __name__ == "__main__":
    unittest.main()
