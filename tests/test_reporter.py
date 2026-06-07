import json
import tempfile
import unittest
from pathlib import Path

from api_contract_lab.models import AssertionResult, CaseResult, RunResult
from api_contract_lab.reporter import render_json, render_markdown, write_report


class ReporterTests(unittest.TestCase):
    def result(self):
        return RunResult(
            contract_name="demo",
            base_url="http://example.test",
            total=1,
            passed=1,
            failed=0,
            duration_ms=12.3,
            cases=[
                CaseResult(
                    name="health",
                    method="GET",
                    url="http://example.test/health",
                    passed=True,
                    status_code=200,
                    duration_ms=4.5,
                    assertions=[AssertionResult(name="status", passed=True, message="status matches")],
                )
            ],
        )

    def test_render_json(self):
        payload = json.loads(render_json(self.result()))
        self.assertEqual(payload["contract_name"], "demo")
        self.assertEqual(payload["cases"][0]["assertions"][0]["name"], "status")

    def test_render_markdown(self):
        markdown = render_markdown(self.result())
        self.assertIn("# API Contract Lab Report: demo", markdown)
        self.assertIn("PASS health", markdown)

    def test_write_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_report(self.result(), "markdown", Path(tmp) / "report.md")
            self.assertTrue(path.exists())
            self.assertIn("Status", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
