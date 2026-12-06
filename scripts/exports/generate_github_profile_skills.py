#!/usr/bin/env python3
"""Generates the "Technical Skills" section of the eneamanzi/eneamanzi GitHub
profile README from data/80-skills.json - fully automatic, nothing hand-picked:
for every keyword, if a matching skillicons.dev icon exists it's rendered as
an icon, otherwise the keyword's own text is printed instead. Nothing is ever
silently dropped.

skillicons_catalog.txt is a snapshot of the real icon names available at
https://github.com/tandpfun/skill-icons (fetched once, checked in - refresh it
by hand if you want newly-added upstream icons to be picked up).

Not part of the automated pipeline - run by hand, locally, and paste the
result into eneamanzi/eneamanzi's README.md yourself (that's a normal repo
you own, so pushing to it isn't a ToS problem like LinkedIn - this stays a
manual copy/paste step simply because the file also has hand-curated prose
around this section that a script shouldn't overwrite).

Usage: python3 scripts/exports/generate_github_profile_skills.py
"""

import os
import re
import sys
from pathlib import Path

# Puts scripts/ on the import path so the shared `cvdata` package (validated
# loading of data/*.json) is importable when this file is run directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cvdata import load  # noqa: E402

CATALOG_PATH = os.path.join(os.path.dirname(__file__), "skillicons_catalog.txt")


def normalize(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


# Real abbreviations that stripping spaces/punctuation can't derive on its
# own (e.g. "Visual Studio Code" has no substring relationship to "VSCode"
# at all - it's an abbreviation, not a concatenation) - a tiny, explicit
# exception list, not a curation choice about which skills to show.
ALIASES = {
    "visualstudiocode": "vscode",
}


def load_catalog():
    with open(CATALOG_PATH, encoding="utf-8") as f:
        names = [line.strip() for line in f if line.strip()]
    # normalized form -> the real catalog name (lowercased, as skillicons.dev's
    # own URL query param expects, e.g. "NodeJS" -> "nodejs")
    catalog = {normalize(name): name.lower() for name in names}
    catalog.update(ALIASES)
    return catalog


def strip_md(s):
    s = re.sub(r"\*\*(.*?)\*\*", r"\1", s)
    s = re.sub(r"\*(.*?)\*", r"\1", s)
    return s


def match_icons(keyword_text, catalog):
    """Splits the keyword on delimiters (keeping dotted names like "Node.js"
    intact) and returns every token that matches a real icon - a compound
    keyword like "Web (HTML, JavaScript/Node.js)" yields multiple icons.
    Also tries the whole phrase as one token first, for multi-word names
    (via ALIASES) that don't match word-by-word, like "Visual Studio Code"."""
    whole = catalog.get(normalize(keyword_text))
    if whole:
        return [whole]

    tokens = re.split(r"[(),/]|\s+", keyword_text)
    found = []
    for token in tokens:
        token = token.strip()
        if not token:
            continue
        icon = catalog.get(normalize(token))
        if icon and icon not in found:
            found.append(icon)
    return found


def build():
    catalog = load_catalog()
    skills = load("80-skills.json")

    lines = []
    for category in skills:
        name = category["name"]
        icons = []
        text_only = []
        for kw in category["keywords"]:
            text = strip_md(kw)
            found = match_icons(text, catalog)
            if found:
                icons.extend(i for i in found if i not in icons)
            else:
                text_only.append(text)

        lines.append(f"### {name}")
        if icons:
            lines.append('<p align="left">')
            lines.append(f'  <img src="https://skillicons.dev/icons?i={",".join(icons)}" alt="{name}" />')
            lines.append("</p>")
        for item in text_only:
            lines.append(f"- {item}")
        lines.append("")

    return "\n".join(lines)


def main():
    print(build())


if __name__ == "__main__":
    main()
