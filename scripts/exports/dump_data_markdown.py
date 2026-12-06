#!/usr/bin/env python3
"""Dumps every data/*.json file, in filename order (which is render order,
see the numeric prefixes), as a single Markdown reference document. Nothing
is hand-picked or curated per domain: the whole JSON structure of every file
is walked and rendered
generically (keys as labels, lists as items), so a field added to any data
file later shows up here automatically - nothing is ever silently left out.

Not part of the automated pipeline - run by hand, locally, whenever you want
a single reference document to read/copy pieces from (e.g. filling out a
LinkedIn/Indeed profile by hand). Output is real Markdown - **bold**/*italic*
already in the source JSON is passed through as-is, untouched, since a
Markdown viewer renders it correctly; nothing here is stripped or reworded.

Usage: python3 scripts/exports/dump_data_markdown.py [output-path]
       (defaults to cv_dump_linkedin.md at the repo root if omitted)
"""

import os
import sys
from pathlib import Path

# Puts scripts/ on the import path so the shared `cvdata` package (validated
# loading of data/*.json) is importable when this file is run directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cvdata import DATA_DIR, load  # noqa: E402

DEFAULT_OUTPUT = os.path.join(DATA_DIR.parent, "cv_dump_linkedin.md")


def render_value(value, indent=""):
    if isinstance(value, dict):
        lines = []
        for key, val in value.items():
            if isinstance(val, (dict, list)):
                lines.append(f"{indent}- **{key}:**\n{render_value(val, indent + '  ')}")
            else:
                lines.append(f"{indent}- **{key}:** {val}")
        return "\n".join(lines)

    if isinstance(value, list):
        if not value:
            return f"{indent}_(none)_"
        lines = []
        for i, item in enumerate(value, start=1):
            if isinstance(item, dict):
                # Numbered marker so consecutive dict entries (e.g. multiple
                # "profiles") don't visually run together into one another.
                lines.append(f"{indent}- **#{i}**")
                lines.append(render_value(item, indent + "  "))
            elif isinstance(item, list):
                lines.append(render_value(item, indent))
            else:
                lines.append(f"{indent}- {item}")
        return "\n".join(lines)

    return str(value)


def render_file(path):
    data = load(path.name)

    lines = [f"## {path.name}", ""]
    if isinstance(data, list):
        for i, entry in enumerate(data, start=1):
            lines.append(f"### Entry {i}")
            lines.append(render_value(entry))
            lines.append("")
    else:
        lines.append(render_value(data))
        lines.append("")
    return "\n".join(lines)


def build():
    paths = sorted(DATA_DIR.glob("*.json"))
    return "\n---\n\n".join(render_file(path) for path in paths) + "\n"


def main():
    output_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUTPUT
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(build())
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
