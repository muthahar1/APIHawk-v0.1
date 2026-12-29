import httpx

from apihawk.core import evaluate_assertions


def make_response():
    request = httpx.Request("GET", "https://example.test/items")
    return httpx.Response(200, headers={"content-type": "application/json", "x-version": "1"},
                          json={"items": [{"id": 7, "name": "hawk"}], "ok": True}, request=request)


def test_status_assertion_passes():
    results = evaluate_assertions(make_response(), [{"type": "status", "expected": 200}])
    assert results[0].passed


def test_json_path_assertion_passes():
    results = evaluate_assertions(make_response(), [
        {"type": "json", "path": "items.0.id", "expected": 7}
    ])
    assert results[0].passed


def test_header_assertion_fails_with_actual_value():
    results = evaluate_assertions(make_response(), [
        {"type": "header", "key": "x-version", "expected": "2"}
    ])
    assert not results[0].passed
    assert results[0].actual == "1"


def test_missing_json_path_fails_cleanly():
    results = evaluate_assertions(make_response(), [
        {"type": "json", "path": "missing.key", "expected": "x"}
    ])
    assert not results[0].passed
