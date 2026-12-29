<div align="center">

# 🦅 APIHawk

**Find API problems before your users do.**

A lightweight, CLI-first HTTP API testing tool built with Python.

[![Tests](https://github.com/YOUR_USERNAME/apihawk/actions/workflows/tests.yml/badge.svg)](https://github.com/YOUR_USERNAME/apihawk/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

</div>

## Why APIHawk?

APIHawk helps developers make repeatable checks against HTTP APIs without needing a heavyweight GUI. Run a one-off request from your terminal, or define a reusable collection of requests and assertions in YAML or JSON.

## Features

- **CLI-first:** make requests and run collections from your terminal.
- **Useful assertions:** validate status codes, response headers, JSON values and text.
- **Authentication:** bearer tokens and custom headers.
- **Reports:** export collection results to JSON or standalone HTML.
- **Automation-friendly:** meaningful exit codes for CI pipelines.
- **Safe defaults:** TLS verification is enabled by default; no automatic crawling or destructive fuzzing.

> APIHawk 0.1 is an early release. OpenAPI-driven test generation, richer schema validation and environment profiles are planned, not yet implemented.

## Installation

Requires Python 3.10 or newer.

```bash
python -m pip install apihawk
```

For development from a clone:

```bash
git clone https://github.com/YOUR_USERNAME/apihawk.git
cd apihawk
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e '.[dev]'
```

## Quick start

Send a request:

```bash
apihawk request GET https://jsonplaceholder.typicode.com/posts/1
```

Send JSON with a bearer token:

```bash
# Set APIHAWK_TOKEN in your environment rather than committing secrets.
apihawk request POST https://api.example.com/v1/items \
  --bearer "$APIHAWK_TOKEN" \
  --json '{"name":"sample"}'
```

Add headers with `-H` / `--header`:

```bash
apihawk request GET https://api.example.com/health -H 'Accept: application/json'
```

## Reusable test collections

Create `api-tests.yaml`:

```yaml
tests:
  - name: Health endpoint
    method: GET
    url: https://api.example.com/health
    assertions:
      - type: status
        expected: 200
      - type: json
        path: status
        expected: ok
      - type: header
        key: content-type
        expected: application/json
```

Run it and save reports:

```bash
apihawk run api-tests.yaml --json-report results.json --html-report report.html
```

Supported assertion types in 0.1:

| Type | Required fields | Example |
|---|---|---|
| `status` | `expected` | `expected: 200` |
| `header` | `key`, `expected` | `key: content-type` |
| `json` | `path`, `expected` | `path: data.id` |
| `json_type` | `path`, `expected` | `expected: str` |
| `contains` | `value` | `value: healthy` |

JSON paths use dot notation and numeric list indexes, e.g. `results.0.id`.

## Exit codes

- `0`: all tests passed.
- `1`: one or more tests failed or the request failed.
- `2`: collection could not be loaded.

## Security and responsible use

Only test APIs you own or have explicit permission to assess. APIHawk sends the requests defined by you; it does not attempt to bypass authentication, exploit vulnerabilities, or discover targets. Keep tokens out of source control and prefer environment variables. TLS verification remains enabled unless you explicitly pass `--insecure`.

## Development

```bash
python -m pip install -e '.[dev]'
pytest
ruff check .
```

Contributions are welcome. Please open an issue before large changes so the approach can be discussed.

## Roadmap

- [x] One-off HTTP requests
- [x] YAML/JSON test collections
- [x] Status, header, JSON and text assertions
- [x] JSON and HTML reports
- [x] CI-friendly exit codes
- [ ] OpenAPI 3.x import and test generation
- [ ] Environment profiles and secret references
- [ ] Response JSON Schema validation
- [ ] Retry policies and latency thresholds
- [ ] PyPI release and documentation site

## License

MIT. See [LICENSE](LICENSE).
