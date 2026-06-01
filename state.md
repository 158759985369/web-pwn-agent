# Analysis State

## Target / Challenge Name

- name: web-pwn-agent Phase 3 agent-ready runtime contracts
- entrypoint: main.py

## Environment / Authorization Scope

- scenario type: authorized local project development
- authorization confirmed by: user request in this workspace
- environment notes: Preparing Phase 3 contract-driven runtime refactor only; no live unauthorized target activity.

## Current Phase

- phase: Phase 3 review polishing
- last updated: 2026-06-01

## Evidence Collected

| id | evidence | location | interpretation |
| --- | --- | --- | --- |
| E-001 | Phase 2C requires choosing a deterministic collection strategy from a target URL before invoking Phase 2A and Phase 2B. | docs/url_driven_phase2c_test_strategy.md | Implementation should add strategy and scheduling layers without changing bridge or Pwn logic. |
| E-002 | Phase 2A exposes `collect_web_materials(target_url, profile, artifact_dir)`. | tools/web_collector.py | The Phase 2C runner can delegate raw collection instead of reimplementing request logic. |
| E-003 | Phase 2B exposes `extract_evidence_from_collection(collection_summary)`. | tools/evidence_extractor.py | The Phase 2C runner can turn Phase 2A output into a ready-to-analyze evidence bundle. |
| E-004 | Full repository test suite reports 66 passing tests. | pytest output from `python -m pytest` | New strategy/orchestration behavior did not regress existing state, collector, or extractor tests. |
| E-005 | Phase 2D requires explicit URL-driven mode, strategy selection, collection, extraction, normalization, bridge analysis, artifact preservation, and fail-closed behavior. | docs/url_driven_phase2d_workflow_integration.md | Main workflow should add `--auto-collect` and preserve `collection_summary.json` plus `extracted_evidence.json` before continuing into existing bridge/Pwn stages. |
| E-006 | `main.py` already had an implicit no-input-evidence URL-driven path, but it was labeled Phase 2C and did not save independent intermediate artifacts. | main.py | Phase 2D should refine orchestration rather than replace collector, extractor, bridge, or triage logic. |
| E-007 | Full repository test suite reports 79 passing tests after Phase 2D changes. | `python -m pytest -q` | The explicit URL-driven path did not regress existing state, collector, extractor, strategy, bridge, or triage tests. |
| E-008 | Real CLI validation produced a URL-driven success run with `bridge_selected` and a fail-closed unreachable-target run with `collection_failed` and `extraction_failed`. | runs_test_debug/phase2d-success-cli, runs_test_debug/phase2d-fail-cli | Phase 2D behavior works through generated run artifacts, not only mocked integration tests. |
| E-009 | Review found that strategy-planning failures wrote `{}` to `collection_summary.json`, and final summary/report artifact refs omitted Phase 2D intermediate artifacts. | main.py review and bad-profile CLI run | Phase 2D needed stronger artifact preservation and reporting references for planning-failure and final-output paths. |
| E-010 | Full repository test suite still reports 79 passing tests after P1/P2 fixes. | `python -m pytest -q` | Review fixes did not regress the workflow. |
| E-011 | Bad-profile CLI validation now writes structured `collection_summary.json` with `collection_planning_failed`, strategy status, and error, while summary includes both Phase 2D intermediate artifact refs. | runs_test_debug/phase2d-review-fixed-bad-profile | The P1 artifact-preservation issue is fixed and P2 summary refs are present. |
| E-012 | Phase 1 and Phase 2 are complete and should be treated as the baseline for the next development window. | docs/phase1_phase2_handoff.md | Phase 3 should not redo state, URL collection, extraction, bridge, or Pwn triage work. |
| E-013 | Phase 3 requires explicit stage contracts, stage runner boundaries, a modular orchestrator, and consistent state/artifact ownership. | docs/phase3_agent_ready_contracts.md | The next implementation should formalize the runtime shape rather than broaden analysis capability. |
| E-014 | The long-term roadmap expects Phase 3 to prepare for lightweight agentization, scenario expansion, and later runtime maturity without introducing those features too early. | docs/phase3_to_phase6_roadmap.md | Phase 3 changes should preserve evidence-first, fail-closed, reproducible behavior and avoid premature multi-agent or concurrency design. |
| E-015 | Current `main.py` already has coarse stage functions, but `run_web_recon` still combines strategy selection, collection, extraction, normalization, evidence recording, and artifact saving. | main.py | The strongest Phase 3 refactor target is splitting Web recon into explicit strategy, collection, extraction, and evidence preparation stages. |
| E-016 | Stage contract tests verify stable serialized output fields for strategy, collection, extraction, evidence preparation, bridge, Pwn, and report outputs. | tests/test_stage_contracts.py | Phase 3 contracts are now encoded in code rather than documentation only. |
| E-017 | Full repository test suite reports 87 passing tests after the Phase 3 refactor. | `python -m pytest -q` | Existing Phase 1/2 behavior and new Phase 3 structure tests pass together. |
| E-018 | CLI validation produced both a bad-profile fail-closed run and an external-evidence bridge-selected run after the stage refactor. | runs_test_debug/phase3-contracts-bad-profile, runs_test_debug/phase3-contracts-success | The stage-based runtime preserves real command-line behavior for failure and success paths. |
| E-019 | Review found that bridge, Pwn, and report stages had contract classes but did not return `contract` payloads from their runners. | main.py review | Phase 3 contract coverage needed to extend across the full runtime, not only Web-side stages. |
| E-020 | Review found URL-driven artifact path metadata embedded inside `url_driven_phase2d` evidence summaries. | generated web_recon.json review | Artifact references should stay in summary/state artifact maps rather than leaking into the evidence result payload. |
| E-021 | Full repository test suite reports 90 passing tests after review fixes. | `python -m pytest -q` | Review fixes did not regress existing behavior and added targeted coverage for contract completeness and artifact-summary cleanliness. |
| E-022 | Follow-up review found URL-driven runs still wrote `external_evidence_bundle`, and empty collection/extraction `artifact_path` fields were omitted from contract serialization. | main.py, tools/stage_contracts.py, generated web_recon.json review | URL-driven evidence should remain distinct from external evidence, and documented contract fields should serialize stably even when empty. |
| E-023 | Full repository test suite reports 91 passing tests after the follow-up review fixes. | `python -m pytest -q` | URL-driven evidence cleanup and stable contract serialization did not regress the staged runtime. |
| E-024 | Current-code URL-driven bad-profile validation no longer writes `external_evidence_bundle` or artifact path metadata into `web_recon.json`, but the final report summary still says it captures external evidence ingestion. | runs_test_debug/phase3-current-review/20260601-145804-upload_to_native_parser | The data payload issue is fixed; one report summary string is now semantically stale for URL-driven runs. |
| E-025 | Full repository test suite reports 92 passing tests after the report summary wording fix. | `python -m pytest -q` | The source-neutral report summary wording is covered without regressing the staged runtime. |
| E-026 | Fresh URL-driven bad-profile validation report now says it captures evidence preparation and does not contain `external evidence ingestion`. | runs_test_debug/phase3-report-summary-review/20260601-154118-upload_to_native_parser | The final report wording now matches both external evidence and URL-driven evidence paths. |
| E-027 | Git handoff cleanup found generated run artifacts, root demo artifacts, pytest/Python caches, and `*.pyc` files tracked in the initial local commit. | `git ls-files`, `git status --short` | These files should be removed from the repository before pushing to GitHub, and future generated outputs should be ignored. |

## Hypotheses

| id | hypothesis | supported by | confidence |
| --- | --- | --- | --- |
| H-001 | A small standalone strategy module plus a URL-driven runner is sufficient for Phase 2C. | E-001, E-002, E-003 | high |
| H-002 | Keeping unsupported hints fail-closed is safer than guessing a more aggressive profile. | E-001 | high |
| H-003 | Phase 2D can be completed with focused changes in `main.py`, integration tests, and README documentation while preserving existing module boundaries. | E-005, E-006 | high |
| H-004 | Phase 3 can be completed with focused contract/dataclass additions plus a staged orchestrator refactor, while preserving existing tool module behavior. | E-012, E-013, E-015 | medium-high |
| H-005 | Keeping the current collector, extractor, bridge analyzer, triage, and state manager APIs stable is the safest way to stay aligned with the Phase 3-to-6 roadmap. | E-012, E-014 | high |
| H-006 | The runtime is now ready for later lightweight role wrappers because each major workflow boundary has a callable stage runner and output contract. | E-016, E-017, E-018 | medium-high |

## Actions Taken

| id | action | result | artifacts |
| --- | --- | --- | --- |
| A-001 | Read Phase 2A, Phase 2B, and Phase 2C design docs plus existing collector/extractor/orchestrator code. | Confirmed the correct scope is strategy selection and orchestration only. | docs/url_driven_phase2a_web_collection.md, docs/url_driven_phase2b_evidence_extraction.md, docs/url_driven_phase2c_test_strategy.md |
| A-002 | Added Phase 2C tests before implementation. | Tests first failed because `web_strategy` did not exist, confirming the missing layer. | tests/test_web_strategy.py |
| A-003 | Implemented `choose_collection_strategy` and `run_url_driven_collection`. | URL input now selects `upload_demo` or `basic_http`, invokes Phase 2A, invokes Phase 2B, and returns a combined result. | tools/web_strategy.py |
| A-004 | Updated README URL-driven section. | Documentation now names the Phase 2C entrypoint and preserves the layer split. | README.md |
| A-005 | Added Phase 2D tests before implementation. | Tests failed because `--auto-collect`, `--strategy-profile`, RunContext fields, and intermediate artifact persistence were missing. | tests/test_phase1_state_integration.py |
| A-006 | Implemented explicit Phase 2D mode in the main orchestrator. | `--auto-collect` now gates URL-driven execution, `--strategy-profile` selects the collection strategy, and runs save `collection_summary.json` plus `extracted_evidence.json`. | main.py |
| A-007 | Updated README URL-driven command documentation. | User-facing docs now show `--auto-collect --strategy-profile upload_demo` and mark `--profile-hint` as a deprecated alias. | README.md |
| A-008 | Ran Phase 2D verification. | Focused integration tests, full pytest suite, success CLI run, and unreachable-target fail-closed CLI run all completed with expected results. | tests/test_phase1_state_integration.py, runs_test_debug/phase2d-success-cli, runs_test_debug/phase2d-fail-cli |
| A-009 | Fixed review P1/P2 findings. | Phase 2D now writes structured planning-failure collection artifacts, exposes `url_driven_phase2d` while keeping `url_driven_phase2c` as a compatibility alias, and includes collection/extraction artifacts in summary and final report refs. | main.py, tests/test_phase1_state_integration.py |
| A-010 | Read Phase 1/2 handoff, Phase 3 contract document, and Phase 3-to-6 roadmap. | Confirmed Phase 3 is the active development scope and that prior phases should be preserved as baseline behavior. | docs/phase1_phase2_handoff.md, docs/phase3_agent_ready_contracts.md, docs/phase3_to_phase6_roadmap.md |
| A-011 | Inspected current orchestrator, strategy module, state manager, artifact helper, normalizer, and relevant tests. | Confirmed the repository already has working Phase 2D integration tests and coarse stage functions, but lacks stable stage contracts and fully explicit stage boundaries. | main.py, tools/web_strategy.py, tools/state_manager.py, tests/test_phase1_state_integration.py, tests/test_web_strategy.py |
| A-012 | Wrote a persistent Phase 3 implementation plan. | Captured contract, documentation, orchestrator, verification, and state/documentation tasks as an executable checklist. | docs/superpowers/plans/2026-06-01-phase3-agent-ready-runtime-contracts.md |
| A-013 | Added Phase 3 stage contract dataclasses and tests. | Contracts now serialize stable dictionary shapes for stage outputs and are covered by focused tests. | tools/stage_contracts.py, tests/test_stage_contracts.py |
| A-014 | Documented Phase 3 stage contracts. | The repository now has a stable human-readable reference for stage purpose, inputs, outputs, state ownership, artifact ownership, and future agent mappings. | docs/phase3_stage_contracts.md |
| A-015 | Refactored `main.py` into explicit strategy, collection, extraction, and evidence preparation stage runners. | URL-driven execution now has clearer boundaries while preserving `run_web_recon` compatibility and Phase 2D artifact/report behavior. | main.py, tests/test_phase1_state_integration.py |
| A-016 | Updated README with Phase 3 runtime core notes. | User-facing documentation now points to stage contracts and accurately describes the staged sequential runtime. | README.md |
| A-017 | Ran Phase 3 verification. | Contract tests, focused integration tests, full test suite, bad-profile CLI fail-closed run, and external-evidence success CLI run passed. | tests/test_stage_contracts.py, tests/test_phase1_state_integration.py, runs_test_debug/phase3-contracts-bad-profile, runs_test_debug/phase3-contracts-success |
| A-018 | Fixed Phase 3 review findings. | Bridge, Pwn, and report stages now return contract payloads; URL-driven artifact paths are passed separately from evidence summaries; the unused `run_url_driven_collection` import was removed from `main.py`. | main.py, tests/test_phase1_state_integration.py |
| A-019 | Ran review-fix verification. | Focused integration tests, full pytest suite, and a clean bad-profile CLI run all passed; generated `web_recon.json` no longer contains artifact path metadata inside `url_driven_phase2d`. | runs_test_debug/phase3-review-fixed-clean-bad-profile |
| A-020 | Fixed follow-up Phase 3 review findings. | URL-driven evidence preparation no longer writes `external_evidence_bundle`, and collection/extraction contracts now preserve `artifact_path` even when empty. | main.py, tools/stage_contracts.py, tests/test_phase1_state_integration.py, tests/test_stage_contracts.py |
| A-021 | Ran follow-up review verification. | Targeted RED tests failed before implementation, then focused tests and the full pytest suite passed after the fix. | tests/test_phase1_state_integration.py, tests/test_stage_contracts.py |
| A-022 | Reviewed current Phase 3 follow-up fix output. | Full pytest still passed, and a fresh URL-driven bad-profile CLI run confirmed the cleaned `web_recon.json`; review found one stale final-report summary phrase. | runs_test_debug/phase3-current-review/20260601-145804-upload_to_native_parser |
| A-023 | Fixed stale final-report summary wording. | The P0 report summary now uses source-neutral evidence preparation wording instead of claiming external evidence ingestion for every run. | tools/report_generator.py, tests/test_report_generator.py |
| A-024 | Reviewed the report wording fix. | Focused report-generator test, full pytest suite, and a fresh URL-driven bad-profile CLI run passed; the generated report no longer contains the stale phrase. | runs_test_debug/phase3-report-summary-review/20260601-154118-upload_to_native_parser |
| A-025 | Cleaned repository handoff artifacts. | Added `.gitignore` and removed generated `artifacts/`, `runs/`, `runs_test_debug/`, `.pytest_cache/`, `__pycache__/`, and tracked `*.pyc` files from the working tree. | .gitignore, git status |

## Failed Attempts

| id | attempt | failure signal | lesson |
| --- | --- | --- | --- |
| F-001 | Checked git status for repository context. | Directory is not a git repository. | Continue in-place and do not claim commits. |
| F-002 | Ran Phase 2C tests before implementation. | `ModuleNotFoundError: No module named 'web_strategy'`. | Confirmed the expected RED state before adding production code. |
| F-003 | Ran Phase 2D focused tests before implementation. | CLI rejected `--auto-collect --strategy-profile`, and `RunContext` did not have Phase 2D fields. | Confirmed the expected RED state for the new explicit URL-driven mode. |
| F-004 | Ran Phase 3 contract tests before implementation. | `ModuleNotFoundError: No module named 'stage_contracts'`. | Confirmed the expected RED state before adding contract dataclasses. |
| F-005 | Ran Phase 3 runner-boundary tests before implementation. | `ImportError: cannot import name 'run_collection_stage' from 'main'`. | Confirmed the orchestrator lacked the explicit stage runner API required by Phase 3. |
| F-006 | Initial focused tests after stage refactor still expected `run_web_recon` to call the old `run_url_driven_collection` aggregator. | Two tests failed because they asserted the old internal implementation detail rather than the new Phase 3 stage boundaries. | Updated tests to verify strategy, collection, and extraction stage calls while preserving compatibility output. |
| F-007 | Ran review-fix tests before implementation. | Tests failed because bridge/Pwn/report stage outputs lacked `contract`, and URL-driven evidence summaries still contained artifact path metadata. | Confirmed review findings were reproducible before fixing them. |
| F-008 | First artifact-metadata fix changed two flat fields into nested `artifact_paths`, but still embedded artifact metadata inside `url_driven_phase2d`. | Targeted tests failed on `artifact_paths` presence. | Moved artifact paths into a separate internal parameter and kept evidence summaries clean. |
| F-009 | Ran follow-up review tests before implementation. | URL-driven Web recon test failed because `external_evidence_bundle` was still present, and the contract test failed with `KeyError: 'artifact_path'`. | Confirmed both follow-up review findings were reproducible before changing production code. |

## Artifacts

| id | artifact | path | why it matters |
| --- | --- | --- | --- |
| AR-001 | Strategy module | tools/web_strategy.py | Provides the new URL-driven strategy and orchestration layer. |
| AR-002 | Phase 2C tests | tests/test_web_strategy.py | Validates strategy selection, fail-closed unsupported hints, orchestration, and collection failure handling. |
| AR-003 | Working state file | state.md | Tracks the evidence-backed implementation run as required by AGENTS.md. |
| AR-004 | Phase 2D orchestration tests | tests/test_phase1_state_integration.py | Validates explicit URL-driven mode, strategy profile handoff, fail-closed no-evidence behavior, and saved intermediate artifacts. |
| AR-005 | Main orchestrator | main.py | Provides the new Phase 2D URL-driven execution path. |
| AR-006 | Review-fix verification run | runs_test_debug/phase2d-review-fixed-bad-profile | Demonstrates structured planning-failure artifact preservation and summary refs after P1/P2 fixes. |
| AR-007 | Phase 3 executable implementation plan | docs/superpowers/plans/2026-06-01-phase3-agent-ready-runtime-contracts.md | Preserves the development checklist used for the contract-driven runtime refactor. |
| AR-008 | Stage contract module | tools/stage_contracts.py | Defines stable output contracts for major runtime stages. |
| AR-009 | Stage contract tests | tests/test_stage_contracts.py | Verifies the contract shapes expected by future stage and agent wrappers. |
| AR-010 | Phase 3 contract documentation | docs/phase3_stage_contracts.md | Documents stage responsibilities, state ownership, artifact ownership, and future agent mapping. |
| AR-011 | Phase 3 bad-profile validation run | runs_test_debug/phase3-contracts-bad-profile | Demonstrates fail-closed behavior and preserved URL-driven artifacts after the stage refactor. |
| AR-012 | Phase 3 success validation run | runs_test_debug/phase3-contracts-success | Demonstrates bridge-selected and Pwn-triage behavior after the stage refactor. |
| AR-013 | Phase 3 review-fix validation run | runs_test_debug/phase3-review-fixed-clean-bad-profile | Demonstrates clean fail-closed artifacts after contract-completeness and evidence-summary cleanup fixes. |
| AR-014 | Phase 3 follow-up review tests | tests/test_phase1_state_integration.py, tests/test_stage_contracts.py | Locks URL-driven evidence semantics and stable collection/extraction contract keys. |
| AR-015 | Current review validation run | runs_test_debug/phase3-current-review/20260601-145804-upload_to_native_parser | Confirms the current URL-driven bad-profile output and exposes the remaining stale report summary wording. |
| AR-016 | Report summary review validation run | runs_test_debug/phase3-report-summary-review/20260601-154118-upload_to_native_parser | Confirms the generated URL-driven report now uses source-neutral evidence preparation wording. |
| AR-017 | Handoff cleanup ignore file | .gitignore | Prevents generated run outputs, root artifacts, caches, and local environment files from being re-added accidentally. |

## Open Questions

- OQ-001: Future phases may decide whether to remove the deprecated `--profile-hint` alias after downstream docs or scripts have moved to `--strategy-profile`.
- OQ-002: Future Phase 4 work should decide whether stage runners become thin agent wrappers directly or whether a separate role class layer is useful.

## Next Steps

- NS-001: Review generated Phase 2D run artifacts if more manual evidence inspection is needed.
- NS-002: Extend Phase 2D with additional deterministic profiles only after concrete collector/extractor support exists.
- NS-003: Add new strategy profiles only when there is concrete evidence and deterministic collector support for them.
- NS-004: Review Phase 3 stage contract outputs and decide whether any downstream tooling needs a dedicated `strategy_plan.json` artifact.
- NS-005: Begin Phase 4 only after confirming the stage runner contracts are stable enough for role wrappers.

## Confidence Level

- overall confidence: high
- biggest uncertainty: The runtime contracts now cover all major stages, but Phase 4 may still reveal whether additional role-level metadata is needed for agent wrappers.
