#!/usr/bin/env python3
"""Validates every data/*.json file against scripts/cvdata/models.py and
prints ALL problems found (file -> path: message), not just the first one.

Runs automatically:
* in VS Code, as the first step of the LaTeX Workshop build recipe (Ctrl+S):
  if the data is invalid the PDF is not compiled;
* in CI, as the first step of both workflows.

Usage:
  python scripts/validate_data.py                  validate, exit 1 on errors
  python scripts/validate_data.py --write-schemas  also regenerate .vscode/schemas/
                                                   (run after editing models.py)
  python scripts/validate_data.py --check-schemas  exit 1 if .vscode/schemas/ is
                                                   out of date, or a data file is not
                                                   mapped in .vscode/settings.json
                                                   ("json.schemas") - used by CI
"""

import json
import sys

from cvdata.loader import REPO_ROOT, json_schemas, validate_all

SCHEMA_DIR = REPO_ROOT / ".vscode" / "schemas"


def _schema_files() -> dict:
    return {
        SCHEMA_DIR / filename.replace(".json", ".schema.json"): json.dumps(schema, indent=2, ensure_ascii=False) + "\n"
        for filename, schema in json_schemas().items()
    }


def write_schemas() -> None:
    SCHEMA_DIR.mkdir(parents=True, exist_ok=True)
    for path, content in _schema_files().items():
        path.write_text(content, encoding="utf-8", newline="\n")
    print(f"Wrote JSON Schemas to {SCHEMA_DIR.relative_to(REPO_ROOT).as_posix()}/")


def schemas_out_of_date() -> list[str]:
    stale = []
    for path, content in _schema_files().items():
        current = path.read_text(encoding="utf-8").replace("\r\n", "\n") if path.is_file() else None
        if current != content:
            stale.append(path.relative_to(REPO_ROOT).as_posix())
    return stale


def schemas_not_mapped() -> list[str]:
    """Data files whose schema is not wired into VS Code (json.schemas in
    .vscode/settings.json) - their editor checks would silently be missing."""
    settings = (REPO_ROOT / ".vscode" / "settings.json").read_text(encoding="utf-8")
    return [
        f'"/data/{filename}" -> "./.vscode/schemas/{filename.replace(".json", ".schema.json")}"'
        for filename in json_schemas()
        if f'"/data/{filename}"' not in settings or f'schemas/{filename.replace(".json", ".schema.json")}"' not in settings
    ]


def main() -> int:
    if "--write-schemas" in sys.argv:
        write_schemas()

    if "--check-schemas" in sys.argv:
        stale = schemas_out_of_date()
        if stale:
            print("JSON Schemas out of date (run: python scripts/validate_data.py --write-schemas):")
            for s in stale:
                print(f"  {s}")
            return 1
        unmapped = schemas_not_mapped()
        if unmapped:
            print('Data files missing from "json.schemas" in .vscode/settings.json (add one entry each):')
            for u in unmapped:
                print(f"  {u}")
            return 1

    errors = validate_all()
    if errors:
        print(f"DATA VALIDATION FAILED - {len(errors)} problem(s):\n")
        for e in errors:
            print(f"  {e}")
        print("\nNothing was built. Fix the data/ files above and try again.")
        return 1
    print("data/ OK - all files valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
