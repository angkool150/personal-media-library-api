"""Export the live FastAPI OpenAPI specification to docs/openapi.json and docs/openapi.yaml."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

# Ensure project root is importable when running `python scripts/export_openapi.py`
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.main import app  # noqa: E402


def main() -> None:
    """Write formatted JSON and YAML OpenAPI specification files into docs/."""
    docs_dir = PROJECT_ROOT / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)

    schema = app.openapi()

    json_path = docs_dir / "openapi.json"
    yaml_path = docs_dir / "openapi.yaml"

    json_path.write_text(json.dumps(schema, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    yaml_path.write_text(yaml.safe_dump(schema, sort_keys=False, allow_unicode=True), encoding="utf-8")

    print(f"Exported OpenAPI specs:\n - {json_path}\n - {yaml_path}")


if __name__ == "__main__":
    main()
