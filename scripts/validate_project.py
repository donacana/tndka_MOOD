from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def validate_python() -> list[str]:
    errors = []
    for path in ROOT.rglob("*.py"):
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            errors.append(f"Python syntax: {path.relative_to(ROOT)}: {exc}")
    return errors


def validate_json() -> list[str]:
    errors = []
    for path in ROOT.rglob("*.json"):
        if "node_modules" in path.parts:
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"JSON syntax: {path.relative_to(ROOT)}: {exc}")
    return errors


def validate_required_files() -> list[str]:
    required = [
        ".env.example",
        "docker-compose.yml",
        "backend/app/main.py",
        "frontend/src/App.jsx",
        "n8n/workflows/mood-curator.json",
        "README.md",
    ]
    return [f"Missing: {item}" for item in required if not (ROOT / item).exists()]


def main() -> int:
    errors = validate_python() + validate_json() + validate_required_files()
    if errors:
        print("VALIDATION FAILED")
        for error in errors:
            print(f"- {error}")
        return 1
    print("VALIDATION PASSED")
    print("- Python syntax OK")
    print("- JSON syntax OK")
    print("- Required files present")
    return 0


if __name__ == "__main__":
    sys.exit(main())
