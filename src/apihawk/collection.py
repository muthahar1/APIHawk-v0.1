"""Load APIHawk test collections from JSON or YAML."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml


def load_collection(path: str | Path) -> list[dict[str, Any]]:
    file_path = Path(path)
    raw = file_path.read_text(encoding="utf-8")
    if file_path.suffix.lower() == ".json":
        data = json.loads(raw)
    elif file_path.suffix.lower() in {".yaml", ".yml"}:
        data = yaml.safe_load(raw)
    else:
        raise ValueError("Collection must be a .json, .yaml or .yml file")
    if isinstance(data, dict):
        tests = data.get("tests")
    else:
        tests = data
    if not isinstance(tests, list) or not all(isinstance(item, dict) for item in tests):
        raise ValueError("Collection must contain a list of test objects (or a 'tests' list)")
    for index, test in enumerate(tests, start=1):
        if not isinstance(test.get("url"), str) or not test["url"].startswith(("http://", "https://")):
            raise ValueError(f"Test {index} must have an absolute http:// or https:// URL")
    return tests
