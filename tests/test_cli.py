import json
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

from api_contract_lab.sample_server import SampleHandler


ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), SampleHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "api_contract_lab.cli", *args],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )

    def write_contract(self, tmp, expect_status=200):
        path = Path(tmp) / "contract.json"
        path.write_text(
            json.dumps(
                {
                    "name": "cli",
                    "base_url": self.base_url,
                    "cases": [
                        {
                            "name": "health",
                            "request": {"method": "GET", "path": "/health"},
                            "expect_status": expect_status,
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        return path

    def test_doctor_json(self):
        result = self.run_cli("doctor", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ok"])

    def test_run_json_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_cli("run", str(self.write_contract(tmp)), "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["passed"], 1)

    def test_run_markdown_output_file_failure_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "report.md"
            result = self.run_cli("run", str(self.write_contract(tmp, expect_status=500)), "--output", str(report))
            self.assertEqual(result.returncode, 1)
            self.assertTrue(report.exists())
            self.assertIn("FAIL", report.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
