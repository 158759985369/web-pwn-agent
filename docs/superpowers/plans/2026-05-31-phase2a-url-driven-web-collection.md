# Phase 2A URL-Driven Web Collection Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a URL-driven raw Web collection layer that issues deterministic HTTP requests, saves raw artifacts, and returns a stable collection summary without yet extracting evidence.

**Architecture:** Introduce a new `tools/web_collector.py` module as the Phase 2A collection entrypoint. Keep collection separate from evidence extraction and bridge analysis. The collector will support deterministic `basic_http` and `upload_demo` profiles, write artifact-backed raw response JSON files, and return a machine-readable summary that later phases can consume.

**Tech Stack:** Python 3, standard library `json`, `pathlib`, `urllib`, `datetime`, optional `requests`, `unittest`, existing `artifact_manager.py`

---

## File Map

- Create: `C:\Users\sliverhand\Desktop\web-pwn-agent\tools\web_collector.py`
  - URL-driven collection profiles, raw artifact generation, structured summary contract.
- Create: `C:\Users\sliverhand\Desktop\web-pwn-agent\tests\test_web_collector.py`
  - Unit and integration-style tests for success and failure collection paths.
- Modify: `C:\Users\sliverhand\Desktop\web-pwn-agent\README.md`
  - Document URL-driven raw collection support after implementation is green.

### Task 1: Add the failing collector tests

**Files:**
- Create: `C:\Users\sliverhand\Desktop\web-pwn-agent\tests\test_web_collector.py`
- Test: `C:\Users\sliverhand\Desktop\web-pwn-agent\tests\test_web_collector.py`

- [ ] **Step 1: Write the failing tests**

Create tests for:

```python
import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = REPO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from web_collector import collect_web_materials
```

Add these cases:

```python
class WebCollectorTests(unittest.TestCase):
    def test_basic_http_rejects_unsupported_profile(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            summary = collect_web_materials(
                target_url="http://127.0.0.1:5000",
                profile="not_a_profile",
                artifact_dir=temp_dir,
            )
            self.assertEqual(summary["status"], "collection_failed")
            self.assertIn("Unsupported collection profile", summary["error"])

    def test_basic_http_reports_unreachable_target(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            summary = collect_web_materials(
                target_url="http://127.0.0.1:59999",
                profile="basic_http",
                artifact_dir=temp_dir,
            )
            self.assertEqual(summary["status"], "collection_failed")
            self.assertGreaterEqual(summary["requests_made"], 1)
            self.assertIn("error", summary)

    def test_upload_demo_collects_two_raw_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            server = subprocess.Popen(
                ["python", str(REPO_ROOT / "examples" / "demo_upload_to_native_parser" / "app" / "server.py")],
                cwd=REPO_ROOT / "examples" / "demo_upload_to_native_parser" / "app",
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                time.sleep(1.5)
                summary = collect_web_materials(
                    target_url="http://127.0.0.1:5000",
                    profile="upload_demo",
                    artifact_dir=temp_dir,
                )
            finally:
                server.terminate()
                server.wait(timeout=10)

            self.assertEqual(summary["status"], "completed")
            self.assertEqual(summary["requests_made"], 2)
            self.assertEqual(len(summary["artifacts"]), 2)
            names = {item["name"] for item in summary["artifacts"]}
            self.assertEqual(names, {"raw_response_success.json", "raw_response_weak.json"})
            for artifact in summary["artifacts"]:
                self.assertTrue(Path(artifact["path"]).is_absolute())
                payload = json.loads(Path(artifact["path"]).read_text(encoding="utf-8"))
                self.assertIn("request", payload)
                self.assertIn("response", payload)
                self.assertIn("timestamp", payload)
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m unittest tests.test_web_collector -v
```

Expected: `ERROR` because `tools/web_collector.py` does not exist yet.

- [ ] **Step 3: Write minimal implementation**

Create `tools/web_collector.py` with:

- `collect_web_materials(target_url, profile, artifact_dir)`
- deterministic profile routing for `basic_http` and `upload_demo`
- structured failure summaries
- raw artifact saving with absolute paths

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m unittest tests.test_web_collector -v
```

Expected: `PASS`

### Task 2: Implement deterministic HTTP collection profiles

**Files:**
- Modify: `C:\Users\sliverhand\Desktop\web-pwn-agent\tools\web_collector.py`
- Test: `C:\Users\sliverhand\Desktop\web-pwn-agent\tests\test_web_collector.py`

- [ ] **Step 1: Extend tests for response details**

Add assertions that:

- `basic_http` creates `raw_root_response.json`
- `upload_demo` artifacts record the correct routes and methods
- response bodies for the local upload demo include `processor_mode`

- [ ] **Step 2: Run targeted tests to verify failure**

Run:

```powershell
python -m unittest tests.test_web_collector.WebCollectorTests.test_upload_demo_collects_two_raw_artifacts -v
```

Expected: fail until the raw artifact format contains the expected detail.

- [ ] **Step 3: Write minimal implementation**

Implement helpers in `tools/web_collector.py` for:

- `GET /`
- optional `GET /health`
- `POST /upload`
- `POST /upload-weak`
- raw artifact payloads with `request`, `response`, `timestamp`

Use deterministic artifact names:

- `raw_root_response.json`
- `raw_health_response.json`
- `raw_response_success.json`
- `raw_response_weak.json`

- [ ] **Step 4: Run targeted tests to verify pass**

Run:

```powershell
python -m unittest tests.test_web_collector.WebCollectorTests.test_upload_demo_collects_two_raw_artifacts -v
```

Expected: `PASS`

### Task 3: Add failure notes, absolute-path guarantees, and docs

**Files:**
- Modify: `C:\Users\sliverhand\Desktop\web-pwn-agent\tools\web_collector.py`
- Modify: `C:\Users\sliverhand\Desktop\web-pwn-agent\README.md`
- Test: `C:\Users\sliverhand\Desktop\web-pwn-agent\tests\test_web_collector.py`

- [ ] **Step 1: Add or extend tests for summary contract**

Add assertions that:

- every artifact path in the summary is absolute
- `status` is `collection_failed` for unreachable targets
- failure summaries contain `error` and human-readable `notes`

- [ ] **Step 2: Run full collector test suite**

Run:

```powershell
python -m unittest tests.test_web_collector -v
```

Expected: red if summary contract is still incomplete.

- [ ] **Step 3: Write minimal implementation**

Finalize:

- stable summary schema
- absolute artifact paths
- failure notes
- README note about URL-driven raw collection

- [ ] **Step 4: Run full verification**

Run:

```powershell
python -m unittest discover -s tests -v
python -m compileall tools main.py
```

Expected:

- all tests `PASS`
- compileall succeeds

## Self-Review

- Spec coverage:
  - `tools/web_collector.py`: covered
  - deterministic `basic_http` and `upload_demo`: covered
  - raw artifact format and summary contract: covered
  - success and failure validation: covered
- Placeholder scan:
  - no placeholder-only implementation steps remain
- Type consistency:
  - `collect_web_materials(...)`, artifact summary fields, and deterministic artifact names are used consistently
