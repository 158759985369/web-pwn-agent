"""State file management helpers for the Web-Pwn workflow prototype."""

from __future__ import annotations

import json
import re
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


class StateManager:
    """Manage synchronized JSON and markdown run state artifacts."""

    REQUIRED_TOP_LEVEL_FIELDS = (
        "target",
        "scenario",
        "authorization_scope",
        "environment_notes",
        "current_phase",
        "last_updated",
        "evidence",
        "hypotheses",
        "actions",
        "failed_attempts",
        "artifacts",
        "bridge_result",
        "triage_result",
        "open_questions",
        "next_steps",
        "confidence",
    )

    def __init__(
        self,
        state_path: str | Path,
        template_path: str | Path,
        state_json_path: str | Path | None = None,
    ) -> None:
        self.state_path = Path(state_path)
        self.template_path = Path(template_path)
        self.state_json_path = (
            Path(state_json_path) if state_json_path else self.state_path.with_suffix(".json")
        )
        self.state_data: dict[str, Any] = {}

    def create_state(
        self,
        target: str,
        scenario: str,
        authorization_scope: str,
        environment_notes: str,
    ) -> Path:
        """Create synchronized markdown and JSON state files."""

        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_json_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_data = self._build_initial_state(
            target=target,
            scenario=scenario,
            authorization_scope=authorization_scope,
            environment_notes=environment_notes,
        )
        self._persist_state(refresh_timestamp=False)
        return self.state_path

    def load_json_state(self) -> dict[str, Any]:
        """Load the persisted JSON state."""

        payload = self._normalize_state(json.loads(self.state_json_path.read_text(encoding="utf-8")))
        self.state_data = payload
        self._persist_state(refresh_timestamp=False)
        return deepcopy(payload)

    def save_json_state(self, state: dict[str, Any]) -> None:
        """Replace the in-memory state and persist synchronized outputs."""

        self.state_data = self._normalize_state(deepcopy(state))
        self._persist_state()

    def set_phase(self, phase: str) -> None:
        """Update the current phase and timestamp."""

        self._require_string("current_phase", phase)
        self.state_data["current_phase"] = phase
        self._persist_state()

    def add_evidence(self, evidence: str, location: str, interpretation: str) -> str:
        self._require_string("evidence", evidence)
        self._require_string("location", location)
        self._require_string("interpretation", interpretation)
        evidence_id = self._next_id_for_collection("E", "evidence")
        self.state_data["evidence"].append(
            {
                "id": evidence_id,
                "evidence": evidence,
                "location": location,
                "interpretation": interpretation,
            }
        )
        self._persist_state()
        return evidence_id

    def add_hypothesis(self, hypothesis: str, supported_by: str, confidence: str) -> str:
        self._require_string("hypothesis", hypothesis)
        self._require_string("supported_by", supported_by)
        self._require_string("confidence", confidence)
        hypothesis_id = self._next_id_for_collection("H", "hypotheses")
        self.state_data["hypotheses"].append(
            {
                "id": hypothesis_id,
                "hypothesis": hypothesis,
                "supported_by": supported_by,
                "confidence": confidence,
            }
        )
        self._persist_state()
        return hypothesis_id

    def add_action(self, action: str, result: str, artifacts: str) -> str:
        self._require_string("action", action)
        self._require_string("result", result)
        self._require_string("artifacts", artifacts)
        action_id = self._next_id_for_collection("A", "actions")
        self.state_data["actions"].append(
            {
                "id": action_id,
                "action": action,
                "result": result,
                "artifacts": artifacts,
            }
        )
        self._persist_state()
        return action_id

    def add_failed_attempt(self, attempt: str, failure_signal: str, lesson: str) -> str:
        self._require_string("attempt", attempt)
        self._require_string("failure_signal", failure_signal)
        self._require_string("lesson", lesson)
        failure_id = self._next_id_for_collection("F", "failed_attempts")
        self.state_data["failed_attempts"].append(
            {
                "id": failure_id,
                "attempt": attempt,
                "failure_signal": failure_signal,
                "lesson": lesson,
            }
        )
        self._persist_state()
        return failure_id

    def add_artifact(self, artifact: str, path: str, why_it_matters: str) -> str:
        self._require_string("artifact", artifact)
        self._require_string("path", path)
        self._require_string("why_it_matters", why_it_matters)
        artifact_id = self._next_id_for_collection("AR", "artifacts")
        self.state_data["artifacts"].append(
            {
                "id": artifact_id,
                "artifact": artifact,
                "path": path,
                "why_it_matters": why_it_matters,
            }
        )
        self._persist_state()
        return artifact_id

    def set_next_steps(self, steps: Iterable[str]) -> None:
        step_items = list(steps)
        self._validate_structured_list_items(step_items, "next_steps", "step")
        self.state_data["next_steps"] = self._normalize_list_update(
            existing_items=self.state_data.get("next_steps", []),
            new_items=step_items,
            prefix="NS",
            value_key="step",
        )
        self._persist_state()

    def set_open_questions(self, questions: Iterable[str]) -> None:
        question_items = list(questions)
        self._validate_structured_list_items(question_items, "open_questions", "question")
        self.state_data["open_questions"] = self._normalize_list_update(
            existing_items=self.state_data.get("open_questions", []),
            new_items=question_items,
            prefix="OQ",
            value_key="question",
        )
        self._persist_state()

    def set_confidence(self, overall_confidence: str, biggest_uncertainty: str) -> None:
        self._require_string("overall_confidence", overall_confidence)
        self._require_string("biggest_uncertainty", biggest_uncertainty)
        self.state_data["confidence"] = {
            "overall": overall_confidence,
            "biggest_uncertainty": biggest_uncertainty,
        }
        self._persist_state()

    def set_bridge_result(self, result: dict[str, Any]) -> None:
        if not isinstance(result, dict):
            raise ValueError("State field `bridge_result` must be an object.")
        self._validate_result_object("bridge_result", result)
        self.state_data["bridge_result"] = deepcopy(result)
        self._persist_state()

    def set_triage_result(self, result: dict[str, Any] | None) -> None:
        if result is not None:
            if not isinstance(result, dict):
                raise ValueError("State field `triage_result` must be an object or null.")
            self._validate_result_object("triage_result", result)
        self.state_data["triage_result"] = deepcopy(result)
        self._persist_state()

    def _build_initial_state(
        self,
        target: str,
        scenario: str,
        authorization_scope: str,
        environment_notes: str,
    ) -> dict[str, Any]:
        timestamp = self._timestamp()
        return {
            "target": target,
            "scenario": scenario,
            "authorization_scope": authorization_scope,
            "environment_notes": environment_notes,
            "current_phase": "Initialization",
            "last_updated": timestamp,
            "evidence": [],
            "hypotheses": [],
            "actions": [],
            "failed_attempts": [],
            "artifacts": [],
            "bridge_result": None,
            "triage_result": None,
            "open_questions": [
                {
                    "id": "OQ-001",
                    "question": "No open questions recorded yet.",
                }
            ],
            "next_steps": [
                {
                    "id": "NS-001",
                    "step": "Start Web recon and save the first baseline artifact.",
                }
            ],
            "confidence": {
                "overall": "low",
                "biggest_uncertainty": "No stage-specific evidence has been collected yet.",
            },
        }

    def _persist_state(self, refresh_timestamp: bool = True) -> None:
        if refresh_timestamp:
            self.state_data["last_updated"] = self._timestamp()
        self.state_json_path.write_text(
            json.dumps(self.state_data, indent=2),
            encoding="utf-8",
        )
        self.state_path.write_text(self._render_markdown(), encoding="utf-8")

    def _render_markdown(self) -> str:
        lines = self.template_path.read_text(encoding="utf-8").splitlines()
        self._replace_line_in_lines(lines, "- name:", f"- name: {self.state_data['scenario']}")
        self._replace_line_in_lines(lines, "- entrypoint:", f"- entrypoint: {self.state_data['target']}")
        self._replace_line_in_lines(
            lines,
            "- scenario type:",
            f"- scenario type: {self.state_data['scenario']}",
        )
        self._replace_line_in_lines(
            lines,
            "- authorization confirmed by:",
            f"- authorization confirmed by: {self.state_data['authorization_scope']}",
        )
        self._replace_line_in_lines(
            lines,
            "- environment notes:",
            f"- environment notes: {self.state_data['environment_notes']}",
        )
        self._replace_line_in_lines(
            lines,
            "- phase:",
            f"- phase: {self.state_data['current_phase']}",
        )
        self._replace_line_in_lines(
            lines,
            "- last updated:",
            f"- last updated: {self.state_data['last_updated']}",
        )
        self._replace_line_in_lines(
            lines,
            "- overall confidence:",
            f"- overall confidence: {self.state_data['confidence']['overall']}",
        )
        self._replace_line_in_lines(
            lines,
            "- biggest uncertainty:",
            f"- biggest uncertainty: {self.state_data['confidence']['biggest_uncertainty']}",
        )
        self._replace_table_section(
            lines,
            "## Evidence Collected",
            self.state_data["evidence"],
            ("id", "evidence", "location", "interpretation"),
        )
        self._replace_table_section(
            lines,
            "## Hypotheses",
            self.state_data["hypotheses"],
            ("id", "hypothesis", "supported_by", "confidence"),
        )
        self._replace_table_section(
            lines,
            "## Actions Taken",
            self.state_data["actions"],
            ("id", "action", "result", "artifacts"),
        )
        self._replace_table_section(
            lines,
            "## Failed Attempts",
            self.state_data["failed_attempts"],
            ("id", "attempt", "failure_signal", "lesson"),
        )
        self._replace_table_section(
            lines,
            "## Artifacts",
            self.state_data["artifacts"],
            ("id", "artifact", "path", "why_it_matters"),
        )
        self._replace_list_section(
            lines,
            "## Open Questions",
            self.state_data["open_questions"],
            "question",
        )
        self._replace_list_section(
            lines,
            "## Next Steps",
            self.state_data["next_steps"],
            "step",
        )
        return "\n".join(lines).rstrip() + "\n"

    def _render_table_rows(self, records: list[dict[str, Any]], fields: tuple[str, ...]) -> list[str]:
        if not records:
            return [self._blank_table_row(fields)]
        rows: list[str] = []
        for record in records:
            cells = [self._cell(str(record.get(field, ""))) for field in fields]
            rows.append(f"| {' | '.join(cells)} |")
        return rows

    def _render_list(self, items: list[dict[str, Any]], value_key: str) -> list[str]:
        if not items:
            return []
        return [f"- {item['id']}: {item[value_key]}" for item in items]

    def _blank_table_row(self, fields: tuple[str, ...]) -> str:
        blank_values = [""] * len(fields)
        return f"| {' | '.join(blank_values)} |"

    def _next_id_for_collection(self, prefix: str, key: str) -> str:
        records = self.state_data.get(key, [])
        numbers: list[int] = []
        for record in records:
            record_id = str(record.get("id", ""))
            if record_id.startswith(f"{prefix}-"):
                try:
                    numbers.append(int(record_id.split("-", maxsplit=1)[1]))
                except ValueError:
                    continue
        return f"{prefix}-{max(numbers, default=0) + 1:03d}"

    def _cell(self, value: str) -> str:
        return value.replace("|", "/").replace("\n", " ").strip()

    def _normalize_state(self, state: dict[str, Any]) -> dict[str, Any]:
        self._validate_required_fields(state)
        normalized = deepcopy(state)
        normalized["open_questions"] = self._structured_list(
            normalized.get("open_questions", []),
            "OQ",
            "question",
        )
        normalized["next_steps"] = self._structured_list(
            normalized.get("next_steps", []),
            "NS",
            "step",
        )
        return normalized

    def _validate_required_fields(self, state: dict[str, Any]) -> None:
        for field in self.REQUIRED_TOP_LEVEL_FIELDS:
            if field not in state:
                raise ValueError(f"Missing required state field: {field}")
        self._validate_state_field_types(state)

    def _validate_state_field_types(self, state: dict[str, Any]) -> None:
        string_fields = (
            "target",
            "scenario",
            "authorization_scope",
            "environment_notes",
            "current_phase",
            "last_updated",
        )
        for field in string_fields:
            if not isinstance(state[field], str):
                raise ValueError(f"State field `{field}` must be a string.")
        list_fields = (
            "evidence",
            "hypotheses",
            "actions",
            "failed_attempts",
            "artifacts",
            "open_questions",
            "next_steps",
        )
        for field in list_fields:
            if not isinstance(state[field], list):
                raise ValueError(f"State field `{field}` must be a list.")
        if not isinstance(state["confidence"], dict):
            raise ValueError("State field `confidence` must be an object.")
        for field in ("bridge_result", "triage_result"):
            if state[field] is not None and not isinstance(state[field], dict):
                raise ValueError(f"State field `{field}` must be an object or null.")
            if isinstance(state[field], dict):
                self._validate_result_object(field, state[field])
        self._validate_table_record_lists(state)
        self._validate_structured_list_items(state["open_questions"], "open_questions", "question")
        self._validate_structured_list_items(state["next_steps"], "next_steps", "step")
        self._validate_confidence_shape(state["confidence"])

    def _validate_table_record_lists(self, state: dict[str, Any]) -> None:
        table_fields = {
            "evidence": ("id", "evidence", "location", "interpretation"),
            "hypotheses": ("id", "hypothesis", "supported_by", "confidence"),
            "actions": ("id", "action", "result", "artifacts"),
            "failed_attempts": ("id", "attempt", "failure_signal", "lesson"),
            "artifacts": ("id", "artifact", "path", "why_it_matters"),
        }
        for field, required_keys in table_fields.items():
            if not all(isinstance(item, dict) for item in state[field]):
                raise ValueError(f"State field `{field}` must contain object records.")
            for item in state[field]:
                missing = [key for key in required_keys if key not in item]
                if missing:
                    raise ValueError(
                        f"State field `{field}` contains a record missing required keys: "
                        + ", ".join(missing)
                    )
                non_string = [key for key in required_keys if not isinstance(item[key], str)]
                if non_string:
                    raise ValueError(
                        f"State field `{field}` must use string values for keys: "
                        + ", ".join(non_string)
                    )

    def _validate_confidence_shape(self, confidence: dict[str, Any]) -> None:
        required_keys = ("overall", "biggest_uncertainty")
        missing = [key for key in required_keys if key not in confidence]
        if missing:
            raise ValueError(
                "State field `confidence` must include keys: "
                + ", ".join(missing)
            )
        non_string = [key for key in required_keys if not isinstance(confidence[key], str)]
        if non_string:
            raise ValueError("State field `confidence` values must be strings.")

    def _validate_structured_list_items(
        self,
        items: list[Any],
        field_name: str,
        value_key: str,
    ) -> None:
        for item in items:
            if isinstance(item, dict):
                missing = [key for key in (value_key,) if key not in item]
                if missing:
                    raise ValueError(
                        f"State field `{field_name}` must include key `{missing[0]}` in each dict item."
                    )
                if not isinstance(item[value_key], str):
                    raise ValueError(
                        f"State field `{field_name}` must use a string value for `{value_key}`."
                    )
            elif not isinstance(item, str):
                raise ValueError(
                    f"State field `{field_name}` must contain only strings or dict items."
                )

    def _validate_result_object(self, field_name: str, value: dict[str, Any]) -> None:
        if field_name == "bridge_result":
            required_string_keys = ("status",)
            required_object_or_null = ("selected_bridge",)
            required_list_keys = ()
        else:
            required_string_keys = ("target_kind", "target_path_or_endpoint", "recommended_next_step")
            required_object_or_null = ()
            required_list_keys = ("triage_notes", "limitations")

        missing = [key for key in required_string_keys if key not in value]
        if field_name == "bridge_result":
            missing.extend(key for key in required_object_or_null if key not in value)
        if missing:
            raise ValueError(
                f"State field `{field_name}` must include keys: " + ", ".join(missing)
            )
        for key in required_string_keys:
            if key in value and not isinstance(value[key], str):
                raise ValueError(f"State field `{field_name}` must use string values for key `{key}`.")
        for key in required_object_or_null:
            if key in value and value[key] is not None and not isinstance(value[key], dict):
                raise ValueError(
                    f"State field `{field_name}` must use an object or null for key `{key}`."
                )
        for key in required_list_keys:
            if key in value:
                if not isinstance(value[key], list) or not all(isinstance(item, str) for item in value[key]):
                    raise ValueError(
                        f"State field `{field_name}` must use string lists for key `{key}`."
                    )
        if field_name == "bridge_result" and "candidates" in value:
            if not isinstance(value["candidates"], list) or not all(
                isinstance(item, dict) for item in value["candidates"]
            ):
                raise ValueError("State field `bridge_result` must use an object list for key `candidates`.")
            for candidate in value["candidates"]:
                self._validate_selected_bridge(candidate)
        if field_name == "triage_result":
            for key in ("basic_metadata", "protection_summary"):
                if key in value and not isinstance(value[key], dict):
                    raise ValueError(
                        f"State field `{field_name}` must use an object for key `{key}`."
                    )
        if field_name == "bridge_result" and isinstance(value.get("selected_bridge"), dict):
            self._validate_selected_bridge(value["selected_bridge"])

    def _validate_selected_bridge(self, selected_bridge: dict[str, Any]) -> None:
        required_string_keys = ("bridge_type", "confidence", "reasoning")
        missing = [key for key in required_string_keys if key not in selected_bridge]
        if missing:
            raise ValueError(
                "State field `bridge_result.selected_bridge` must include keys: "
                + ", ".join(missing)
            )
        non_string = [key for key in required_string_keys if not isinstance(selected_bridge[key], str)]
        if non_string:
            raise ValueError(
                "State field `bridge_result.selected_bridge` must use string values for keys: "
                + ", ".join(non_string)
            )
        if "suggested_target" in selected_bridge and not isinstance(selected_bridge["suggested_target"], str):
            raise ValueError(
                "State field `bridge_result.selected_bridge` must use a string value for `suggested_target`."
            )
        for key in ("supported_by", "next_steps"):
            if key in selected_bridge:
                if not isinstance(selected_bridge[key], list) or not all(
                    isinstance(item, str) for item in selected_bridge[key]
                ):
                    raise ValueError(
                        "State field `bridge_result.selected_bridge` must use string lists for keys: "
                        + key
                    )

    def _require_string(self, field_name: str, value: Any) -> None:
        if not isinstance(value, str):
            raise ValueError(f"State field `{field_name}` must be a string.")

    def _structured_list(
        self,
        items: Iterable[dict[str, Any] | str],
        prefix: str,
        value_key: str,
    ) -> list[dict[str, Any]]:
        structured: list[dict[str, Any]] = []
        seen_ids: set[str] = set()
        next_number = 1
        for index, item in enumerate(items, start=1):
            if isinstance(item, dict):
                requested_id = str(item.get("id", "")).strip()
                value = str(item.get(value_key, ""))
                if self._is_valid_structured_id(requested_id, prefix) and requested_id not in seen_ids:
                    item_id = requested_id
                else:
                    item_id = self._allocate_structured_id(prefix, seen_ids, next_number)
            else:
                value = str(item)
                item_id = self._allocate_structured_id(prefix, seen_ids, next_number)
            structured.append({"id": item_id, value_key: value})
            seen_ids.add(item_id)
            next_number = max(next_number, self._id_number(item_id, prefix) + 1)
        return structured

    def _update_structured_list(
        self,
        existing_items: Iterable[dict[str, Any] | str],
        new_items: Iterable[dict[str, Any] | str],
        prefix: str,
        value_key: str,
    ) -> list[dict[str, Any]]:
        existing_structured = self._structured_list(existing_items, prefix, value_key)
        max_existing_number = self._max_id_number(existing_structured, prefix)
        reusable_ids: dict[str, list[str]] = {}
        existing_id_set = {item["id"] for item in existing_structured}
        for item in existing_structured:
            reusable_ids.setdefault(item[value_key], []).append(item["id"])

        updated: list[dict[str, Any]] = []
        next_number = max_existing_number + 1
        seen_updated_ids: set[str] = set()
        for item in new_items:
            if isinstance(item, dict):
                item_id = str(item.get("id", "")).strip()
                value = str(item.get(value_key, ""))
                if (
                    self._is_valid_structured_id(item_id, prefix)
                    and item_id not in seen_updated_ids
                    and item_id in existing_id_set
                ):
                    updated.append({"id": item_id, value_key: value})
                    seen_updated_ids.add(item_id)
                    next_number = max(next_number, self._id_number(item_id, prefix) + 1)
                    continue
            else:
                value = str(item)
                item_id = ""

            reusable = reusable_ids.get(value, [])
            if reusable:
                item_id = reusable.pop(0)
            else:
                item_id = f"{prefix}-{next_number:03d}"
                next_number += 1
            updated.append({"id": item_id, value_key: value})
            seen_updated_ids.add(item_id)
        return updated

    def _normalize_list_update(
        self,
        existing_items: Iterable[dict[str, Any] | str],
        new_items: Iterable[dict[str, Any] | str],
        prefix: str,
        value_key: str,
    ) -> list[dict[str, Any]]:
        return self._update_structured_list(existing_items, new_items, prefix, value_key)

    def _max_id_number(self, items: Iterable[dict[str, Any]], prefix: str) -> int:
        numbers = [self._id_number(str(item.get("id", "")), prefix) for item in items]
        return max(numbers, default=0)

    def _id_number(self, item_id: str, prefix: str) -> int:
        if item_id.startswith(f"{prefix}-"):
            try:
                return int(item_id.split("-", maxsplit=1)[1])
            except ValueError:
                return 0
        return 0

    def _replace_line_in_lines(self, lines: list[str], prefix: str, new_line: str) -> None:
        for index, line in enumerate(lines):
            if line.startswith(prefix):
                lines[index] = new_line
                return
        raise ValueError(f"Could not find line starting with {prefix!r} in state template.")

    def _replace_table_section(
        self,
        lines: list[str],
        heading: str,
        records: list[dict[str, Any]],
        fields: tuple[str, ...],
    ) -> None:
        start = self._find_heading_index(lines, heading)
        header_index, divider_index = self._find_table_header_indexes(lines, start, heading)
        row_end = self._find_table_body_end(lines, divider_index + 1, start)
        rows = self._render_table_rows(records, fields)
        lines[divider_index + 1 : row_end] = rows

    def _replace_list_section(
        self,
        lines: list[str],
        heading: str,
        items: list[dict[str, Any]],
        value_key: str,
    ) -> None:
        start = self._find_heading_index(lines, heading)
        end = self._find_next_heading_index(lines, start)
        prefix = "OQ" if value_key == "question" else "NS"
        list_start, list_end = self._find_list_block(lines, start, end, prefix)
        rendered = self._render_list(items, value_key)
        if list_start is None:
            insert_at = self._find_list_insert_index(lines, start, end, prefix)
            lines[insert_at:insert_at] = rendered + ([""] if rendered else [])
            return
        replacement = rendered if rendered else []
        lines[list_start:list_end] = replacement

    def _find_table_header_indexes(
        self,
        lines: list[str],
        start: int,
        heading: str,
    ) -> tuple[int, int]:
        header_index = None
        divider_index = None
        for index in range(start + 1, len(lines)):
            if lines[index].startswith("## "):
                break
            if lines[index].startswith("|") and header_index is None:
                header_index = index
                continue
            if header_index is not None and lines[index].startswith("|"):
                divider_index = index
                break
        if header_index is None or divider_index is None:
            raise ValueError(f"Could not find table structure for heading {heading!r}.")
        return header_index, divider_index

    def _find_table_body_end(
        self,
        lines: list[str],
        start_index: int,
        heading_start: int,
    ) -> int:
        next_heading = self._find_next_heading_index(lines, heading_start)
        end = start_index
        while end < next_heading and lines[end].startswith("|"):
            end += 1
        return end

    def _find_list_block(
        self,
        lines: list[str],
        start: int,
        end: int,
        prefix: str,
    ) -> tuple[int | None, int | None]:
        list_start = None
        list_end = None
        for index in range(start + 1, end):
            if self._is_managed_list_line(lines[index], prefix):
                if list_start is None:
                    list_start = index
                list_end = index + 1
            elif list_start is not None:
                break
        return list_start, list_end

    def _find_list_insert_index(
        self,
        lines: list[str],
        start: int,
        end: int,
        prefix: str,
    ) -> int:
        for index in range(start + 1, end):
            if self._is_managed_list_line(lines[index], prefix):
                return index
        for index in range(start + 1, end):
            if lines[index].strip() == "":
                return index + 1
        return start + 1

    def _is_valid_structured_id(self, item_id: str, prefix: str) -> bool:
        return bool(re.fullmatch(rf"{re.escape(prefix)}-\d{{3}}", item_id))

    def _allocate_structured_id(self, prefix: str, seen_ids: set[str], start_number: int) -> str:
        number = start_number
        while True:
            candidate = f"{prefix}-{number:03d}"
            if candidate not in seen_ids:
                return candidate
            number += 1

    def _is_managed_list_line(self, line: str, prefix: str) -> bool:
        return bool(re.match(rf"^- {re.escape(prefix)}-\d{{3}}:", line))

    def _find_heading_index(self, lines: list[str], heading: str) -> int:
        for index, line in enumerate(lines):
            if line == heading:
                return index
        raise ValueError(f"Could not find heading {heading!r} in state template.")

    def _find_next_heading_index(self, lines: list[str], start_index: int) -> int:
        for index in range(start_index + 1, len(lines)):
            if lines[index].startswith("## "):
                return index
        return len(lines)

    def _timestamp(self) -> str:
        return datetime.now(timezone.utc).isoformat()
