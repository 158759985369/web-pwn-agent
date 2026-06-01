"""Simple report assembly helpers for the phase-1 prototype."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def generate_report(
    title: str,
    summary: str,
    sections: dict[str, str],
    output_path: str = "artifacts/generated_report.md",
) -> dict[str, Any]:
    """Generate a small markdown report from named sections.

    TODO:
    - merge with writeup and vulnerability-report templates;
    - ingest `state.md` automatically;
    - attach artifact tables and experiment logs.
    """

    lines = [f"# {title}", "", "## Summary", "", summary.strip(), ""]
    for section_name, body in sections.items():
        lines.extend([f"## {section_name}", "", body.strip(), ""])

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")

    return {
        "title": title,
        "output_path": str(path),
        "section_count": len(sections),
    }


def generate_p0_report(
    target: str,
    scenario: str,
    evidence_summary: dict[str, Any],
    bridge_summary: dict[str, Any],
    pwn_summary: dict[str, Any] | None,
    artifact_references: dict[str, str],
    output_path: str,
) -> dict[str, Any]:
    """Generate the structured MVP P0 report."""

    bridge_status = bridge_summary.get("status", "unknown")
    selected_bridge = bridge_summary.get("selected_bridge")
    unresolved_gaps = bridge_summary.get("recommended_next_evidence", [])
    if selected_bridge:
        unresolved_gaps = []
    if pwn_summary:
        unresolved_gaps = unresolved_gaps + pwn_summary.get("limitations", [])

    sections = {
        "Run Context": "\n".join(
            [
                f"- Target: `{target}`",
                f"- Scenario: `{scenario}`",
                f"- Bridge status: `{bridge_status}`",
            ]
        ),
        "Evidence Summary": json.dumps(evidence_summary, indent=2),
        "Bridge Analysis": json.dumps(bridge_summary, indent=2),
        "Pwn Triage": json.dumps(pwn_summary, indent=2)
        if pwn_summary
        else "No downstream triage was executed because the workflow failed closed before Pwn handoff.",
        "Confidence And Gaps": "\n".join(
            [
                f"- Selected bridge: `{selected_bridge['bridge_type']}`"
                if selected_bridge
                else "- Selected bridge: none",
                f"- Bridge confidence: `{selected_bridge['confidence']}`"
                if selected_bridge
                else "- Bridge confidence: `low`",
                "- Unresolved gaps:",
                *(f"  - {item}" for item in (unresolved_gaps or ["No additional unresolved gaps recorded."])),
            ]
        ),
        "Artifacts": "\n".join([f"- `{name}`: `{path}`" for name, path in artifact_references.items()]),
    }

    summary = (
        "This MVP P0 report captures evidence preparation, normalized bridge analysis, "
        "fail-closed workflow behavior, and downstream triage output when justified."
    )
    return generate_report(
        title=f"MVP P0 Run Report: {scenario}",
        summary=summary,
        sections=sections,
        output_path=output_path,
    )


if __name__ == "__main__":
    demo_report = generate_report(
        title="Demo Web-Pwn Prototype Report",
        summary="This placeholder output shows how a later orchestrator could materialize a markdown report.",
        sections={
            "Web Findings": "TODO: insert validated Web evidence.",
            "Bridge Analysis": "TODO: explain how the Web finding reaches a native target.",
            "Verification": "TODO: record reproducibility and confidence.",
        },
    )
    print(json.dumps(demo_report, indent=2))
