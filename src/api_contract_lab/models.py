"""Shared data models for contract execution."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


JsonValue = Any


@dataclass(frozen=True)
class RequestSpec:
    method: str
    path: str
    headers: dict[str, str] = field(default_factory=dict)
    body: JsonValue | None = None


@dataclass(frozen=True)
class AssertionSpec:
    type: str
    path: str | None = None
    field: str | None = None
    expected: JsonValue | None = None
    value: JsonValue | None = None
    min: float | int | None = None
    max: float | int | None = None


@dataclass(frozen=True)
class CaseSpec:
    name: str
    request: RequestSpec
    expected_status: int | list[int]
    assertions: list[AssertionSpec] = field(default_factory=list)
    timeout: float | None = None


@dataclass(frozen=True)
class Contract:
    name: str
    base_url: str
    version: str = "1"
    default_headers: dict[str, str] = field(default_factory=dict)
    timeout: float = 5.0
    cases: list[CaseSpec] = field(default_factory=list)


@dataclass(frozen=True)
class AssertionResult:
    name: str
    passed: bool
    message: str
    expected: JsonValue | None = None
    actual: JsonValue | None = None


@dataclass(frozen=True)
class CaseResult:
    name: str
    method: str
    url: str
    passed: bool
    status_code: int | None
    duration_ms: float
    assertions: list[AssertionResult]
    error: str | None = None
    response_body: JsonValue | str | None = None


@dataclass(frozen=True)
class RunResult:
    contract_name: str
    base_url: str
    total: int
    passed: int
    failed: int
    duration_ms: float
    cases: list[CaseResult]

    @property
    def ok(self) -> bool:
        return self.failed == 0
