"""Reads data/*.json and validates it against cvdata.models.

Two entry points:
* validate_all() -> list of human-readable error strings (empty = all good),
  used by validate_data.py (VS Code build recipe, CI).
* load(filename) -> the file's parsed JSON, already validated, without the
  entries marked "hidden": true; used by every
  script (build_website.py, exports) instead of a raw json.load, so none can ever
  run on malformed data. It returns the plain parsed JSON (dicts/lists), not
  model instances, so the scripts keep their simple dict access.
"""

import json
from pathlib import Path
from typing import Any

from pydantic import TypeAdapter, ValidationError
from pydantic_core import ErrorDetails

from .models import FILE_MODELS, PATTERN_HINTS, REPO_ROOT, cross_file_errors

DATA_DIR = REPO_ROOT / "data"


class DataError(Exception):
    """Raised by load() when a data file is missing, malformed or invalid."""


def _format_loc(loc: tuple) -> str:
    out = ""
    for part in loc:
        # Pydantic adds internal markers for Annotated/function validators
        # (e.g. "function-after[...]") - not useful to a human, skip them.
        if isinstance(part, str) and ("[" in part or part.startswith("function-")):
            continue
        out += f"[{part}]" if isinstance(part, int) else f".{part}"
    return out.lstrip(".") or "(file)"


def _format_error(filename: str, err: ErrorDetails) -> str:
    where = f"data/{filename} -> {_format_loc(err['loc'])}"
    if err["type"] == "extra_forbidden":
        msg = "unknown field (typo? it would be ignored by every output)"
    elif err["type"] == "missing":
        msg = "required field is missing"
    elif err["type"] == "too_short" and isinstance(err["input"], list):
        msg = "cannot be empty - this section is required (see Required[...] in scripts/cvdata/models.py)"
    elif err["type"] == "string_too_short":
        msg = "cannot be an empty string - this field is required"
    elif err["type"] == "string_pattern_mismatch":
        hint = PATTERN_HINTS.get(err["ctx"]["pattern"], f"does not match {err['ctx']['pattern']}")
        msg = f"wrong format {err['input']!r} - {hint}"
    else:
        msg = err["msg"].removeprefix("Value error, ")
    return f"{where}: {msg}"


def _check_file(filename: str) -> tuple[object, list[str]]:
    path = DATA_DIR / filename
    if not path.is_file():
        return None, [f"data/{filename}: file not found"]
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return None, [f"data/{filename}:{e.lineno}:{e.colno}: invalid JSON - {e.msg}"]
    try:
        TypeAdapter(FILE_MODELS[filename]).validate_python(raw)
    except ValidationError as e:
        return raw, [_format_error(filename, err) for err in e.errors()]
    return raw, []


def validate_all() -> list[str]:
    errors: list[str] = []
    parsed = {}
    for filename in FILE_MODELS:
        raw, file_errors = _check_file(filename)
        errors += file_errors
        parsed[filename] = raw
    # References between files (e.g. a presentation -> its publication) are
    # only checked once every file is valid on its own.
    if not errors:
        errors += cross_file_errors(parsed)
    for path in sorted(DATA_DIR.glob("*.json")):
        if path.name not in FILE_MODELS:
            errors.append(
                f"data/{path.name}: unknown data file - nothing reads it. "
                "Register it in scripts/cvdata/models.py (FILE_MODELS) and in the consumers."
            )
    return errors


def load(filename: str, include_hidden: bool = False) -> Any:
    """The file's validated JSON. Entries marked "hidden": true are left out
    unless include_hidden (needed to look up a hidden entry that something else
    refers to, e.g. the paper behind a presentation). "hideIn" is not applied
    here: it only concerns the PDF variants, and the website shows everything."""
    if filename not in FILE_MODELS:
        raise DataError(f"data/{filename} is not a registered data file (see FILE_MODELS)")
    raw, errors = _check_file(filename)
    if errors:
        raise DataError("Invalid data - fix these first:\n  " + "\n  ".join(errors))
    if isinstance(raw, list) and not include_hidden:
        raw = [entry for entry in raw if not entry.get("hidden")]
    return raw


def json_schemas() -> dict[str, dict]:
    """filename -> JSON Schema, for VS Code's json.schemas setting."""
    schemas = {}
    for filename, model in FILE_MODELS.items():
        schema = TypeAdapter(model).json_schema()
        schema["$comment"] = "AUTO-GENERATED from scripts/cvdata/models.py by validate_data.py --write-schemas. Do not edit."
        schemas[filename] = schema
    return schemas
