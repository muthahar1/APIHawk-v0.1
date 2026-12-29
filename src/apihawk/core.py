"""HTTP execution and response assertions for APIHawk."""
from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from typing import Any

import httpx


@dataclass
class AssertionResult:
    name: str
    passed: bool
    expected: Any = None
    actual: Any = None
    message: str = ""


@dataclass
class TestResult:
    name: str
    method: str
    url: str
    status_code: int | None
    elapsed_ms: float
    passed: bool
    assertions: list[AssertionResult] = field(default_factory=list)
    error: str | None = None
    response_preview: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _json_path(data: Any, path: str) -> Any:
    """Resolve a simple dotted JSON path, supporting numeric list indexes."""
    current = data
    for part in path.split("."):
        if isinstance(current, list) and part.isdigit():
            current = current[int(part)]
        elif isinstance(current, dict) and part in current:
            current = current[part]
        else:
            raise KeyError(path)
    return current


def evaluate_assertions(response: httpx.Response, checks: list[dict[str, Any]]) -> list[AssertionResult]:
    results: list[AssertionResult] = []
    for check in checks:
        kind = check.get("type")
        expected = check.get("expected")
        name = str(check.get("name") or kind or "assertion")
        try:
            if kind == "status":
                actual = response.status_code
                passed = actual == expected
            elif kind == "header":
                key = str(check["key"])
                actual = response.headers.get(key)
                passed = actual == expected
            elif kind == "json":
                actual = _json_path(response.json(), str(check["path"]))
                passed = actual == expected
            elif kind == "json_type":
                actual = type(_json_path(response.json(), str(check["path"]).__str__())).__name__
                passed = actual == expected
            elif kind == "contains":
                actual = check.get("value", "") in response.text
                passed = bool(actual)
                expected = True
            else:
                raise ValueError(f"Unsupported assertion type: {kind}")
            results.append(AssertionResult(name, bool(passed), expected, actual,
                                           "passed" if passed else "value did not match"))
        except (KeyError, ValueError, json.JSONDecodeError, TypeError, IndexError) as exc:
            results.append(AssertionResult(name, False, expected, None, str(exc)))
    return results


def execute_request(test: dict[str, Any], *, timeout: float = 10.0,
                    verify_tls: bool = True) -> TestResult:
    method = str(test.get("method", "GET")).upper()
    url = str(test.get("url", ""))
    name = str(test.get("name") or f"{method} {url}")
    started = time.perf_counter()
    try:
        response = httpx.request(
            method,
            url,
            params=test.get("params"),
            headers=test.get("headers"),
            json=test.get("json"),
            content=test.get("body"),
            timeout=timeout,
            follow_redirects=bool(test.get("follow_redirects", True)),
            verify=verify_tls,
        )
        elapsed = (time.perf_counter() - started) * 1000
        assertions = evaluate_assertions(response, test.get("assertions", []))
        passed = response.is_success and all(item.passed for item in assertions)
        preview = response.text[:500]
        return TestResult(name, method, str(response.url), response.status_code,
                          round(elapsed, 2), passed, assertions, None, preview)
    except httpx.HTTPError as exc:
        elapsed = (time.perf_counter() - started) * 1000
        return TestResult(name, method, url, None, round(elapsed, 2), False,
                          error=f"{type(exc).__name__}: {exc}")
