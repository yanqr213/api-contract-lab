"""Report rendering for contract runs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

from .runner import result_to_dict
from .models import RunResult


ReportFormat = Literal["json", "markdown"]


def render_json(result: RunResult) -> str:
    return json.dumps(result_to_dict(result), ensure_ascii=False, indent=2)


def render_markdown(result: RunResult) -> str:
    status = "PASS" if result.ok else "FAIL"
    lines = [
        f"# API Contract Lab Report: {result.contract_name}",
        "",
        f"- Status: **{status}**",
        f"- Base URL: `{result.base_url}`",
        f"- Cases: {result.total}",
        f"- Passed: {result.passed}",
        f"- Failed: {result.failed}",
        f"- Duration: {result.duration_ms} ms",
        "",
        "## Cases",
        "",
    ]
    for case in result.cases:
        case_status = "PASS" if case.passed else "FAIL"
        lines.extend(
            [
                f"### {case_status} {case.name}",
                "",
                f"- Request: `{case.method} {case.url}`",
                f"- Status code: `{case.status_code}`",
                f"- Duration: {case.duration_ms} ms",
                "",
                "| Assertion | Result | Message |",
                "| --- | --- | --- |",
            ]
        )
        for assertion in case.assertions:
            assertion_status = "PASS" if assertion.passed else "FAIL"
            lines.append(f"| `{_escape(assertion.name)}` | {assertion_status} | {_escape(assertion.message)} |")
        if case.error:
            lines.extend(["", f"Error: `{_escape(case.error)}`"])
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_report(result: RunResult, report_format: ReportFormat, output: str | Path) -> Path:
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if report_format == "json":
        content = render_json(result) + "\n"
    elif report_format == "markdown":
        content = render_markdown(result)
    else:
        raise ValueError(f"Unsupported report format: {report_format}")
    output_path.write_text(content, encoding="utf-8")
    return output_path


def _escape(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")
