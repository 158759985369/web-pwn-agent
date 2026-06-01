# Phase 2B Evidence Extraction Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a standalone Phase 2B extractor that converts Phase 2A raw Web collection artifacts into structured evidence bundles accepted by the current normalization and bridge pipeline.

**Architecture:** Add `tools/evidence_extractor.py` as the only production module for this phase. It will load collection summaries or artifact paths, unwrap Phase 2A response bodies, apply deterministic extraction rules, and return stable evidence-bundle-like dictionaries with explicit failure status when extraction cannot proceed.

**Tech Stack:** Python standard library, existing `unittest` test style, existing `tools/evidence_normalizer.py` compatibility.

---

### Task 1: Extract Upload Demo Success Evidence

**Files:**
- Create: `tools/evidence_extractor.py`
- Create: `tests/test_evidence_extractor.py`

- [ ] **Step 1: Write the failing test**

Create a test that writes a Phase 2A-style `raw_response_success.json`, calls `extract_evidence_from_artifacts`, and expects one medium-confidence upload finding with parser-like indicators and preserved `suggested_target`.

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_evidence_extractor.py::EvidenceExtractorTests::test_extracts_upload_success_artifact -v`

Expected: FAIL because `evidence_extractor` does not exist.

- [ ] **Step 3: Write minimal implementation**

Create `extract_evidence_from_artifacts(target, profile, raw_artifact_paths)` plus helper loading and upload success extraction.

- [ ] **Step 4: Run test to verify it passes**

Run the same pytest command.

Expected: PASS.

### Task 2: Extract Weak Upload And Empty Basic HTTP Outcomes

**Files:**
- Modify: `tools/evidence_extractor.py`
- Modify: `tests/test_evidence_extractor.py`

- [ ] **Step 1: Write failing tests**

Add tests for weak upload evidence and `basic_http` root/health responses with no bridge-relevant finding.

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_evidence_extractor.py -v`

Expected: weak/basic tests FAIL until implementation is expanded.

- [ ] **Step 3: Implement deterministic rules**

Add weak upload extraction and valid empty findings for `basic_http`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/test_evidence_extractor.py -v`

Expected: PASS.

### Task 3: Collection Summary Entry Point And Failure Handling

**Files:**
- Modify: `tools/evidence_extractor.py`
- Modify: `tests/test_evidence_extractor.py`

- [ ] **Step 1: Write failing tests**

Add tests for `extract_evidence_from_collection`, malformed JSON, missing artifact, unsupported artifact structure, and unsupported profile.

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_evidence_extractor.py -v`

Expected: new failure tests FAIL until explicit failure bundles are implemented.

- [ ] **Step 3: Implement status-object failures**

Return bundles with `status: "extraction_failed"`, empty findings, and an `error` string for invalid inputs; return `status: "completed"` for normal outputs.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/test_evidence_extractor.py -v`

Expected: PASS.

### Task 4: Normalizer Compatibility Verification

**Files:**
- Modify: `tests/test_evidence_extractor.py`

- [ ] **Step 1: Write failing compatibility test**

Add a test that passes extractor output to `normalize_evidence_bundle` and verifies normalized finding fields survive.

- [ ] **Step 2: Run test to verify it fails if incompatible**

Run: `python -m pytest tests/test_evidence_extractor.py::EvidenceExtractorTests::test_extracted_bundle_is_normalizer_compatible -v`

Expected: FAIL if output shape is not compatible.

- [ ] **Step 3: Adjust only extractor output shape if needed**

Keep the evidence bundle format stable: `target`, `scenario_hint`, `findings`, and optional `status`/`error`.

- [ ] **Step 4: Run complete verification**

Run: `python -m pytest tests/test_evidence_extractor.py tests/test_web_collector.py tests/test_phase1_state_integration.py tests/test_state_manager.py -v`

Expected: PASS.

### Task 5: State Update And Final Verification

**Files:**
- Modify: `state.md`

- [ ] **Step 1: Update state**

Record actions, artifacts, tests, uncertainties, and confidence after implementation.

- [ ] **Step 2: Run full available test suite**

Run: `python -m pytest -v`

Expected: PASS.

- [ ] **Step 3: Note git limitation**

Because this workspace is not a git repository, do not claim commits were made.
