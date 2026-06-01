# Phase 1 And Phase 2 Handoff

## 1. What This Project Is

`web-pwn-agent` is an evidence-driven **Web-to-Pwn auxiliary analysis workflow** for authorized lab, CTF, and teaching scenarios.

The project does not aim to be a fully autonomous exploit system at this stage.

Its purpose is to make the transition from:

- Web-side observations

to:

- justified downstream native or binary-oriented analysis

structured, explainable, and reproducible.

In other words, the project tries to answer:

> When a Web-side observation exists, does it justify transition into downstream Pwn-side triage?

## 2. What The Architecture Is

At a high level, the current architecture is:

```text
target URL or evidence input
  -> strategy selection
  -> raw Web collection
  -> evidence extraction
  -> evidence normalization
  -> bridge analysis
  -> optional Pwn triage
  -> final report
  -> synchronized machine and human state
```

The main functional layers are:

### 2.1 Strategy Layer

Chooses how to begin testing a target URL in a controlled way.

### 2.2 Collection Layer

Executes deterministic HTTP requests and saves raw request/response artifacts.

### 2.3 Evidence Extraction Layer

Transforms raw Web artifacts into structured findings.

### 2.4 Evidence Normalization Layer

Normalizes findings into the project’s stable internal evidence schema.

### 2.5 Bridge Analysis Layer

Determines whether the evidence justifies transition from Web-side analysis into Pwn-side analysis.

### 2.6 Pwn Triage Layer

Produces a structured profile of the downstream target when bridge analysis succeeds.

### 2.7 State And Reporting Layer

Maintains:

- `state.json` for machine-readable workflow state
- `state.md` for human-readable workflow record
- `final_report.md` for human-facing result output

## 3. What The Project Is Ultimately Trying To Become

The long-term target is:

> Give the system a website URL, let it begin testing in a controlled way, convert collected materials into evidence, decide whether a Web-to-Pwn bridge exists, and continue the analysis only when justified.

The final intended behavior is not merely:

- “accept structured evidence and analyze it”

but instead:

- “start from a target URL and progressively build the evidence needed for the existing workflow”

Long term, the architecture is expected to evolve toward:

- stronger URL-driven testing
- clearer agent-ready stage decomposition
- later lightweight multi-role agent execution

## 4. What Has Already Been Completed

### 4.1 MVP Core

The project already supports:

- evidence loading
- evidence normalization
- evidence-driven bridge analysis
- structured Pwn triage
- fail-closed behavior
- final reporting

### 4.2 Minimal Demo

The repository already contains a working minimal upload-to-parser demo under:

- `examples/demo_upload_to_native_parser/`

This demo validates:

- bridge-selected success path
- no-confident-bridge weak path
- final state and artifact output

### 4.3 Phase 1

Phase 1 is complete.

The project now maintains both:

- `state.md`
- `state.json`

This means the workflow now has:

- a human-readable process record
- a machine-readable state source

### 4.4 Phase 2

Phase 2 is now complete.

This includes:

#### Phase 2A

- URL-driven raw Web collection
- deterministic collection profiles
- raw request/response artifact persistence

#### Phase 2B

- extraction of structured evidence from raw artifacts
- compatibility with the current evidence schema

#### Phase 2C

- URL-driven test strategy selection
- deterministic profile selection logic

#### Phase 2D

- integration of strategy, collection, and extraction into the main workflow path

At this point, the system has moved from:

```text
give it structured evidence
```

to:

```text
give it a target URL and let it begin testing in a controlled way
```

## 5. Important Current Components

Current major modules include:

- `main.py`
- `tools/web_strategy.py`
- `tools/web_collector.py`
- `tools/evidence_extractor.py`
- `tools/evidence_loader.py`
- `tools/evidence_normalizer.py`
- `tools/bridge_analyzer.py`
- `tools/pwn_tools.py`
- `tools/report_generator.py`
- `tools/state_manager.py`

## 6. Important Current Development Rule

Do **not** assume earlier phases are unfinished.

Phase 1 and Phase 2 should be treated as the baseline.

Also note:

> Some older run directories may have been created before newer state or workflow features existed, so historical run artifacts are not always the best capability reference.

Use:

- current code
- current tests
- newly generated runs

as the primary reference.

## 7. What The Next Development Window Should Work On

The next development window should focus on **Phase 3**.

Phase 3 should turn the current working workflow into a more formal **agent-ready runtime core** by:

- defining stage contracts
- making stage boundaries explicit
- refactoring orchestration into stage runners
- clarifying state and artifact ownership per stage

This should happen without redesigning:

- bridge rules
- Pwn triage logic
- state layer fundamentals

## 8. Handoff Instruction To The Next Window

The next development window should assume:

1. Phase 1 is already done.
2. Phase 2 is already done.
3. The current task is **Phase 3**.

The next window should not:

- redo state layer work
- redo URL collection work
- redo extraction logic
- redesign bridge analysis
- redesign Pwn triage

The next window should instead focus on:

> turning the current workflow into a contract-driven, stage-based, agent-ready runtime core

## 9. Summary

At the current point in development, the project already has:

- a functioning evidence-driven workflow
- URL-driven test initiation
- structured state
- a working demo

The next step is not to add more raw capability first.

The next step is to make the workflow structure itself cleaner and more agent-ready.
