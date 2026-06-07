"""Assertion evaluation for HTTP responses."""

from __future__ import annotations

import json
from typing import Any

from .json_path import MISSING, JsonPathError, read_path
from .models import AssertionResult, AssertionSpec


TYPE_NAMES = {
    "string": str,
    "number": (int, float),
    "integer": int,
    "boolean": bool,
    "object": dict,
    "array": list,
    "null": type(None),
}


def evaluate_assertions(
    specs: list[AssertionSpec],
    response_body: Any,
    response_text: str,
    headers: dict[str, str],
) -> list[AssertionResult]:
    return [_evaluate(spec, response_body, response_text, headers) for spec in specs]


def _evaluate(spec: AssertionSpec, response_body: Any, response_text: str, headers: dict[str, str]) -> AssertionResult:
    try:
        if spec.type == "json_path_exists":
            return _json_path_exists(spec, response_body)
        if spec.type == "json_path_equals":
            return _json_path_equals(spec, response_body)
        if spec.type == "json_path_type":
            return _json_path_type(spec, response_body)
        if spec.type == "body_contains":
            return _body_contains(spec, response_text)
        if spec.type == "header_equals":
            return _header_equals(spec, headers)
    except JsonPathError as exc:
        return AssertionResult(spec.type, False, str(exc))
    return AssertionResult(spec.type, False, f"Unsupported assertion type: {spec.type}")


def _json_path_exists(spec: AssertionSpec, body: Any) -> AssertionResult:
    if not spec.path:
        return AssertionResult(spec.type, False, "json_path_exists requires path.")
    actual = read_path(body, spec.path)
    passed = actual is not MISSING
    return AssertionResult(
        name=f"{spec.type}:{spec.path}",
        passed=passed,
        message="path exists" if passed else "path is missing",
        actual=None if actual is MISSING else actual,
    )


def _json_path_equals(spec: AssertionSpec, body: Any) -> AssertionResult:
    if not spec.path:
        return AssertionResult(spec.type, False, "json_path_equals requires path.")
    expected = spec.expected if spec.expected is not None else spec.value
    actual = read_path(body, spec.path)
    passed = actual == expected
    display_actual = "<missing>" if actual is MISSING else actual
    return AssertionResult(
        name=f"{spec.type}:{spec.path}",
        passed=passed,
        message="values match" if passed else f"expected {json.dumps(expected, ensure_ascii=False)}, got {json.dumps(display_actual, ensure_ascii=False)}",
        expected=expected,
        actual=display_actual,
    )


def _json_path_type(spec: AssertionSpec, body: Any) -> AssertionResult:
    if not spec.path:
        return AssertionResult(spec.type, False, "json_path_type requires path.")
    expected = spec.expected if spec.expected is not None else spec.value
    if not isinstance(expected, str) or expected not in TYPE_NAMES:
        return AssertionResult(spec.type, False, "json_path_type expected must be one of: " + ", ".join(TYPE_NAMES))
    actual = read_path(body, spec.path)
    type_target = TYPE_NAMES[expected]
    passed = actual is not MISSING and isinstance(actual, type_target)
    if expected == "number" and isinstance(actual, bool):
        passed = False
    if expected == "integer" and isinstance(actual, bool):
        passed = False
    return AssertionResult(
        name=f"{spec.type}:{spec.path}",
        passed=passed,
        message="type matches" if passed else f"expected type {expected}",
        expected=expected,
        actual=None if actual is MISSING else type(actual).__name__,
    )


def _body_contains(spec: AssertionSpec, response_text: str) -> AssertionResult:
    expected = spec.expected if spec.expected is not None else spec.value
    if not isinstance(expected, str):
        return AssertionResult(spec.type, False, "body_contains expected must be a string.")
    passed = expected in response_text
    return AssertionResult(
        name=f"{spec.type}:{expected}",
        passed=passed,
        message="body contains text" if passed else "body does not contain text",
        expected=expected,
    )


def _header_equals(spec: AssertionSpec, headers: dict[str, str]) -> AssertionResult:
    field = spec.field or spec.path
    if not field:
        return AssertionResult(spec.type, False, "header_equals requires field.")
    expected = spec.expected if spec.expected is not None else spec.value
    actual = headers.get(field.lower())
    passed = actual == expected
    return AssertionResult(
        name=f"{spec.type}:{field}",
        passed=passed,
        message="header matches" if passed else f"expected header {field}={expected!r}, got {actual!r}",
        expected=expected,
        actual=actual,
    )
