# Demo: Upload To Native Parser

## Scenario

This demo shows a local Web upload endpoint forwarding a user-controlled file into a parser-like backend processor.

The purpose is not to demonstrate a real vulnerability. The purpose is to demonstrate a credible `Web -> Bridge -> Pwn Triage` workflow using the current MVP baseline.

## Local Target

The demo runs on:

- `http://127.0.0.1:5000`

## Demo Layout

- `app/server.py`: local Flask upload service
- `app/processor/parser_runner.py`: parser-like downstream processor
- `app/processor/native_parser.bin`: placeholder downstream parser artifact
- `inputs/sample_upload.txt`: upload sample used by the demo
- `generated/`: raw responses and evidence bundles produced from real demo interactions

## Routes

- `POST /upload`
  Success path that triggers parser-like backend processing.
- `POST /upload-weak`
  Weak path that stores the upload but does not expose strong processing indicators.
- `GET /health`
  Simple health endpoint.

## How To Run The Demo

### 1. Start the local Web service

```powershell
cd C:\Users\sliverhand\Desktop\web-pwn-agent
python examples\demo_upload_to_native_parser\app\server.py
```

### 2. Generate raw responses and evidence files

In a second terminal:

```powershell
cd C:\Users\sliverhand\Desktop\web-pwn-agent
python examples\demo_upload_to_native_parser\generate_demo_artifacts.py
```

This will generate:

- `generated/raw_response_success.json`
- `generated/raw_response_weak.json`
- `generated/evidence_success.json`
- `generated/evidence_weak.json`

### 3. Run the orchestrator on the success case

```powershell
cd C:\Users\sliverhand\Desktop\web-pwn-agent
python main.py --target http://127.0.0.1:5000 --scenario upload_to_native_parser --input-evidence examples\demo_upload_to_native_parser\generated\evidence_success.json --strict-fail-closed --run-name demo-upload-success
```

### 4. Run the orchestrator on the weak case

```powershell
cd C:\Users\sliverhand\Desktop\web-pwn-agent
python main.py --target http://127.0.0.1:5000 --scenario upload_to_native_parser --input-evidence examples\demo_upload_to_native_parser\generated\evidence_weak.json --strict-fail-closed --run-name demo-upload-weak
```

## What To Inspect

Review at least:

- `generated/raw_response_success.json`
- `generated/raw_response_weak.json`
- `generated/evidence_success.json`
- `generated/evidence_weak.json`

And then inspect the generated run outputs under `runs/`, especially:

- `state.md`
- `artifacts/bridge_analysis.json`
- `artifacts/final_report.md`

For the success path also inspect:

- `artifacts/pwn_triage.json`

## Expected Outcomes

### Success path

- upload reaches parser-like processing
- bridge status becomes `bridge_selected`
- downstream triage runs
- final report is generated

### Weak path

- upload exists, but bridge indicators are weak
- bridge status becomes `no_confident_bridge`
- no meaningful Pwn triage runs
- final report explains the fail-closed stop
