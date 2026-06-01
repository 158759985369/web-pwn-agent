import json
import base64
import subprocess
import sys
import tempfile
import time
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError


REPO_ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = REPO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from web_collector import collect_web_materials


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
            self.assertIn("timestamp", summary)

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
            self.assertIsInstance(summary["error"], str)
            self.assertIn("timestamp", summary)

    def test_basic_http_counts_failed_health_attempt_in_requests_made(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            server = subprocess.Popen(
                [
                    "python",
                    str(
                        REPO_ROOT
                        / "examples"
                        / "demo_upload_to_native_parser"
                        / "app"
                        / "server.py"
                    ),
                ],
                cwd=REPO_ROOT / "examples" / "demo_upload_to_native_parser" / "app",
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                time.sleep(1.5)
                import web_collector

                original_issue_request = web_collector._issue_request

                def flaky_issue_request(method: str, url: str) -> dict[str, object]:
                    if url.endswith("/health"):
                        raise RuntimeError("Health route failed.")
                    return original_issue_request(method, url)

                with patch.object(web_collector, "_issue_request", side_effect=flaky_issue_request):
                    summary = collect_web_materials(
                        target_url="http://127.0.0.1:5000",
                        profile={"name": "basic_http", "include_health": True},
                        artifact_dir=temp_dir,
                    )
            finally:
                server.terminate()
                server.wait(timeout=10)

            self.assertEqual(summary["status"], "collection_failed")
            self.assertEqual(summary["requests_made"], 2)
            self.assertEqual(len(summary["artifacts"]), 1)

    def test_basic_http_collects_root_response(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            server = subprocess.Popen(
                [
                    "python",
                    str(
                        REPO_ROOT
                        / "examples"
                        / "demo_upload_to_native_parser"
                        / "app"
                        / "server.py"
                    ),
                ],
                cwd=REPO_ROOT / "examples" / "demo_upload_to_native_parser" / "app",
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                time.sleep(1.5)
                summary = collect_web_materials(
                    target_url="http://127.0.0.1:5000",
                    profile="basic_http",
                    artifact_dir=temp_dir,
                )
            finally:
                server.terminate()
                server.wait(timeout=10)

            self.assertEqual(summary["status"], "completed")
            self.assertEqual(summary["requests_made"], 1)
            self.assertEqual(len(summary["artifacts"]), 1)
            artifact = summary["artifacts"][0]
            self.assertEqual(artifact["name"], "raw_root_response.json")
            payload = json.loads(Path(artifact["path"]).read_text(encoding="utf-8"))
            self.assertEqual(payload["request"]["method"], "GET")
            self.assertEqual(payload["response"]["status_code"], 404)

    def test_basic_http_collects_optional_health_when_enabled(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            server = subprocess.Popen(
                [
                    "python",
                    str(
                        REPO_ROOT
                        / "examples"
                        / "demo_upload_to_native_parser"
                        / "app"
                        / "server.py"
                    ),
                ],
                cwd=REPO_ROOT / "examples" / "demo_upload_to_native_parser" / "app",
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                time.sleep(1.5)
                summary = collect_web_materials(
                    target_url="http://127.0.0.1:5000",
                    profile={"name": "basic_http", "include_health": True},
                    artifact_dir=temp_dir,
                )
            finally:
                server.terminate()
                server.wait(timeout=10)

            self.assertEqual(summary["status"], "completed")
            self.assertEqual(summary["requests_made"], 2)
            self.assertEqual(len(summary["artifacts"]), 2)
            names = {item["name"] for item in summary["artifacts"]}
            self.assertEqual(names, {"raw_root_response.json", "raw_health_response.json"})
            health_artifact = next(item for item in summary["artifacts"] if item["name"] == "raw_health_response.json")
            payload = json.loads(Path(health_artifact["path"]).read_text(encoding="utf-8"))
            self.assertEqual(payload["request"]["url"], "http://127.0.0.1:5000/health")
            self.assertEqual(payload["response"]["status_code"], 200)
            self.assertEqual(payload["response"]["body"]["kind"], "json")
            self.assertEqual(payload["response"]["body"]["value"]["status"], "ok")

    def test_basic_http_preserves_non_utf8_response_body(self) -> None:
        import web_collector

        class FakeHeaders:
            def items(self):
                return [("Content-Type", "application/octet-stream")]

        class FakeResponse:
            def __init__(self):
                self.status = 200
                self.headers = FakeHeaders()

            def read(self):
                return b"\xff\xfe\xfd"

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(web_collector.request, "urlopen", return_value=FakeResponse()):
                summary = collect_web_materials(
                    target_url="http://127.0.0.1:5000",
                    profile="basic_http",
                    artifact_dir=temp_dir,
                )

            self.assertEqual(summary["status"], "completed")
            artifact = summary["artifacts"][0]
            payload = json.loads(Path(artifact["path"]).read_text(encoding="utf-8"))
            self.assertEqual(payload["response"]["body"]["kind"], "binary")
            self.assertEqual(payload["response"]["body"]["encoding"], "base64")
            self.assertEqual(
                payload["response"]["body"]["value"],
                base64.b64encode(b"\xff\xfe\xfd").decode("ascii"),
            )

    def test_basic_http_rejects_invalid_profile_config_types(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            summary = collect_web_materials(
                target_url="http://127.0.0.1:5000",
                profile={"name": "basic_http", "include_health": "yes"},
                artifact_dir=temp_dir,
            )
            self.assertEqual(summary["status"], "collection_failed")
            self.assertIn("Invalid collection profile configuration", summary["error"])

    def test_upload_demo_collects_two_raw_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            server = subprocess.Popen(
                [
                    "python",
                    str(
                        REPO_ROOT
                        / "examples"
                        / "demo_upload_to_native_parser"
                        / "app"
                        / "server.py"
                    ),
                ],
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
                self.assertEqual(payload["request"]["method"], artifact["method"])
                self.assertEqual(payload["request"]["url"].endswith(artifact["route"]), True)
                self.assertEqual(payload["response"]["body"]["kind"], "json")
                self.assertIn("processor_mode", payload["response"]["body"]["value"])

    def test_upload_demo_treats_http_error_response_as_collection_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            import web_collector

            original_issue_upload = web_collector._issue_upload_request

            def failing_second_upload(url: str, upload_path: Path) -> dict[str, object]:
                if url.endswith("/upload-weak"):
                    raise RuntimeError("HTTP 500 from /upload-weak")
                return original_issue_upload(url, upload_path)

            server = subprocess.Popen(
                [
                    "python",
                    str(
                        REPO_ROOT
                        / "examples"
                        / "demo_upload_to_native_parser"
                        / "app"
                        / "server.py"
                    ),
                ],
                cwd=REPO_ROOT / "examples" / "demo_upload_to_native_parser" / "app",
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                time.sleep(1.5)
                with patch.object(web_collector, "_issue_upload_request", side_effect=failing_second_upload):
                    summary = collect_web_materials(
                        target_url="http://127.0.0.1:5000",
                        profile="upload_demo",
                        artifact_dir=temp_dir,
                    )
            finally:
                server.terminate()
                server.wait(timeout=10)

            self.assertEqual(summary["status"], "collection_failed")
            self.assertEqual(summary["requests_made"], 2)
            self.assertEqual(len(summary["artifacts"]), 1)
            self.assertIn("/upload-weak", summary["notes"][0])

    def test_upload_demo_treats_real_http_error_as_collection_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            import web_collector

            original_urlopen = web_collector.request.urlopen

            def flaky_urlopen(http_request, timeout=10):
                url = http_request.full_url
                if url.endswith("/upload-weak"):
                    raise HTTPError(
                        url=url,
                        code=500,
                        msg="Internal Server Error",
                        hdrs={"Content-Type": "application/json"},
                        fp=BytesIO(b'{"status":"error","message":"weak upload failed"}'),
                    )
                return original_urlopen(http_request, timeout=timeout)

            server = subprocess.Popen(
                [
                    "python",
                    str(
                        REPO_ROOT
                        / "examples"
                        / "demo_upload_to_native_parser"
                        / "app"
                        / "server.py"
                    ),
                ],
                cwd=REPO_ROOT / "examples" / "demo_upload_to_native_parser" / "app",
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                time.sleep(1.5)
                with patch.object(web_collector.request, "urlopen", side_effect=flaky_urlopen):
                    summary = collect_web_materials(
                        target_url="http://127.0.0.1:5000",
                        profile="upload_demo",
                        artifact_dir=temp_dir,
                    )
            finally:
                server.terminate()
                server.wait(timeout=10)

            self.assertEqual(summary["status"], "collection_failed")
            self.assertEqual(summary["requests_made"], 2)
            self.assertEqual(len(summary["artifacts"]), 2)
            self.assertIn("/upload-weak", summary["notes"][0])
            self.assertEqual(summary["artifacts"][1]["route"], "/upload-weak")
            self.assertIn("HTTP 500", summary["error"])
            self.assertIn("Internal Server Error", summary["error"])


if __name__ == "__main__":
    unittest.main()
