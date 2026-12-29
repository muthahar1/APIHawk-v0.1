"""Report writers."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .core import TestResult


def write_json(results: list[TestResult], destination: str | Path) -> None:
    payload: dict[str, Any] = {
        "tool": "APIHawk", "version": "0.1.0",
        "summary": {"total": len(results), "passed": sum(r.passed for r in results),
                    "failed": sum(not r.passed for r in results)},
        "results": [result.to_dict() for result in results],
    }
    Path(destination).write_text(json.dumps(payload, indent=2), encoding="utf-8")


def write_html(results: list[TestResult], destination: str | Path) -> None:
    rows = []
    for result in results:
        status = "PASS" if result.passed else "FAIL"
        detail = result.error or "; ".join(
            f"{a.name}: {'passed' if a.passed else a.message}" for a in result.assertions
        ) or result.response_preview
        rows.append(f"<tr><td>{status}</td><td>{result.name}</td><td>{result.status_code or '—'}</td>"
                    f"<td>{result.elapsed_ms:.2f} ms</td><td><code>{detail}</code></td></tr>")
    passed = sum(r.passed for r in results)
    html = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>APIHawk report</title><style>body{font:15px system-ui;background:#10151d;color:#e8eef5;margin:40px}h1{color:#7dd3fc}table{border-collapse:collapse;width:100%;background:#18212d}th,td{text-align:left;padding:13px;border-bottom:1px solid #344255}th{color:#9fb3c8}.PASS{color:#86efac}.FAIL{color:#fca5a5}code{white-space:pre-wrap;overflow-wrap:anywhere}</style>
<body><h1>APIHawk report</h1><p>""" + f"{passed} of {len(results)} tests passed" + """</p><table><thead><tr><th>Result</th><th>Test</th><th>Status</th><th>Time</th><th>Details</th></tr></thead><tbody>""" + "".join(rows) + """</tbody></table></body></html>"""
    # Escape dynamic content before inserting it into HTML.
    from html import escape
    safe_rows = []
    for result in results:
        status = "PASS" if result.passed else "FAIL"
        detail = result.error or "; ".join(
            f"{a.name}: {'passed' if a.passed else a.message}" for a in result.assertions
        ) or result.response_preview
        safe_rows.append(f"<tr><td class='{status}'>{status}</td><td>{escape(result.name)}</td>"
                         f"<td>{result.status_code or '—'}</td><td>{result.elapsed_ms:.2f} ms</td>"
                         f"<td><code>{escape(detail)}</code></td></tr>")
    html = html.replace("".join(rows), "".join(safe_rows))
    Path(destination).write_text(html, encoding="utf-8")
