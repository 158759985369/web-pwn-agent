# Web-Pwn Agent Handoff Document

## Project Summary

`web-pwn-agent` is an authorized security-analysis workflow prototype.

Its core idea is:

- observe a Web target
- preserve evidence and raw materials
- decide whether that Web result justifies downstream Pwn triage
- keep every step explainable and artifact-backed

The project is not a fully autonomous exploit platform.
It is a workflow kernel for authorized CTF, lab, and sandbox use.

## What Has Been Implemented

### Phase 1: Agent-Ready State Layer

Phase 1 is complete.

Implemented:

- `state.json` as the machine-readable source of truth
- `state.md` as the human-readable view
- synchronized updates between JSON and Markdown
- runtime mutator validation in `StateManager`
- fail-closed schema checks for:
  - top-level fields
  - list sections
  - table records
  - `confidence`
  - `bridge_result`
  - `triage_result`
- preservation of existing IDs for structured list updates
- normalization of legacy list shapes
- deterministic markdown rendering from template

Key files:

- [tools/state_manager.py](/C:/Users/sliverhand/Desktop/web-pwn-agent/tools/state_manager.py)
- [main.py](/C:/Users/sliverhand/Desktop/web-pwn-agent/main.py)
- [tests/test_state_manager.py](/C:/Users/sliverhand/Desktop/web-pwn-agent/tests/test_state_manager.py)
- [tests/test_phase1_state_integration.py](/C:/Users/sliverhand/Desktop/web-pwn-agent/tests/test_phase1_state_integration.py)

### Phase 2A: URL-Driven Raw Web Collection

Phase 2A is complete.

Implemented:

- new collector module: `web_collector.py`
- deterministic collection profiles:
  - `basic_http`
  - `upload_demo`
- optional `include_health` for `basic_http`
- raw request/response artifact persistence
- collection summaries with absolute artifact paths
- explicit failure summaries
- raw response preservation for:
  - JSON
  - plain text
  - non-UTF-8 bytes via base64
- failure-time partial artifact retention

Key files:

- [tools/web_collector.py](/C:/Users/sliverhand/Desktop/web-pwn-agent/tools/web_collector.py)
- [tests/test_web_collector.py](/C:/Users/sliverhand/Desktop/web-pwn-agent/tests/test_web_collector.py)
- [README.md](/C:/Users/sliverhand/Desktop/web-pwn-agent/README.md)

## Current Behavior

The current workflow now supports two distinct front doors:

1. Phase 1 workflow execution with structured state tracking
2. Phase 2A raw URL collection without evidence extraction

Current boundaries:

- raw collection is not yet evidence
- evidence extraction is not yet implemented
- bridge analysis remains evidence-driven
- Pwn triage remains a structured profile step

## Verification Status

Current verified state:

- 44 tests passing
- `python -m compileall tools main.py` passing

## What This Project Is Now Good At

- preserving workflow state in a machine-readable format
- collecting raw HTTP response materials from a URL
- keeping artifacts deterministic and reproducible
- failing closed when inputs or collection behavior are invalid

## What It Still Does Not Do

- evidence extraction from raw materials
- browser automation
- dynamic crawling
- fuzzing/scanner behavior
- major orchestrator refactoring
- multi-agent execution

## Next Window Starting Point

The next logical phase is **Phase 2B**:

- consume Phase 2A raw artifacts
- extract structured evidence
- keep collection and interpretation separate
- preserve the current fail-closed workflow boundary

## Short Version For The Next Agent

This repo is a Web-to-Pwn workflow prototype. Phase 1 and Phase 2A are done. The code now has:

- synchronized `state.json` / `state.md`
- deterministic raw URL collection
- upload demo collection
- stable artifacts and summaries
- passing tests

Start Phase 2B from the raw artifacts produced by `tools/web_collector.py`, and do not redesign the bridge logic yet.
