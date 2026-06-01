"""Stable stage output contracts for the Web-Pwn runtime."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class StrategyStageOutput:
    target: str
    selected_profile: str
    reason: str
    requested_routes: list[str]
    collection_mode: str
    collection_target: str
    collector_profile: str | dict[str, Any]
    status: str
    notes: list[str] = field(default_factory=list)
    error: str = ""

    def to_dict(self) -> dict[str, Any]:
        return _drop_empty_optional(asdict(self))


@dataclass(frozen=True)
class CollectionStageOutput:
    target: str
    profile: str
    status: str
    requests_made: int
    raw_artifacts: list[dict[str, Any]]
    notes: list[str] = field(default_factory=list)
    error: str = ""
    artifact_path: str = ""

    def to_dict(self) -> dict[str, Any]:
        return _drop_empty_optional(asdict(self))


@dataclass(frozen=True)
class ExtractionStageOutput:
    target: str
    scenario_hint: str
    findings: list[dict[str, Any]]
    status: str
    error: str = ""
    artifact_path: str = ""

    def to_dict(self) -> dict[str, Any]:
        return _drop_empty_optional(asdict(self))


@dataclass(frozen=True)
class EvidencePreparationStageOutput:
    target: str
    scenario_hint: str
    findings: list[dict[str, Any]]
    findings_source: str
    evidence_ids: list[str]
    web_recon_artifact_path: str
    phase_artifact_paths: dict[str, str] = field(default_factory=dict)
    web_info: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class BridgeStageOutput:
    bridge_result: dict[str, Any]
    artifact_path: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class PwnStageOutput:
    triage_result: dict[str, Any]
    artifact_path: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ReportStageOutput:
    report: dict[str, Any]
    summary: dict[str, Any]
    summary_path: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _drop_empty_optional(payload: dict[str, Any]) -> dict[str, Any]:
    """Keep required fields stable while omitting unset optional error fields."""

    return {
        key: value
        for key, value in payload.items()
        if not (key == "error" and value == "")
    }
