# Phase 3 Agent-Ready Runtime Contracts Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the working Phase 2 URL-driven workflow into a contract-driven, stage-based runtime core ready for later agent role wrappers.

**Architecture:** Keep existing collector, extractor, bridge analyzer, Pwn triage, report, and state-manager behavior stable. Add lightweight stage contract dataclasses, document each stage's output/state/artifact responsibilities, then refactor `main.py` so strategy, collection, extraction, evidence preparation, bridge, Pwn, and report are explicit runner boundaries.

**Tech Stack:** Python standard library dataclasses, unittest/pytest, existing project modules under `tools/`, markdown docs.

---

### Task 1: Add Stage Contract Tests

**Files:**
- Create: `C:\Users\sliverhand\Desktop\web-pwn-agent\tests\test_stage_contracts.py`
- Create later: `C:\Users\sliverhand\Desktop\web-pwn-agent\tools\stage_contracts.py`

- [ ] **Step 1: Write the failing contract tests**

Create `tests/test_stage_contracts.py` with tests that import contract builders and verify the stable dictionary shapes:

```python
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
            raw_artifacts=[{"name": "raw_upload_response.json", "path": "artifacts/raw_upload_response.json"}],
            notes=["one request completed"],
            error="HTTP 500",
        )

        self.assertEqual(output.to_dict()["raw_artifacts"][0]["name"], "raw_upload_response.json")
        self.assertEqual(output.to_dict()["error"], "HTTP 500")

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
            bridge_result={"status": "bridge_selected", "selected_bridge": {"bridge_type": "upload_to_native_parser"}},
            artifact_path="artifacts/bridge_analysis.json",
        )
        pwn = PwnStageOutput(
            triage_result={"target_kind": "file", "target_path_or_endpoint": "parser.bin"},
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_stage_contracts.py -q`

Expected: FAIL with `ModuleNotFoundError: No module named 'stage_contracts'`.

- [ ] **Step 3: Implement minimal contract dataclasses**

Create `tools/stage_contracts.py` with frozen dataclasses and `to_dict()` methods matching the tests. Use `copy.deepcopy` or `dataclasses.asdict` so mutable fields are not shared.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/test_stage_contracts.py -q`

Expected: PASS.

### Task 2: Document Stage Contracts

**Files:**
- Create: `C:\Users\sliverhand\Desktop\web-pwn-agent\docs\phase3_stage_contracts.md`

- [ ] **Step 1: Add the contract documentation**

Create `docs/phase3_stage_contracts.md` with sections for strategy, collection, extraction, evidence preparation, bridge, Pwn, and reporting. For each stage, list purpose, input, output fields, state ownership, artifact ownership, and future agent mapping.

- [ ] **Step 2: Verify documentation references every required Phase 3 contract**

Run: `rg -n "Strategy Stage|Collection Stage|Extraction Stage|Evidence Preparation Stage|Bridge Stage|Pwn Stage|Report Stage|State Ownership|Artifact Ownership" docs/phase3_stage_contracts.md`

Expected: matches for every stage and ownership heading.

### Task 3: Add Stage Runner Boundary Tests

**Files:**
- Modify: `C:\Users\sliverhand\Desktop\web-pwn-agent\tests\test_phase1_state_integration.py`
- Modify later: `C:\Users\sliverhand\Desktop\web-pwn-agent\main.py`

- [ ] **Step 1: Write failing imports and stage runner tests**

Update the import from `main` to include:

```python
from main import (
    RunContext,
    build_run_context,
    parse_args,
    run_collection_stage,
    run_evidence_preparation_stage,
    run_extraction_stage,
    run_strategy_stage,
    run_web_recon,
)
```

Add tests that:
- patch `main.choose_collection_strategy` and assert `run_strategy_stage` returns a strategy contract dict;
- patch `main.collect_web_materials` and assert `run_collection_stage` writes `collection_summary.json`;
- patch `main.extract_evidence_from_collection` and assert `run_extraction_stage` writes `extracted_evidence.json`;
- patch `main.load_evidence_file` and assert `run_evidence_preparation_stage` handles external evidence without URL collection.

- [ ] **Step 2: Run focused tests to verify failure**

Run: `python -m pytest tests/test_phase1_state_integration.py -q`

Expected: FAIL with import errors for missing stage functions.

- [ ] **Step 3: Refactor `main.py` stage boundaries**

Modify `main.py` so:
- imports include `choose_collection_strategy`, `collect_web_materials`, and `extract_evidence_from_collection`;
- `run_strategy_stage(context, state)` owns strategy selection and records strategy state/action;
- `run_collection_stage(context, state, strategy_stage)` owns raw collection and `collection_summary.json`;
- `run_extraction_stage(context, state, collection_stage)` owns extraction and `extracted_evidence.json`;
- `run_evidence_preparation_stage(context, state, extraction_stage=None)` owns external evidence loading or normalized extracted evidence, `web_recon.json`, evidence IDs, and phase artifact refs;
- `run_web_recon(context, state)` becomes a compatibility wrapper that calls the new stage runners.

- [ ] **Step 4: Run focused tests to verify pass**

Run: `python -m pytest tests/test_phase1_state_integration.py -q`

Expected: PASS.

### Task 4: Preserve End-To-End Behavior

**Files:**
- Modify as needed: `C:\Users\sliverhand\Desktop\web-pwn-agent\main.py`
- Modify as needed: `C:\Users\sliverhand\Desktop\web-pwn-agent\tests\test_phase1_state_integration.py`

- [ ] **Step 1: Run the full test suite**

Run: `python -m pytest -q`

Expected: all tests pass.

- [ ] **Step 2: Run a fail-closed CLI validation**

Run:

```powershell
python main.py --target http://127.0.0.1:5000 --scenario upload_to_native_parser --auto-collect --profile-hint bad_hint --output-dir runs_test_debug/phase3-contracts-bad-profile
```

Expected: command exits 0, summary reports `Bridge status: no_confident_bridge`, and generated artifacts include `collection_summary.json`, `extracted_evidence.json`, `bridge_analysis.json`, and `final_report.md`.

- [ ] **Step 3: Run an external evidence success CLI validation**

Run:

```powershell
python main.py --target http://127.0.0.1:5000 --scenario upload_to_native_parser --input-evidence examples/demo_upload_to_native_parser/generated/evidence_success.json --output-dir runs_test_debug/phase3-contracts-success
```

Expected: command exits 0, summary reports `Bridge status: bridge_selected`, and generated artifacts include `web_recon.json`, `bridge_analysis.json`, `pwn_triage.json`, and `final_report.md`.

### Task 5: Update State And README

**Files:**
- Modify: `C:\Users\sliverhand\Desktop\web-pwn-agent\state.md`
- Modify: `C:\Users\sliverhand\Desktop\web-pwn-agent\README.md`

- [ ] **Step 1: Update `state.md`**

Record Phase 3 actions, artifacts, tests, and any failed attempts. Include paths to `tools/stage_contracts.py`, `docs/phase3_stage_contracts.md`, and validation run directories.

- [ ] **Step 2: Update `README.md`**

Add a short Phase 3 runtime note that points readers to `docs/phase3_stage_contracts.md` and explains that the main workflow is now stage-contract driven while preserving Phase 2 URL-driven behavior.

- [ ] **Step 3: Run final verification**

Run: `python -m pytest -q`

Expected: all tests pass.

---

## Self-Review

- Spec coverage: The plan covers explicit stage contracts, schema documentation, runner boundaries, state/artifact ownership, and preservation of success/fail-closed behavior.
- Scope check: The plan does not add multi-agent execution, concurrency, new bridge logic, new Pwn triage logic, or broader scenario coverage.
- Type consistency: Contract names and stage runner names match the Phase 3 development document and the proposed implementation.
