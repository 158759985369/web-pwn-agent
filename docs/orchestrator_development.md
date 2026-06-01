# Minimal Orchestrator and State Management Development Document

## 1. Purpose

This document guides the next implementation step for the `web-pwn-agent` prototype.

The goal is to add two practical capabilities on top of the existing repository skeleton:

1. a minimal runnable orchestrator entrypoint in `main.py`
2. a programmatic state manager in `tools/state_manager.py`

This document is intentionally implementation-oriented. It should be detailed enough that a developer can read it and directly start building the next prototype layer without inventing a new architecture.

The target result is a small workflow runner that can:

- accept a target and scenario type;
- create a run directory automatically;
- generate a working `state.md` from the template;
- move through a simplified `Web -> Pwn` flow;
- call the existing tool stubs;
- save stage outputs as artifacts;
- write evidence, actions, hypotheses, and outputs back into `state.md`;
- produce a short final summary suitable for demo and review.

## 2. Background

The repository already contains the phase-1 project skeleton:

- project-wide rules in `AGENTS.md`
- workflow playbooks in `workflows/`
- Codex-facing phase guidance in `skills/`
- reporting and process templates in `templates/`
- lightweight tool stubs in `tools/`

That foundation is readable, but it is still mostly static.

A reviewer can understand what the project is trying to do, but cannot yet run a single command and watch the workflow progress from input to state updates to saved outputs.

The next step is therefore not a full orchestrator. It is a minimal orchestration layer that turns the repository from a workflow draft into a demo-capable prototype.

## 3. Scope Of This Development Step

This stage includes exactly two high-priority tasks.

### 3.1 Task One: Minimal Orchestrator Entry In `main.py`

`main.py` should:

- read a target and scenario type;
- create a run directory;
- create a working `state.md` from `templates/state.md`;
- execute a simplified staged flow;
- call the existing modules under `tools/`;
- save structured outputs as artifacts;
- update `state.md` after each stage;
- print a concise terminal summary at the end.

### 3.2 Task Two: Programmatic State Manager In `tools/state_manager.py`

`state_manager.py` should turn `state.md` from a static template into an object that the program can maintain.

It should support:

- creating a new state file;
- updating the current phase;
- appending evidence;
- appending hypotheses;
- appending actions;
- recording failed attempts;
- recording artifact paths;
- updating next steps;
- updating confidence.

## 4. Design Principles

### 4.1 Prototype First

The goal is to make the workflow runnable and inspectable, not to introduce a heavy orchestration framework.

### 4.2 State-Centric Execution

`state.md` remains the primary process artifact.

The new code should not bypass it. It should automate its maintenance.

### 4.3 Readability Over Cleverness

The implementation should stay small and obvious:

- simple file layout;
- simple data structures;
- predictable naming;
- explicit stage functions.

### 4.4 Reuse Existing Stubs

Prefer adapting and reusing the current tool layer:

- `tools/web_tools.py`
- `tools/pwn_tools.py`
- `tools/artifact_manager.py`
- `tools/report_generator.py`

### 4.5 Demo-Friendly Output

The result should be easy to show during review, acceptance, or defense:

- each run has its own directory;
- state is easy to open and read;
- artifacts are named clearly;
- final terminal output is short and useful.

## 5. In Scope / Out Of Scope

### 5.1 In Scope

- add `main.py`
- add `tools/state_manager.py`
- create per-run directories under `runs/`
- generate working `state.md` files
- save JSON stage artifacts
- update state automatically across stages
- make small compatibility changes to existing tools if needed
- update README usage instructions

### 5.2 Out Of Scope

Do not implement the following in this stage:

- multi-agent orchestration
- parallel execution
- autonomous exploit generation
- complex config systems
- databases or artifact indexing services
- full markdown AST editing
- rule engines
- UI panels or dashboards

## 6. Target CLI Interface

The initial command-line interface should stay small and explicit.

Recommended baseline:

```powershell
python main.py --target http://demo.lab.local --scenario upload_to_native_parser
```

Recommended extended form:

```powershell
python main.py ^
  --target http://demo.lab.local ^
  --scenario upload_to_native_parser ^
  --binary-path .\samples\parser.bin ^
  --run-name demo-run
```

### 6.1 Required Arguments

- `--target`
  The target URL or entry identifier.
- `--scenario`
  The prototype scenario type.

### 6.2 Optional Arguments

- `--binary-path`
  Optional path for the Pwn triage phase.
- `--run-name`
  Human-friendly run label.
- `--output-dir`
  Optional root directory for runs.

## 7. Run Directory Layout

Each execution should create an isolated run directory.

Recommended layout:

```text
runs/
└── 20260518-210000-upload_to_native_parser/
    ├── state.md
    ├── summary.json
    └── artifacts/
        ├── web_recon.json
        ├── bridge_analysis.json
        ├── pwn_triage.json
        └── final_report.md
```

### Why This Layout

- It does not modify template files.
- It keeps runs isolated.
- It makes demos easier.
- It leaves room for future benchmarking and replay.

## 8. Minimal Stage Model

The repository-wide workflow defines seven stages, but this implementation should begin with a smaller execution model that is easier to build and demo.

Recommended runtime stages:

1. Initialization
2. Web Recon
3. Bridge Analysis
4. Pwn Triage
5. Finish / Report

This still expresses the main workflow story without overcomplicating the first runnable version.

## 9. Stage Behavior

### 9.1 Initialization

Inputs:

- target
- scenario
- run name

Actions:

- create the run directory
- create the artifact directory
- generate the working `state.md`
- record initial target, environment, and phase

Outputs:

- initialized run context
- writable state file

### 9.2 Web Recon

Tool call:

- `tools.web_tools.collect_web_info`

Actions:

- collect baseline Web-side information
- write a structured result object
- save it as `artifacts/web_recon.json`
- record evidence, action, artifact, and next step in `state.md`

State updates should include:

- current phase
- evidence entry
- action entry
- artifact entry
- next-step note

### 9.3 Bridge Analysis

Inputs:

- scenario
- Web recon result

Actions:

- produce a prototype bridge summary from the scenario type
- save `artifacts/bridge_analysis.json`
- update state with bridge reasoning

This stage should use simple, explicit scenario mapping instead of a heavy reasoning engine.

Example mappings:

- `upload_to_native_parser`
  -> uploaded input likely reaches a native parser
- `web_rce_to_local_pwn`
  -> Web-side execution likely exposes a local binary surface
- `ssrf_to_internal_pwn`
  -> SSRF likely exposes an internal native service

State updates should include:

- current phase
- bridge hypothesis
- supporting evidence
- action entry
- artifact entry
- next-step note

### 9.4 Pwn Triage

Tool calls:

- `tools.pwn_tools.collect_binary_info`
- `tools.pwn_tools.run_checksec`

Actions:

- if `--binary-path` is provided, inspect that binary path
- otherwise generate a placeholder triage result based on the scenario
- save the result as `artifacts/pwn_triage.json`
- update state with binary facts, assumptions, artifacts, and confidence

State updates should include:

- current phase
- binary facts
- hypothesis entry
- action entry
- artifact entry
- confidence update

### 9.5 Finish / Report

Tool call:

- `tools.report_generator.generate_report`

Actions:

- generate a short final report
- save it as `artifacts/final_report.md`
- record the final artifact
- update confidence and next steps
- write a run summary
- print a concise final message to the terminal

## 10. `tools/state_manager.py` Design

### 10.1 File Location

Add:

`tools/state_manager.py`

### 10.2 Recommended Form

Implement a lightweight class:

```python
class StateManager:
    ...
```

### 10.3 Responsibilities

#### `create_state(...)`

Should:

- copy the template
- initialize base fields

Suggested parameters:

- `target`
- `scenario`
- `state_path`
- `authorization_scope`

#### `set_phase(...)`

Should update the `Current Phase` section.

#### `add_evidence(...)`

Should append a row to the `Evidence Collected` table.

Suggested fields:

- `evidence_id`
- `evidence`
- `location`
- `interpretation`

#### `add_hypothesis(...)`

Should append a row to the `Hypotheses` table.

#### `add_action(...)`

Should append a row to the `Actions Taken` table.

#### `add_failed_attempt(...)`

Should append a row to the `Failed Attempts` table.

#### `add_artifact(...)`

Should append a row to the `Artifacts` table.

#### `set_next_steps(...)`

Should update the `Next Steps` section.

#### `set_confidence(...)`

Should update the `Confidence Level` section.

### 10.4 Implementation Strategy

Do not introduce a markdown parsing dependency in this stage.

Recommended approach:

- treat `state.md` as a structured text template;
- locate sections by stable headings;
- append or replace text inside those sections;
- keep the format simple and predictable.

This is sufficient for the current prototype stage and keeps the implementation easy to debug.

### 10.5 ID Generation

`StateManager` should generate monotonically increasing IDs by type:

- Evidence: `E-001`
- Hypothesis: `H-001`
- Action: `A-001`
- Failed Attempt: `F-001`
- Artifact: `AR-001`

The simplest approach is to scan existing lines and assign the next index.

## 11. `main.py` Design

### 11.1 File Location

Add:

`main.py`

### 11.2 Responsibility Boundary

`main.py` should orchestrate stages, not implement deep domain logic.

It should handle:

- argument parsing
- run-context construction
- stage sequencing
- state updates
- artifact persistence
- final summary output

It should not handle:

- deep vulnerability reasoning
- heavy markdown manipulation
- real exploit generation
- broad toolchain integration complexity

### 11.3 Suggested Function Layout

Recommended functions:

#### `parse_args()`

Parse CLI arguments.

#### `build_run_context(args)`

Return a context object containing:

- target
- scenario
- run directory
- artifact directory
- state path
- binary path

#### `run_web_recon(context, state_manager)`

- call `collect_web_info`
- save the artifact
- update state

#### `run_bridge_analysis(context, state_manager, web_info)`

- derive a bridge result from the scenario
- save the artifact
- update state

#### `run_pwn_triage(context, state_manager, bridge_result)`

- call `collect_binary_info`
- call `run_checksec`
- save the artifact
- update state

#### `run_finish(context, state_manager, results)`

- generate the report
- create the final summary
- update the final state

### 11.4 Run Context

Use a dataclass:

```python
@dataclass
class RunContext:
    target: str
    scenario: str
    run_dir: Path
    artifact_dir: Path
    state_path: Path
    binary_path: str | None = None
```

## 12. Data Flow

Recommended high-level data flow:

```text
CLI args
  -> RunContext
  -> StateManager.create_state()
  -> WebRecon result
  -> BridgeAnalysis result
  -> PwnTriage result
  -> Final Report
  -> Summary
```

Each stage should produce:

1. a structured in-memory result for the next stage
2. a saved artifact on disk

## 13. Artifact Definition

In this project, `artifacts` are evidence-oriented or result-oriented files produced during analysis.

They are not just cache outputs. They are traceable analysis products.

Examples:

- a saved JSON result from Web recon
- a bridge-analysis summary
- binary triage output
- protection-check output
- a generated final report

### Why Artifacts Matter

- they support review
- they support demo and defense
- they support reproducibility
- they support future report generation
- they show that conclusions were backed by intermediate outputs

## 14. README Update Requirements

After implementation, update the README to include:

- the `main.py` command
- the run-directory layout
- the fact that `state.md` is generated and updated automatically
- the fact that bridge logic is still scenario-driven in this prototype
- the fact that this is still a workflow-oriented prototype

If a Chinese translation is later requested, add it as a `-zh` companion file rather than making Chinese the default documentation language.

## 15. Acceptance Criteria

The stage is successful if the following conditions are met.

### 15.1 Runnable

The following command should run successfully:

```powershell
python main.py --target http://demo.lab.local --scenario upload_to_native_parser
```

### 15.2 Run Directory Created

The run should create:

- `runs/<timestamp-scenario>/`
- `state.md`
- `artifacts/`

### 15.3 Automatic State Updates

`state.md` should clearly show:

- phase changes
- new evidence entries
- new hypothesis entries
- new action entries
- new artifact entries
- confidence updates
- next-step notes

### 15.4 Saved Artifacts

At minimum, the run should save:

- `web_recon.json`
- `bridge_analysis.json`
- `pwn_triage.json`
- `final_report.md`

### 15.5 Demo Readiness

The terminal output should clearly show:

- target
- scenario
- run directory
- state file location
- major generated artifacts

## 16. Recommended Development Order

Implement in this order:

1. add `tools/state_manager.py`
2. implement template copy and phase update
3. implement evidence, action, and artifact append helpers
4. add `main.py`
5. implement argument parsing and run-directory setup
6. wire in `web_tools.py`
7. implement bridge-analysis mapping
8. wire in `pwn_tools.py`
9. wire in `report_generator.py`
10. update README
11. run one full demo for self-check

## 17. Validation Checklist

Run at least:

```powershell
python -m compileall .
python main.py --target http://demo.lab.local --scenario upload_to_native_parser
```

Then verify manually:

- `runs/` exists
- `state.md` was written successfully
- `artifacts/` contains outputs
- the final report exists
- the output is suitable for a live demo

## 18. Future Extensions

After this stage, the project can naturally grow toward:

- finer-grained state machines
- structured JSON state alongside markdown state
- per-stage agent execution
- evidence-driven bridge inference
- artifact indexing
- replayable experiment logs
- benchmark batch runs

## 19. Conclusion

This development step is not about building a sophisticated offensive framework.

It is about moving the repository from a static, understandable draft to a dynamic, demo-capable prototype.

`main.py` makes the workflow runnable.
`state_manager.py` makes the workflow traceable.

Once those two pieces exist, the repository will be able to:

- accept an input target
- generate a concrete run
- preserve stage outputs
- update state automatically
- produce a result that is easy to explain
