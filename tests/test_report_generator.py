import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = REPO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from report_generator import generate_p0_report


class ReportGeneratorTests(unittest.TestCase):
    def test_p0_summary_uses_source_neutral_evidence_wording(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "final_report.md"

            generate_p0_report(
                target="http://127.0.0.1:5000",
                scenario="upload_to_native_parser",
                evidence_summary={
                    "target": "http://127.0.0.1:5000",
                    "findings": [],
                    "findings_source": "url_driven_phase2d",
                },
                bridge_summary={
                    "status": "no_confident_bridge",
                    "selected_bridge": None,
                    "recommended_next_evidence": [],
                },
                pwn_summary=None,
                artifact_references={},
                output_path=str(output_path),
            )

            report_text = output_path.read_text(encoding="utf-8")

        self.assertIn("evidence preparation", report_text)
        self.assertNotIn("external evidence ingestion", report_text)


if __name__ == "__main__":
    unittest.main()
