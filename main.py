"""Minimal orchestrator entrypoint for the Web-Pwn workflow prototype."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


REPO_ROOT = Path(__file__).resolve().parent
TOOLS_DIR = REPO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from artifact_manager import save_artifact
from bridge_analyzer import analyze_bridge
from evidence_extractor import extract_evidence_from_collection
from evidence_loader import load_evidence_file
from evidence_normalizer import normalize_evidence_bundle
from pwn_tools import collect_target_profile
from report_generator import generate_p0_report
from stage_contracts import (
    BridgeStageOutput,
    CollectionStageOutput,
    EvidencePreparationStageOutput,
    ExtractionStageOutput,
    PwnStageOutput,
    ReportStageOutput,
    StrategyStageOutput,
)
from state_manager import StateManager
from web_collector import collect_web_materials
from web_strategy import choose_collection_strategy
from web_tools import collect_web_info


SCENARIO_CHOICES = (
    "upload_to_native_parser",
    "web_rce_to_local_pwn",
    "ssrf_to_internal_pwn",
)


@dataclass
class RunContext:
    target: str
    scenario: str
    run_dir: Path
    artifact_dir: Path
    state_path: Path
    state_json_path: Path
    binary_path: str | None = None
    input_evidence: str | None = None
    run_name: str | None = None
    strict_fail_closed: bool = False
    auto_collect: bool = False
    strategy_profile: str | None = None
    profile_hint: str | None = None
    include_health: bool = False


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the minimal Web-Pwn prototype orchestrator.")
    parser.add_argument("--target", required=True, help="Target URL or entry identifier.")
    parser.add_argument(
        "--scenario",
        required=True,
        choices=sorted(SCENARIO_CHOICES),
        help="Prototype scenario type.",
    )
    parser.add_argument("--binary-path", help="Optional binary path for Pwn triage.")
    parser.add_argument("--input-evidence", help="Optional external JSON evidence bundle.")
    parser.add_argument(
        "--auto-collect",
        action="store_true",
        help="Enable explicit Phase 2D URL-driven strategy, collection, and evidence extraction mode.",
    )
    parser.add_argument(
        "--strategy-profile",
        help="Optional Phase 2D collection strategy profile, for example upload_demo or basic_http.",
    )
    parser.add_argument(
        "--profile-hint",
        help="Deprecated alias for --strategy-profile.",
    )
    parser.add_argument(
        "--include-health",
        action="store_true",
        help="For Phase 2C basic_http collection, also request GET /health.",
    )
    parser.add_argument("--run-name", help="Optional human-friendly run label.")
    parser.add_argument(
        "--strict-fail-closed",
        action="store_true",
        help="Explicitly enforce the default fail-closed behavior in terminal output.",
    )
    parser.add_argument(
        "--output-dir",
        default="runs",
        help="Root directory for generated runs. Defaults to ./runs",
    )
    return parser.parse_args()


def build_run_context(args: argparse.Namespace) -> RunContext:
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    run_slug = args.run_name or args.scenario
    run_dir = REPO_ROOT / args.output_dir / f"{timestamp}-{run_slug}"
    artifact_dir = run_dir / "artifacts"
    state_path = run_dir / "state.md"
    state_json_path = run_dir / "state.json"

    artifact_dir.mkdir(parents=True, exist_ok=True)
    return RunContext(
        target=args.target,
        scenario=args.scenario,
        run_dir=run_dir,
        artifact_dir=artifact_dir,
        state_path=state_path,
        state_json_path=state_json_path,
        binary_path=args.binary_path,
        input_evidence=args.input_evidence,
        run_name=args.run_name,
        strict_fail_closed=args.strict_fail_closed,
        auto_collect=args.auto_collect,
        strategy_profile=args.strategy_profile,
        profile_hint=args.profile_hint,
        include_health=args.include_health,
    )


def _validate_external_target(cli_target: str, evidence_target: str) -> None:
    if not evidence_target:
        return
    if cli_target == evidence_target:
        return
    cli_parsed = urlparse(cli_target)
    evidence_parsed = urlparse(evidence_target)
    if (
        cli_parsed.scheme
        and evidence_parsed.scheme
        and cli_parsed.scheme == evidence_parsed.scheme
        and cli_parsed.netloc == evidence_parsed.netloc
    ):
        return
    raise ValueError(
        "CLI target and evidence file target do not match: "
        f"`{cli_target}` != `{evidence_target}`"
    )


def _url_strategy_profile(context: RunContext) -> str | None:
    return context.strategy_profile or context.profile_hint


def _phase2d_collection_artifact_payload(phase2d_result: dict[str, Any]) -> dict[str, Any]:
    collection_summary = phase2d_result.get("collection_summary")
    if isinstance(collection_summary, dict):
        return collection_summary

    strategy = phase2d_result.get("strategy")
    error = str(phase2d_result.get("error") or "URL-driven collection did not run.")
    return {
        "target": phase2d_result.get("target", ""),
        "profile": "",
        "status": phase2d_result.get("status", "collection_planning_failed"),
        "requests_made": 0,
        "artifacts": [],
        "error": error,
        "strategy": strategy if isinstance(strategy, dict) else {},
        "notes": ["Collection stopped before issuing any requests."],
    }


def _collection_preferences(context: RunContext) -> dict[str, Any] | None:
    return {"include_health": True} if context.include_health else None


def _strategy_stage_contract(strategy: dict[str, Any]) -> dict[str, Any]:
    output = StrategyStageOutput(
        target=str(strategy.get("target", "")),
        selected_profile=str(strategy.get("selected_profile", "")),
        reason=str(strategy.get("reason", strategy.get("error", ""))),
        requested_routes=list(strategy.get("requested_routes", [])),
        collection_mode=str(strategy.get("collection_mode", "")),
        collection_target=str(strategy.get("collection_target", "")),
        collector_profile=strategy.get("collector_profile", ""),
        status=str(strategy.get("status", "")),
        notes=list(strategy.get("notes", [])),
        error=str(strategy.get("error", "")),
    )
    return output.to_dict()


def _collection_summary_from_strategy_failure(
    strategy: dict[str, Any],
    target: str,
) -> dict[str, Any]:
    error = str(strategy.get("error") or "Strategy selection failed.")
    return {
        "target": target,
        "profile": "",
        "status": "collection_planning_failed",
        "requests_made": 0,
        "artifacts": [],
        "error": error,
        "strategy": strategy,
        "notes": ["Collection stopped before issuing any requests."],
    }


def _extraction_failure_from_collection(collection_summary: dict[str, Any]) -> dict[str, Any]:
    return {
        "target": str(collection_summary.get("target", "")),
        "scenario_hint": "",
        "findings": [],
        "status": "extraction_failed",
        "error": str(collection_summary.get("error") or "Collection did not complete."),
    }


def _phase2d_status(
    collection_summary: dict[str, Any],
    extracted_evidence: dict[str, Any],
) -> str:
    if collection_summary.get("status") == "collection_planning_failed":
        return "collection_planning_failed"
    if collection_summary.get("status") != "completed":
        return "collection_failed"
    if extracted_evidence.get("status") != "completed":
        return "extraction_failed"
    return "completed"


def _phase2d_result_from_stages(
    context: RunContext,
    strategy_stage: dict[str, Any],
    collection_stage: dict[str, Any],
    extraction_stage: dict[str, Any],
) -> dict[str, Any]:
    collection_summary = collection_stage["collection_summary"]
    extracted_evidence = extraction_stage["extracted_evidence"]
    result = {
        "target": context.target,
        "strategy": strategy_stage["strategy"],
        "collection_summary": collection_summary,
        "extracted_evidence": extracted_evidence,
        "status": _phase2d_status(collection_summary, extracted_evidence),
    }
    if strategy_stage["strategy"].get("error"):
        result["error"] = strategy_stage["strategy"]["error"]
    elif collection_summary.get("error"):
        result["error"] = collection_summary["error"]
    elif extracted_evidence.get("error"):
        result["error"] = extracted_evidence["error"]
    return result


def run_strategy_stage(context: RunContext, state: StateManager) -> dict[str, Any]:
    state.set_phase("Strategy Selection")
    strategy = choose_collection_strategy(
        target_url=context.target,
        profile_hint=_url_strategy_profile(context),
        collection_preferences=_collection_preferences(context),
    )
    contract = _strategy_stage_contract(strategy)
    status = strategy.get("status", "<unknown>")

    if status == "planned":
        state.add_action(
            action="Selected Phase 3 Web collection strategy.",
            result=(
                f"Selected `{strategy.get('selected_profile', '<unknown>')}` for "
                f"`{strategy.get('collection_target', context.target)}` because "
                f"{strategy.get('reason', 'no reason recorded')}"
            ),
            artifacts="none",
        )
    else:
        state.add_failed_attempt(
            attempt="Attempted Phase 3 Web collection strategy selection.",
            failure_signal=strategy.get("error", "Strategy selection failed."),
            lesson="Fail closed before collection when the strategy contract cannot be planned.",
        )
        state.add_action(
            action="Selected Phase 3 Web collection strategy.",
            result=(
                f"Strategy selection stopped with status `{status}`; "
                f"error `{strategy.get('error', '<none>')}`."
            ),
            artifacts="none",
        )

    return {"strategy": strategy, "contract": contract}


def run_collection_stage(
    context: RunContext,
    state: StateManager,
    strategy_stage: dict[str, Any],
) -> dict[str, Any]:
    state.set_phase("Collection")
    strategy = strategy_stage["strategy"]
    if strategy.get("status") == "planned":
        collection_summary = collect_web_materials(
            target_url=strategy["collection_target"],
            profile=strategy["collector_profile"],
            artifact_dir=context.artifact_dir,
        )
    else:
        collection_summary = _collection_summary_from_strategy_failure(strategy, context.target)

    artifact = save_artifact(
        "collection_summary.json",
        collection_summary,
        str(context.artifact_dir),
    )
    contract = CollectionStageOutput(
        target=str(collection_summary.get("target", context.target)),
        profile=str(collection_summary.get("profile", strategy.get("selected_profile", ""))),
        status=str(collection_summary.get("status", "")),
        requests_made=int(collection_summary.get("requests_made", 0) or 0),
        raw_artifacts=list(collection_summary.get("artifacts", [])),
        notes=list(collection_summary.get("notes", [])),
        error=str(collection_summary.get("error", "")),
        artifact_path=artifact["path"],
    ).to_dict()

    state.add_artifact(
        artifact="URL-driven collection summary",
        path=artifact["path"],
        why_it_matters="Preserves the Phase 3 collection-stage handoff before evidence extraction.",
    )
    state.add_action(
        action="Ran Phase 3 collection stage.",
        result=(
            f"Collection status `{collection_summary.get('status', '<unknown>')}` with "
            f"{collection_summary.get('requests_made', 0)} request(s) made."
        ),
        artifacts=artifact["path"],
    )
    return {
        "collection_summary": collection_summary,
        "artifact": artifact,
        "contract": contract,
    }


def run_extraction_stage(
    context: RunContext,
    state: StateManager,
    collection_stage: dict[str, Any],
) -> dict[str, Any]:
    state.set_phase("Extraction")
    collection_summary = collection_stage["collection_summary"]
    if collection_summary.get("status") == "collection_planning_failed":
        extracted_evidence = _extraction_failure_from_collection(collection_summary)
    else:
        extracted_evidence = extract_evidence_from_collection(collection_summary)

    artifact = save_artifact(
        "extracted_evidence.json",
        extracted_evidence if extracted_evidence is not None else {},
        str(context.artifact_dir),
    )
    contract = ExtractionStageOutput(
        target=str(extracted_evidence.get("target", context.target)),
        scenario_hint=str(extracted_evidence.get("scenario_hint", "")),
        findings=list(extracted_evidence.get("findings", [])),
        status=str(extracted_evidence.get("status", "")),
        error=str(extracted_evidence.get("error", "")),
        artifact_path=artifact["path"],
    ).to_dict()

    state.add_artifact(
        artifact="URL-driven extracted evidence bundle",
        path=artifact["path"],
        why_it_matters="Preserves the Phase 3 extraction-stage findings before bridge normalization and analysis.",
    )
    state.add_action(
        action="Ran Phase 3 extraction stage.",
        result=(
            f"Extraction status `{extracted_evidence.get('status', '<unknown>')}` with "
            f"{len(extracted_evidence.get('findings', []))} finding(s)."
        ),
        artifacts=artifact["path"],
    )
    return {
        "extracted_evidence": extracted_evidence,
        "artifact": artifact,
        "contract": contract,
    }


def _prepare_external_evidence(context: RunContext) -> tuple[dict[str, Any], dict[str, Any], str]:
    raw_bundle = load_evidence_file(context.input_evidence or "")
    normalized_bundle = normalize_evidence_bundle(raw_bundle)
    _validate_external_target(context.target, normalized_bundle.get("target", ""))
    return raw_bundle, normalized_bundle, "external_evidence"


def _prepare_extracted_evidence(
    context: RunContext,
    extraction_stage: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any], str]:
    extracted_bundle = extraction_stage["extracted_evidence"]
    normalized_bundle = normalize_evidence_bundle(extracted_bundle)
    _validate_external_target(context.target, normalized_bundle.get("target", ""))
    return extracted_bundle, normalized_bundle, "url_driven_phase2d"


def run_evidence_preparation_stage(
    context: RunContext,
    state: StateManager,
    extraction_stage: dict[str, Any] | None = None,
    url_driven_result: dict[str, Any] | None = None,
    url_driven_artifact_paths: dict[str, str] | None = None,
) -> dict[str, Any]:
    state.set_phase("Evidence Preparation")
    expected_artifact_path = str(context.artifact_dir / "web_recon.json")
    external_bundle = None
    findings_source = "no_evidence_input"
    if context.input_evidence:
        external_bundle, normalized_bundle, findings_source = _prepare_external_evidence(context)
        scenario_hint = normalized_bundle.get("scenario_hint") or context.scenario
        web_info = collect_web_info(context.target, scenario_hint=scenario_hint)
        findings = normalized_bundle.get("findings", [])
    elif context.auto_collect:
        if extraction_stage is None:
            raise ValueError("URL-driven evidence preparation requires an extraction stage output.")
        extracted_bundle, normalized_bundle, findings_source = _prepare_extracted_evidence(
            context,
            extraction_stage,
        )
        scenario_hint = normalized_bundle.get("scenario_hint") or context.scenario
        web_info = collect_web_info(context.target, scenario_hint=scenario_hint)
        findings = normalized_bundle.get("findings", [])
        if url_driven_result is None:
            url_driven_result = {
                "target": context.target,
                "strategy": {},
                "collection_summary": {},
                "extracted_evidence": extracted_bundle,
                "status": extracted_bundle.get("status", "extraction_failed"),
            }
        web_info["url_driven_phase2d"] = url_driven_result
        web_info["url_driven_phase2c"] = url_driven_result
    else:
        web_info = collect_web_info(context.target, scenario_hint=None)
        findings = []
        state.add_failed_attempt(
            attempt="Started Web recon without external evidence or explicit URL-driven collection.",
            failure_signal="No `--input-evidence` file was provided and `--auto-collect` was not enabled.",
            lesson="Enable `--auto-collect` for Phase 2D URL-driven runs, or provide a structured evidence bundle.",
        )

    web_info["findings"] = findings
    web_info["findings_source"] = findings_source
    if external_bundle:
        web_info["external_evidence_bundle"] = external_bundle

    evidence_ids: list[str] = []
    if findings:
        for finding in findings:
            if not finding.get("artifact_path"):
                finding["artifact_path"] = expected_artifact_path
            evidence_id = state.add_evidence(
                evidence=finding["evidence_text"],
                location=finding["artifact_path"] or expected_artifact_path,
                interpretation=(
                    f"Structured Web finding of type `{finding['finding_type']}` with "
                    f"{finding['confidence']} confidence."
                ),
            )
            finding["state_evidence_id"] = evidence_id
            evidence_ids.append(evidence_id)
    else:
        evidence_id = state.add_evidence(
            evidence=f"Loaded a Web evidence context for target `{context.target}` but no bridge-relevant findings were present.",
            location=expected_artifact_path,
            interpretation="The workflow has baseline context, but bridge analysis must fail closed until usable findings exist.",
        )
        evidence_ids.append(evidence_id)

    artifact = save_artifact("web_recon.json", web_info, str(context.artifact_dir))

    phase2d_artifacts: dict[str, str] = {}
    if findings_source == "url_driven_phase2d":
        phase2d = web_info["url_driven_phase2d"]
        strategy = phase2d.get("strategy", {})
        collection_summary = _phase2d_collection_artifact_payload(phase2d)
        extracted_evidence = phase2d.get("extracted_evidence") or {}
        collection_summary_path = (
            url_driven_artifact_paths.get("collection_summary")
            if isinstance(url_driven_artifact_paths, dict)
            else None
        ) or str(context.artifact_dir / "collection_summary.json")
        extracted_evidence_path = (
            url_driven_artifact_paths.get("extracted_evidence")
            if isinstance(url_driven_artifact_paths, dict)
            else None
        ) or str(context.artifact_dir / "extracted_evidence.json")
        phase2d_artifacts = {
            "collection_summary": collection_summary_path,
            "extracted_evidence": extracted_evidence_path,
        }
        state.add_action(
            action="Ran Phase 2D URL-driven Web strategy, collection, and extraction.",
            result=(
                f"Phase 2D selected `{strategy.get('selected_profile', '<unknown>')}` "
                f"with collection target `{strategy.get('collection_target', '<unknown>')}`; "
                f"collection status `{collection_summary.get('status', '<unknown>')}`, "
                f"extraction status `{extracted_evidence.get('status', '<unknown>')}`, "
                f"overall status `{phase2d.get('status', '<unknown>')}`"
                f"{f'; error `{phase2d.get('error')}`' if phase2d.get('error') else ''}."
            ),
            artifacts=", ".join(
                [
                    collection_summary_path,
                    extracted_evidence_path,
                    artifact["path"],
                ]
            ),
        )

    state.add_action(
        action=(
            "Recorded Phase 2D Web recon handoff."
            if findings_source == "url_driven_phase2d"
            else "Ran the baseline Web recon collector."
        ),
        result=(
            f"Identified host `{web_info['host']}` and recorded "
            f"{len(findings)} structured bridge-relevant finding(s) from `{findings_source}`."
        ),
        artifacts=artifact["path"],
    )
    state.add_artifact(
        artifact="Web recon summary",
        path=artifact["path"],
        why_it_matters="Provides the first structured Web-side artifact for the run.",
    )
    state.set_next_steps(
        [
            "Review the structured Web findings and let the bridge analyzer evaluate them against explicit rules.",
            f"Carry evidence references {', '.join(evidence_ids)} into bridge analysis.",
        ]
    )
    state.set_confidence(
        overall_confidence="low" if not findings else "medium-low",
        biggest_uncertainty=(
            "The Web-side findings still require stronger live evidence before the downstream bridge can be treated as a confirmed exploit chain."
        ),
    )
    contract = EvidencePreparationStageOutput(
        target=context.target,
        scenario_hint=web_info.get("scenario_hint", ""),
        findings=findings,
        findings_source=findings_source,
        evidence_ids=evidence_ids,
        web_recon_artifact_path=artifact["path"],
        phase_artifact_paths=phase2d_artifacts,
        web_info=web_info,
    ).to_dict()
    return {
        "web_info": web_info,
        "artifact": artifact,
        "findings": findings,
        "evidence_ids": evidence_ids,
        "findings_source": findings_source,
        "phase2d_artifacts": phase2d_artifacts,
        "contract": contract,
    }


def run_web_recon(context: RunContext, state: StateManager) -> dict[str, Any]:
    if context.input_evidence or not context.auto_collect:
        return run_evidence_preparation_stage(context, state)

    strategy_stage = run_strategy_stage(context, state)
    collection_stage = run_collection_stage(context, state, strategy_stage)
    extraction_stage = run_extraction_stage(context, state, collection_stage)
    url_driven_result = _phase2d_result_from_stages(
        context,
        strategy_stage,
        collection_stage,
        extraction_stage,
    )
    url_driven_artifact_paths = {
        "collection_summary": collection_stage["artifact"]["path"],
        "extracted_evidence": extraction_stage["artifact"]["path"],
    }
    return run_evidence_preparation_stage(
        context,
        state,
        extraction_stage=extraction_stage,
        url_driven_result=url_driven_result,
        url_driven_artifact_paths=url_driven_artifact_paths,
    )


def run_bridge_analysis(
    context: RunContext,
    state: StateManager,
    web_stage: dict[str, Any],
) -> dict[str, Any]:
    state.set_phase("Bridge Analysis")
    bridge_result = analyze_bridge(
        evidence_items=web_stage["findings"],
        target=context.target,
        scenario_hint=context.scenario,
    )
    selected_bridge = bridge_result.get("selected_bridge")
    if selected_bridge and context.binary_path:
        selected_bridge["suggested_target"] = context.binary_path
        for candidate in bridge_result.get("candidates", []):
            if candidate["bridge_type"] == selected_bridge["bridge_type"]:
                candidate["suggested_target"] = context.binary_path
    state.set_bridge_result(bridge_result)

    artifact = save_artifact("bridge_analysis.json", bridge_result, str(context.artifact_dir))

    if selected_bridge:
        state.add_hypothesis(
            hypothesis=selected_bridge["reasoning"],
            supported_by=", ".join(selected_bridge["supported_by"]),
            confidence=selected_bridge["confidence"],
        )
        state.add_action(
            action="Evaluated structured Web evidence against explicit bridge rules.",
            result=(
                f"Selected bridge `{selected_bridge['bridge_type']}` with "
                f"{selected_bridge['confidence']} confidence."
            ),
            artifacts=artifact["path"],
        )
        state.set_next_steps(selected_bridge["next_steps"])
        state.set_confidence(
            overall_confidence=selected_bridge["confidence"],
            biggest_uncertainty="The bridge is evidence-backed, but the workflow still needs richer live artifacts before claiming a fully validated chain.",
        )
    else:
        state.add_failed_attempt(
            attempt="Attempted evidence-driven bridge analysis.",
            failure_signal=bridge_result["reason"],
            lesson="Collect stronger bridge-relevant Web findings before continuing into native triage.",
        )
        state.add_action(
            action="Evaluated structured Web evidence against explicit bridge rules.",
            result="No bridge candidate met the confidence threshold for handoff to Pwn triage.",
            artifacts=artifact["path"],
        )
        state.set_next_steps(bridge_result["recommended_next_evidence"])
        state.set_confidence(
            overall_confidence="low",
            biggest_uncertainty="No bridge rule currently has enough supporting evidence to justify a Pwn handoff.",
        )

    state.add_artifact(
        artifact="Bridge analysis summary",
        path=artifact["path"],
        why_it_matters="Captures bridge candidates, evidence references, confidence, and fail-closed reasoning.",
    )
    contract = BridgeStageOutput(
        bridge_result=bridge_result,
        artifact_path=artifact["path"],
    ).to_dict()
    return {"bridge_result": bridge_result, "artifact": artifact, "contract": contract}


def run_pwn_triage(
    context: RunContext,
    state: StateManager,
    bridge_stage: dict[str, Any],
) -> dict[str, Any]:
    state.set_phase("Pwn Triage")
    selected_bridge = bridge_stage["bridge_result"]["selected_bridge"]
    suggested_target = selected_bridge["suggested_target"]
    triage_result = collect_target_profile(suggested_target)
    triage_result.update(
        {
            "scenario": context.scenario,
            "target": context.target,
            "selected_bridge": selected_bridge["bridge_type"],
        }
    )
    state.set_triage_result(triage_result)
    artifact = save_artifact("pwn_triage.json", triage_result, str(context.artifact_dir))

    state.add_evidence(
        evidence=f"Collected a structured downstream target profile for `{suggested_target}`.",
        location=artifact["path"],
        interpretation="This captures the MVP-level native triage summary for the downstream target profile.",
    )
    state.add_hypothesis(
        hypothesis="The downstream object should be treated as a triage candidate until deeper native analysis confirms exploit-relevant behavior.",
        supported_by=artifact["path"],
        confidence="low",
    )
    state.add_action(
        action="Ran downstream target profiling and structured Pwn triage.",
        result="Saved the P0 triage profile, including target kind, metadata, limitations, and recommended next steps.",
        artifacts=artifact["path"],
    )
    state.add_artifact(
        artifact="Pwn triage summary",
        path=artifact["path"],
        why_it_matters="Captures the first structured native-side triage view of the downstream target.",
    )
    state.set_next_steps(
        [
            triage_result["recommended_next_step"],
            "Expand from MVP-level triage into crash, parser, or protocol analysis in the next phase.",
        ]
    )
    state.set_confidence(
        overall_confidence="medium-low",
        biggest_uncertainty="The triage result is still shallow and may describe a placeholder or partially inferred downstream object.",
    )
    contract = PwnStageOutput(
        triage_result=triage_result,
        artifact_path=artifact["path"],
    ).to_dict()
    return {"triage_result": triage_result, "artifact": artifact, "contract": contract}


def run_finish(
    context: RunContext,
    state: StateManager,
    web_stage: dict[str, Any],
    bridge_stage: dict[str, Any],
    pwn_stage: dict[str, Any] | None,
) -> dict[str, Any]:
    state.set_phase("Finish / Report")
    report_path = context.artifact_dir / "final_report.md"
    bridge_selected = bridge_stage["bridge_result"]["status"] == "bridge_selected"
    artifact_refs = {
        "web_recon": web_stage["artifact"]["path"],
        "bridge_analysis": bridge_stage["artifact"]["path"],
    }
    artifact_refs.update(web_stage.get("phase2d_artifacts", {}))
    if pwn_stage:
        artifact_refs["pwn_triage"] = pwn_stage["artifact"]["path"]

    report = generate_p0_report(
        target=context.target,
        scenario=context.scenario,
        evidence_summary=web_stage["web_info"],
        bridge_summary=bridge_stage["bridge_result"],
        pwn_summary=pwn_stage["triage_result"] if pwn_stage else None,
        artifact_references=artifact_refs,
        output_path=str(report_path),
    )

    state.add_artifact(
        artifact="Final run report",
        path=report["output_path"],
        why_it_matters="Packages the staged prototype outputs into one reviewable markdown report.",
    )
    state.add_action(
        action="Generated the final run report and summary.",
        result="The run now has a readable end-state with state, artifacts, and a consolidated report.",
        artifacts=report["output_path"],
    )
    state.set_next_steps(
        (
            [
                "Replace prototype-seeded Web findings with live collected evidence from a real demo target.",
                "Extend the native triage step with crash or protocol analysis artifacts.",
            ]
            if bridge_selected
            else [
                "Collect stronger bridge-relevant Web evidence before retrying native triage.",
                "Keep the workflow fail-closed until a downstream target is justified.",
            ]
        )
    )
    state.set_confidence(
        overall_confidence="medium" if bridge_selected else "low",
        biggest_uncertainty=(
            "The current run demonstrates evidence-driven orchestration, but not a confirmed live exploit chain."
            if bridge_selected
            else "The run stopped before native triage because the bridge evidence was not strong enough."
        ),
    )

    summary = {
        "target": context.target,
        "scenario": context.scenario,
        "bridge_status": bridge_stage["bridge_result"]["status"],
        "strict_fail_closed": context.strict_fail_closed,
        "run_dir": str(context.run_dir),
        "state_path": str(context.state_path),
        "state_json_path": str(context.state_json_path),
        "artifacts": {
            "web_recon": web_stage["artifact"]["path"],
            "bridge_analysis": bridge_stage["artifact"]["path"],
            "final_report": report["output_path"],
        },
    }
    summary["artifacts"].update(web_stage.get("phase2d_artifacts", {}))
    if pwn_stage:
        summary["artifacts"]["pwn_triage"] = pwn_stage["artifact"]["path"]
    summary_path = context.run_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    contract = ReportStageOutput(
        report=report,
        summary=summary,
        summary_path=str(summary_path),
    ).to_dict()
    return {
        "report": report,
        "summary": summary,
        "summary_path": str(summary_path),
        "contract": contract,
    }


def print_summary(summary: dict[str, Any], summary_path: str) -> None:
    print("Web-Pwn prototype run complete.")
    print(f"Target: {summary['target']}")
    print(f"Scenario: {summary['scenario']}")
    print(f"Bridge status: {summary['bridge_status']}")
    print(f"Strict fail-closed: {summary['strict_fail_closed']}")
    print(f"Run directory: {summary['run_dir']}")
    print(f"State file: {summary['state_path']}")
    print(f"State JSON: {summary['state_json_path']}")
    print("Artifacts:")
    for name, path in summary["artifacts"].items():
        print(f"  - {name}: {path}")
    print(f"Summary JSON: {summary_path}")


def main() -> int:
    args = parse_args()
    context = build_run_context(args)
    state = StateManager(
        state_path=context.state_path,
        template_path=REPO_ROOT / "templates" / "state.md",
        state_json_path=context.state_json_path,
    )
    state.create_state(
        target=context.target,
        scenario=context.scenario,
        authorization_scope="Authorized CTF / lab / demo scope required.",
        environment_notes="Prototype run generated by the minimal orchestrator.",
    )

    web_stage = run_web_recon(context, state)
    bridge_stage = run_bridge_analysis(context, state, web_stage)
    pwn_stage = None
    if bridge_stage["bridge_result"]["status"] == "bridge_selected":
        pwn_stage = run_pwn_triage(context, state, bridge_stage)
    else:
        state.set_triage_result(None)
    finish_stage = run_finish(context, state, web_stage, bridge_stage, pwn_stage)
    print_summary(finish_stage["summary"], finish_stage["summary_path"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
