"""Contract loading and validation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import AssertionSpec, CaseSpec, Contract, RequestSpec


class ContractError(ValueError):
    """Raised when a contract file is invalid."""


def load_contract(path: str | Path) -> Contract:
    contract_path = Path(path)
    try:
        raw = json.loads(contract_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ContractError(f"Invalid JSON contract: {exc}") from exc
    except OSError as exc:
        raise ContractError(f"Cannot read contract file: {exc}") from exc

    if not isinstance(raw, dict):
        raise ContractError("Contract root must be an object.")
    return parse_contract(raw)


def parse_contract(raw: dict[str, Any]) -> Contract:
    name = _required_str(raw, "name", "contract")
    base_url = _required_str(raw, "base_url", "contract").rstrip("/")
    version = str(raw.get("version", "1"))
    default_headers = _optional_str_dict(raw.get("headers", {}), "contract.headers")
    timeout = _optional_timeout(raw.get("timeout", 5.0), "contract.timeout")
    cases_raw = raw.get("cases")
    if not isinstance(cases_raw, list) or not cases_raw:
        raise ContractError("contract.cases must be a non-empty array.")

    cases = [_parse_case(item, index) for index, item in enumerate(cases_raw)]
    return Contract(
        name=name,
        base_url=base_url,
        version=version,
        default_headers=default_headers,
        timeout=timeout,
        cases=cases,
    )


def _parse_case(raw: Any, index: int) -> CaseSpec:
    prefix = f"contract.cases[{index}]"
    if not isinstance(raw, dict):
        raise ContractError(f"{prefix} must be an object.")
    name = _required_str(raw, "name", prefix)
    request_raw = raw.get("request")
    if not isinstance(request_raw, dict):
        raise ContractError(f"{prefix}.request must be an object.")

    method = _required_str(request_raw, "method", f"{prefix}.request").upper()
    if method not in {"GET", "POST"}:
        raise ContractError(f"{prefix}.request.method must be GET or POST.")
    path = _required_str(request_raw, "path", f"{prefix}.request")
    headers = _optional_str_dict(request_raw.get("headers", {}), f"{prefix}.request.headers")
    request = RequestSpec(
        method=method,
        path=path,
        headers=headers,
        body=request_raw.get("body"),
    )

    expected_status = raw.get("expect_status", raw.get("status"))
    if isinstance(expected_status, int):
        status: int | list[int] = expected_status
    elif isinstance(expected_status, list) and expected_status and all(isinstance(item, int) for item in expected_status):
        status = expected_status
    else:
        raise ContractError(f"{prefix}.expect_status must be an integer or non-empty integer array.")

    assertions_raw = raw.get("assertions", [])
    if not isinstance(assertions_raw, list):
        raise ContractError(f"{prefix}.assertions must be an array.")
    assertions = [_parse_assertion(item, prefix, idx) for idx, item in enumerate(assertions_raw)]
    timeout = None
    if "timeout" in raw:
        timeout = _optional_timeout(raw.get("timeout"), f"{prefix}.timeout")

    return CaseSpec(name=name, request=request, expected_status=status, assertions=assertions, timeout=timeout)


def _parse_assertion(raw: Any, case_prefix: str, index: int) -> AssertionSpec:
    prefix = f"{case_prefix}.assertions[{index}]"
    if not isinstance(raw, dict):
        raise ContractError(f"{prefix} must be an object.")
    assertion_type = _required_str(raw, "type", prefix)
    if assertion_type not in {"json_path_equals", "json_path_exists", "json_path_type", "body_contains", "header_equals"}:
        raise ContractError(f"{prefix}.type is unsupported: {assertion_type}")
    return AssertionSpec(
        type=assertion_type,
        path=_optional_str(raw.get("path"), f"{prefix}.path"),
        field=_optional_str(raw.get("field"), f"{prefix}.field"),
        expected=raw.get("expected"),
        value=raw.get("value"),
        min=raw.get("min"),
        max=raw.get("max"),
    )


def _required_str(raw: dict[str, Any], key: str, prefix: str) -> str:
    value = raw.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ContractError(f"{prefix}.{key} must be a non-empty string.")
    return value


def _optional_str(value: Any, prefix: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ContractError(f"{prefix} must be a non-empty string.")
    return value


def _optional_str_dict(value: Any, prefix: str) -> dict[str, str]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ContractError(f"{prefix} must be an object.")
    result: dict[str, str] = {}
    for key, item in value.items():
        if not isinstance(key, str) or not isinstance(item, str):
            raise ContractError(f"{prefix} must contain string keys and string values.")
        result[key] = item
    return result


def _optional_timeout(value: Any, prefix: str) -> float:
    if not isinstance(value, (int, float)) or value <= 0:
        raise ContractError(f"{prefix} must be a positive number.")
    return float(value)
