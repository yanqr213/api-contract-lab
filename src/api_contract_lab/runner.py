"""HTTP contract runner."""

from __future__ import annotations

import json
import time
from dataclasses import asdict
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen

from .assertions import evaluate_assertions
from .models import AssertionResult, CaseResult, Contract, RunResult


def run_contract(contract: Contract, fail_fast: bool = False) -> RunResult:
    started = time.perf_counter()
    results: list[CaseResult] = []
    for case in contract.cases:
        result = run_case(contract, case)
        results.append(result)
        if fail_fast and not result.passed:
            break
    duration_ms = (time.perf_counter() - started) * 1000
    passed = sum(1 for item in results if item.passed)
    failed = len(results) - passed
    return RunResult(
        contract_name=contract.name,
        base_url=contract.base_url,
        total=len(results),
        passed=passed,
        failed=failed,
        duration_ms=round(duration_ms, 2),
        cases=results,
    )


def run_case(contract: Contract, case) -> CaseResult:
    url = build_url(contract.base_url, case.request.path)
    started = time.perf_counter()
    headers = {**contract.default_headers, **case.request.headers}
    data = None
    if case.request.body is not None:
        data = json.dumps(case.request.body).encode("utf-8")
        headers.setdefault("Content-Type", "application/json")
    headers.setdefault("Accept", "application/json")

    request = Request(url=url, data=data, headers=headers, method=case.request.method)
    status_code: int | None = None
    response_text = ""
    response_headers: dict[str, str] = {}
    error: str | None = None

    try:
        with urlopen(request, timeout=case.timeout or contract.timeout) as response:
            status_code = response.getcode()
            response_text = response.read().decode(_charset(response.headers.get("Content-Type")), errors="replace")
            response_headers = {key.lower(): value for key, value in response.headers.items()}
    except HTTPError as exc:
        status_code = exc.code
        response_text = exc.read().decode(_charset(exc.headers.get("Content-Type")), errors="replace")
        response_headers = {key.lower(): value for key, value in exc.headers.items()}
    except URLError as exc:
        error = f"Network error: {exc.reason}"
    except TimeoutError:
        error = "Request timed out."
    except OSError as exc:
        error = f"Request failed: {exc}"

    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    response_body = parse_response_body(response_text)
    assertions: list[AssertionResult] = []
    status_ok = _status_matches(status_code, case.expected_status)
    assertions.append(
        AssertionResult(
            name="status",
            passed=status_ok,
            message="status matches" if status_ok else f"expected status {case.expected_status}, got {status_code}",
            expected=case.expected_status,
            actual=status_code,
        )
    )
    if error is None:
        assertions.extend(evaluate_assertions(case.assertions, response_body, response_text, response_headers))
    else:
        assertions.append(AssertionResult(name="request", passed=False, message=error))

    return CaseResult(
        name=case.name,
        method=case.request.method,
        url=url,
        passed=all(item.passed for item in assertions),
        status_code=status_code,
        duration_ms=duration_ms,
        assertions=assertions,
        error=error,
        response_body=response_body,
    )


def build_url(base_url: str, path: str) -> str:
    if path.startswith("http://") or path.startswith("https://"):
        return path
    return urljoin(base_url.rstrip("/") + "/", path.lstrip("/"))


def parse_response_body(response_text: str) -> Any:
    if not response_text:
        return None
    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        return response_text


def result_to_dict(result: RunResult) -> dict[str, Any]:
    return asdict(result)


def _status_matches(actual: int | None, expected: int | list[int]) -> bool:
    if isinstance(expected, list):
        return actual in expected
    return actual == expected


def _charset(content_type: str | None) -> str:
    if not content_type:
        return "utf-8"
    parts = [part.strip() for part in content_type.split(";")]
    for part in parts[1:]:
        if part.lower().startswith("charset="):
            return part.split("=", 1)[1] or "utf-8"
    return "utf-8"
