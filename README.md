# Web-Pwn Agent

`Web-Pwn Agent: An LLM-Powered Workflow for Authorized Security Analysis`

## What This Repository Is

This repository is a phase-1 prototype for a workflow-oriented vulnerability analysis assistant.

It focuses on one specific idea:

`Web findings should sometimes trigger deeper system-side or binary-side analysis.`

The goal is not to build a fully autonomous offensive platform. The goal is to make the analysis path readable:

- what was observed on the Web side;
- why that observation matters;
- when it justifies a `Web -> Pwn` transition;
- how evidence, artifacts, and reporting stay aligned.

## Authorized Use Only

This project is for:

- authorized CTF challenges;
- teaching labs;
- controlled local demos;
- sanctioned security research sandboxes.

It is not intended for unauthorized real-world targets.

## Why `Web -> Pwn` Matters

Many training scenarios do not stop at a route-level bug.

A Web issue can expose or reach:

- a local binary parser via file upload;
- an internal native service via SSRF;
- a local shell or daemon via RCE;
- build artifacts, configs, or source code that reveal a deeper binary target.

If we only do Web analysis, we may miss the deeper exploit chain.
If we only do Pwn analysis, we may miss how the binary became reachable in the first place.

This prototype keeps both sides in one explainable workflow.

## What Phase 1 Includes

- a project-wide `AGENTS.md` with safety and reasoning rules;
- workflow playbooks for recon, bridging, triage, verification, and reporting;
- skill files that guide Codex behavior per phase;
- templates for `state.md`, writeups, reports, and experiments;
- lightweight Python tool skeletons with TODO extension points;
- placeholder demo scenarios that explain expected evidence flow;
- architecture and evaluation notes for later research.

## What Phase 1 Does Not Include

- a production orchestrator;
- a new trained model;
- full exploit automation;
- turnkey challenge environments;
- deep integration with every real security tool.

## How Codex Is Expected to Use This Repository

1. Start with a scoped, authorized challenge target.
2. Create a working run state with both `state.md` and `state.json`.
3. Follow [workflows/web_to_pwn.md](/C:/Users/sliverhand/Desktop/web-pwn-agent/workflows/web_to_pwn.md) as the top-level playbook.
4. Use the narrower workflow and skill files for each phase.
5. Save artifacts and update state after each meaningful step.
6. End with a writeup or structured report.

## Repository Map

- [AGENTS.md](/C:/Users/sliverhand/Desktop/web-pwn-agent/AGENTS.md): project rules and safety boundary
- [workflows/](/C:/Users/sliverhand/Desktop/web-pwn-agent/workflows): phase playbooks
- [skills/](/C:/Users/sliverhand/Desktop/web-pwn-agent/skills): Codex-facing behavior guides
- [templates/](/C:/Users/sliverhand/Desktop/web-pwn-agent/templates): state and report templates
- [tools/](/C:/Users/sliverhand/Desktop/web-pwn-agent/tools): lightweight Python extension stubs
- [examples/](/C:/Users/sliverhand/Desktop/web-pwn-agent/examples): placeholder demo scenarios
- [docs/](/C:/Users/sliverhand/Desktop/web-pwn-agent/docs): motivation, architecture, evaluation
- [docs/phase3_stage_contracts.md](/C:/Users/sliverhand/Desktop/web-pwn-agent/docs/phase3_stage_contracts.md): Phase 3 stage contracts, state ownership, and artifact ownership

## Architecture

```mermaid
flowchart TD
    A["CLI Input<br/>target + scenario + optional evidence file"] --> B["main.py<br/>Stage-Based Orchestrator"]
    B --> C["Strategy Stage<br/>choose deterministic collection plan"]
    C --> D["Collection Stage<br/>save raw request/response artifacts"]
    D --> E["Extraction Stage<br/>build evidence bundle"]
    A --> F["External Evidence Path<br/>load provided evidence bundle"]
    E --> G["Evidence Preparation Stage<br/>normalize findings and write web_recon"]
    F --> G
    G --> H["Bridge Stage<br/>evaluate bridge candidates"]
    H --> I{"Bridge Selected?"}
    I -- "Yes" --> J["Pwn Stage<br/>structured target profile and triage"]
    I -- "No" --> K["Fail Closed<br/>stop before meaningful Pwn triage"]
    B --> L["state_manager.py<br/>update state.json and render state.md"]
    B --> M["artifact_manager.py<br/>save stage artifacts"]
    J --> N["Report Stage<br/>final report"]
    K --> N
    L --> Q["runs/<timestamp>/state.md + state.json"]
    M --> O["runs/<timestamp>/artifacts/*.json"]
    N --> P["runs/<timestamp>/artifacts/final_report.md"]
```

## Phase 3 Runtime Core

The main workflow is now organized around explicit stage runners and lightweight output contracts:

- strategy selection;
- collection;
- extraction;
- evidence preparation;
- bridge analysis;
- optional Pwn triage;
- reporting.

The contract dataclasses live in [tools/stage_contracts.py](/C:/Users/sliverhand/Desktop/web-pwn-agent/tools/stage_contracts.py), and the human-readable contract reference lives in [docs/phase3_stage_contracts.md](/C:/Users/sliverhand/Desktop/web-pwn-agent/docs/phase3_stage_contracts.md).

This is still a sequential runtime. Phase 3 does not introduce multi-agent execution, concurrency, broader crawling, new bridge rules, or deeper Pwn automation.

## Running The Prototype

This repository now includes a minimal orchestrator entrypoint in [main.py](/C:/Users/sliverhand/Desktop/web-pwn-agent/main.py).

Recommended URL-driven demo run:

```powershell
cd C:\Users\sliverhand\Desktop\web-pwn-agent
python main.py --target http://127.0.0.1:5000/upload --scenario upload_to_native_parser --auto-collect --strategy-profile upload_demo
```

External evidence run for the older MVP P0 path:

```powershell
cd C:\Users\sliverhand\Desktop\web-pwn-agent
python main.py --target http://demo.lab.local --scenario upload_to_native_parser --input-evidence examples/evidence_inputs/upload_success.json --strict-fail-closed
```

This command:

- creates a dedicated run directory under `runs/`;
- generates synchronized `state.json` and `state.md` run state files;
- executes a staged `Strategy / Collection / Extraction / Evidence Preparation -> Bridge Analysis -> optional Pwn Triage -> Report` flow;
- saves JSON artifacts for each stage;
- prints a concise run summary.

The current bridge logic is now evidence-driven at the rule level:

- the Web stage emits structured findings;
- the bridge stage evaluates them against explicit bridge rules;
- the workflow can fail closed if no candidate is supported strongly enough.

The prototype still uses scenario-seeded findings to keep demos runnable, but the bridge decision itself is no longer a direct scenario-to-bridge shortcut.

For MVP P0:

- `--target` remains required and is the primary run target;
- `--auto-collect` explicitly enables the Phase 2D URL-driven path;
- `--strategy-profile` is optional for URL-driven Phase 2D runs and can be `upload_demo` or `basic_http`;
- `--profile-hint` remains as a deprecated alias for `--strategy-profile`;
- `--include-health` is optional for `basic_http` and adds the deterministic `GET /health` request;
- evidence-file `target` values are used only for consistency checking;
- `scenario_hint` is fallback context only and does not directly decide the bridge;
- weak evidence must fail closed before meaningful Pwn triage.

Additional tool-level checks:

```powershell
cd C:\Users\sliverhand\Desktop\web-pwn-agent
python -m compileall tools
python tools\web_tools.py https://demo.lab.local
python tools\pwn_tools.py .\sample.bin
python tools\report_generator.py
```

What these commands do:

- validate that the Python skeletons parse correctly;
- show the expected dictionary-shaped outputs;
- demonstrate where future real integrations would be added.

## Run Output Layout

Each run creates a directory similar to:

```text
runs/
└── 20260518-210000-upload_to_native_parser/
    ├── state.md
    ├── state.json
    ├── summary.json
    └── artifacts/
        ├── web_recon.json
        ├── bridge_analysis.json
        ├── pwn_triage.json
        └── final_report.md
```

This layout keeps each demo run isolated and makes the evidence trail easy to inspect.

`state.json` is the machine-readable workflow state source for each run. `state.md` remains the human-facing rendered workflow record so reviewers can inspect the same run state without parsing JSON.

## Validation Inputs

Reusable P0 evidence samples live under [examples/evidence_inputs/](/C:/Users/sliverhand/Desktop/web-pwn-agent/examples/evidence_inputs).

Starter files include:

- [upload_success.json](/C:/Users/sliverhand/Desktop/web-pwn-agent/examples/evidence_inputs/upload_success.json)
- [ssrf_success.json](/C:/Users/sliverhand/Desktop/web-pwn-agent/examples/evidence_inputs/ssrf_success.json)
- [upload_weak.json](/C:/Users/sliverhand/Desktop/web-pwn-agent/examples/evidence_inputs/upload_weak.json)
- [empty_findings.json](/C:/Users/sliverhand/Desktop/web-pwn-agent/examples/evidence_inputs/empty_findings.json)

## How To Inspect The Demos

Each folder under [examples/](/C:/Users/sliverhand/Desktop/web-pwn-agent/examples) is intentionally lightweight.

Open the scenario `README.md` and check:

- the assumed Web finding;
- the expected bridge condition;
- the artifacts to collect;
- how `state.md` should evolve.

## How This Can Evolve Later

Phase 2 can grow into a lightweight orchestrator with:

- per-stage agents;
- structured JSON state alongside markdown state;
- artifact indexing;
- experiment replay;
- benchmark tasks for evaluation.

The current structure is intentionally small so the workflow story stays obvious on first read.

## URL-Driven Testing

The repository now supports a URL-driven testing path across Phase 2A, Phase 2B, and Phase 2C.

The layers stay separated:

- `tools/web_strategy.py` chooses the first deterministic collection strategy for a target URL.
- `tools/web_collector.py` collects raw request/response artifacts for the selected profile.
- `tools/evidence_extractor.py` turns collected artifacts into a structured evidence bundle.

Current strategy profiles:

- `basic_http`
- `upload_demo`

Minimal Phase 2C entrypoint:

```python
from tools.web_strategy import run_url_driven_collection

bundle = run_url_driven_collection(
    target_url="http://127.0.0.1:5000",
    profile_hint="upload_demo",
    artifact_dir="runs/example/artifacts",
)
```

This entrypoint produces a ready-to-analyze evidence bundle while leaving bridge analysis and Pwn triage unchanged.
