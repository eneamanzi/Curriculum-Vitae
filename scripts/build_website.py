#!/usr/bin/env python3
"""Builds the three files the website (eneamanzi.github.io) gets from this repo:

  resume.json  -> assets/json/resume.json   the /cv/ page (JSON Resume format)
  socials.yml  -> _data/socials.yml         email, LinkedIn/GitHub, CV PDF link
  papers.bib   -> _bibliography/papers.bib  the /publications/ page

The data is read through cvdata.load(), so it is already validated: this
script never runs on malformed data. Run by CI (build-and-publish.yml); run it
by hand to inspect exactly what would be pushed.

Usage: python scripts/build_website.py <output-dir>
"""

import json
import re
import sys
from pathlib import Path

from cvdata import dates, load
from cvdata.models import read_bibtex

GENERATED_BY = "scripts/build_website.py in the Curriculum-Vitae repo"

# Same wording as the PDF (STATUS_LABELS / PRESENTATION_LABELS in
# commons/lua_data_loader.tex) - keep them in sync.
STATUS_PREFIX = {"submitted": "Submitted to ", "accepted": "Accepted at ", "published": ""}
PRESENTATION_LABELS = {"oral": "Oral presentation", "poster": "Poster presentation", "invited": "Invited talk"}


# ==========================================================================
# Helpers
# ==========================================================================


def iso_date(mm_yyyy: str) -> str:
    """ "12/2025" -> "2025-12-01": the site's Liquid templates take the year with
    `| split: '-' | first`, so the CV page shows "2025 - 2026" badges."""
    mm, yyyy = mm_yyyy.split("/")
    return f"{yyyy}-{mm}-01"


def strip_md(s: str) -> str:
    """Removes **bold** / *italic* markers - only for skills keywords, the one
    field the site's skills.liquid does not run through markdownify."""
    return re.sub(r"\*(.*?)\*", r"\1", re.sub(r"\*\*(.*?)\*\*", r"\1", s))


# ==========================================================================
# resume.json (JSON Resume)
# ==========================================================================


def build_basics() -> dict:
    p = load("10-personal.json")
    return {
        "name": f"{p['name']} {p['surname']}",
        "label": p["websiteLabel"],
        "image": "",
        "email": p["email"],
        "phone": p["phone"],
        "summary": p["summary"],
        "location": {
            "address": "",
            "postalCode": "",
            "city": p["location"]["city"],
            "countryCode": p["location"]["countryCode"],
            "region": p["location"]["region"],
        },
        # Profiles without a URL (e.g. WhatsApp) are PDF-only.
        "profiles": [
            {"network": prof["network"], "username": prof["username"], "url": prof["url"]}
            for prof in p["profiles"]
            if prof["url"]
        ],
    }


def build_education() -> list:
    entries = []
    for edu in load("20-education.json"):
        in_progress = not edu.get("endDate")
        highlights = []
        if edu.get("thesis"):
            # Same labels as the PDF (print_education in commons/lua_data_loader.tex).
            label = "Research topic" if in_progress else "Thesis"
            highlights.append(f"{label}: {edu['thesis']['title']}")
            highlights.append(f"Supervisors: {edu['thesis']['supervisors']}")
        if edu.get("score"):
            highlights.append(edu["score"])
        # endDate/score are omitted (not "") when absent: the site's education.liquid
        # shows "Present" only when endDate is missing.
        entries.append(
            {
                "institution": edu["institution"],
                "location": edu["location"],
                "area": edu["area"],
                "studyType": edu["studyType"],
                "startDate": iso_date(edu["startDate"]),
                **({} if in_progress else {"endDate": iso_date(edu["endDate"])}),
                # The site shows just the grade: drop the "Final Grade: " label.
                **({"score": re.sub(r"^Final Grade:\s*", "", edu["score"])} if edu.get("score") else {}),
                "courses": [],
                "highlights": highlights,
            }
        )
    return entries


def build_work() -> list:
    return [
        {
            "name": w["name"],
            "position": w["position"],
            "location": w["location"],
            "startDate": iso_date(w["startDate"]),
            "endDate": iso_date(w["endDate"]),
            "summary": w["summary"],
            "highlights": w["highlights"],
        }
        for w in load("30-work.json")
    ]


def build_research() -> list:
    # Not a JSON Resume section: rendered by the site's local override
    # _includes/cv/render.liquid + research.liquid.
    return [
        {
            "name": r["name"],
            "location": r["location"],
            "startDate": iso_date(r["startDate"]),
            "endDate": iso_date(r["endDate"]),
            "summary": r["summary"],
            "highlights": r["highlights"],
        }
        for r in load("40-research.json")
    ]


def build_projects() -> list:
    return [
        {
            "name": proj["name"],
            # projects.liquid has no field for the course/context line: folded in here.
            "summary": f"{proj['course']}\n\n{proj['description']}",
            "highlights": proj["highlights"],
            "keywords": proj.get("keywords", []),
            # Not used by the CV page; read by the website's project-page scaffolder
            # (scripts/scaffold_project_pages.py there): clean structured fields, a
            # stable `id` to match existing pages on, and the display order.
            "course": proj["course"],
            "category": proj["category"],
            "id": proj["id"],
            "importance": proj["importance"],
        }
        for proj in load("50-projects.json")
    ]


def build_publications() -> list:
    return [
        {
            "title": pub["title"],
            "publisher": f"{STATUS_PREFIX[pub['status']]}{pub['venue']}",
            "releaseDate": pub["year"],
            "summary": f"**{pub['authors']}**\n\n{pub['abstract']}",
        }
        for pub in load("60-publications.json")
    ]


def presentation_when(pres: dict) -> str:
    """Exact days when known ("10–12 Nov 2026"), otherwise month and year ("Nov 2026")."""
    y, m, _ = dates.parse(pres["startDate"])
    return dates.day_range(pres["startDate"], pres.get("endDate")) or f"{dates.MONTHS[m - 1]} {y}"


def presentation_title(pres: dict, pubs_by_id: dict) -> str:
    # A talk about a paper reuses the paper's title (validation guarantees the id exists).
    return pubs_by_id[pres["publication"]]["title"] if pres.get("publication") else pres["title"]


def build_presentations() -> list:
    # Not a JSON Resume section: rendered by the site's local override
    # _includes/cv/render.liquid + presentations.liquid. Same content as the PDF.
    # include_hidden: a talk can be shown even if its paper's own entry is hidden.
    pubs_by_id = {pub["id"]: pub for pub in load("60-publications.json", include_hidden=True)}
    return [
        {
            "title": presentation_title(pres, pubs_by_id),
            "event": pres["event"],
            "location": pres["location"],
            "date": dates.to_iso(pres["startDate"]),
            "details": f"{PRESENTATION_LABELS[pres['type']]} • {presentation_when(pres)}",
        }
        for pres in load("65-presentations.json")
    ]


def build_certificates() -> list:
    # data/68-training.json -> JSON Resume `certificates`, already rendered by the
    # site's certificates.liquid. `url` is omitted (not "") without a certificate
    # link: an empty string is truthy in Liquid and would render an empty link.
    entries = []
    for t in load("68-training.json"):
        entry = {"name": t["name"], "date": dates.to_iso(t["endDate"]), "issuer": t["provider"]}
        if t.get("certificateUrl"):
            entry["url"] = t["certificateUrl"]
        entries.append(entry)
    return entries


def build_skills(soft: bool) -> list:
    # "Soft Skills" is its own section everywhere (PDF too), so it is split out.
    return [
        {"name": s["name"], "level": "", "icon": "", "keywords": [strip_md(k) for k in s["keywords"]]}
        for s in load("80-skills.json")
        if (s["name"] == "Soft Skills") == soft
    ]


def build_resume() -> dict:
    # Key order follows the CV's presentation order; unused sections trail at the end.
    return {
        "_generated": (
            f"AUTO-GENERATED by {GENERATED_BY}. Do not edit this file directly - it is "
            "overwritten on every push to data/**. Edit data/*.json there instead."
        ),
        "basics": build_basics(),
        "education": build_education(),
        "work": build_work(),
        "research": build_research(),
        "projects": build_projects(),
        "publications": build_publications(),
        "presentations": build_presentations(),
        "languages": [
            {"language": lang["language"], "fluency": lang["fluency"], "icon": ""} for lang in load("70-languages.json")
        ],
        "skills": build_skills(soft=False),
        "softSkills": build_skills(soft=True),
        "volunteer": [],
        "awards": [],
        "certificates": build_certificates(),
        "interests": [],
        "references": [],
    }


# ==========================================================================
# socials.yml (jekyll-socials)
# ==========================================================================

# Site convention (same path as _pages/cv.md's cv_pdf), not a CV fact.
CV_PDF_PATH = "/assets/pdf/cv.pdf"


def build_socials() -> str:
    p = load("10-personal.json")
    # Both networks are guaranteed present by the validation (Personal in models.py).
    username = {prof["network"]: prof["username"] for prof in p["profiles"]}
    return f"""\
# AUTO-GENERATED by {GENERATED_BY}.
# Do not edit cv_pdf/email/linkedin_username/github_username directly here -
# they are overwritten on every push to data/10-personal.json. Edit that file
# instead. The commented-out fields below have no CV equivalent and are safe
# to uncomment/edit by hand.
#
# this file contains the social media links and usernames of the author
# the socials will be displayed in the order they are defined here
# for more information, please refer to the documentation of jekyll-socials plugin: https://github.com/george-gca/jekyll-socials
cv_pdf: {CV_PDF_PATH} # path to your CV PDF file
email: {p["email"]} # your email address
linkedin_username: {username["LinkedIn"]} # your linkedin username
github_username: {username["GitHub"]} # your github username
# inspirehep_id: 1010907 # Inspire HEP author ID
# rss_icon: true # comment this line to hide the RSS icon (disabled: blog is off, feed would be empty)
# scholar_userid: qc6CJjYAAAAJ # your Google Scholar ID
# wechat_qr: # filename of your wechat qr-code saved as an image (e.g., wechat-qr.png if saved to assets/img/wechat-qr.png)
# whatsapp_number: # your WhatsApp number (full phone number in international format. Omit any zeroes, brackets, or dashes when adding the phone number in international format.)
# custom_social: # can be any name here other than the ones already defined in the jekyll-socials plugin
#   logo: https://www.alberteinstein.com/wp-content/uploads/2024/03/cropped-favicon-192x192.png # can be png, svg, jpg
#   title: Custom Social
#   url: https://www.alberteinstein.com/
"""


# ==========================================================================
# papers.bib (jekyll-scholar)
# ==========================================================================

# IMPORTANT: no `%`-commented BibTeX-shaped example (a fake `@type{key, ...}`
# block) in this header, however harmless it looks: bibtex-ruby (via
# jekyll-scholar) does NOT treat it as inert and the whole Jekyll build crashes
# with a BibTeX::ParseError. Verified on a real build - see CUSTOMIZATIONS.md >
# Publications in the website repo.
BIB_HEADER = f"""\
% AUTO-GENERATED by {GENERATED_BY}.
% Do not add real entries directly here - they are overwritten on every push
% to data/. Add them there instead: data/60-publications.json + data/bibtex/<id>.bib.
%
% Extra fields the website's bib.liquid layout understands, beyond the
% standard BibTeX ones (title/author/year/journal/booktitle/school/month/
% note/location) - add any of these directly inside a publication's
% data/bibtex/<id>.bib file when you have the real value for it.
% None of these are required - the site just skips whatever is missing.
%   abbr              - short venue label shown as a colored badge (needs a matching entry in the website's _data/venues.yml)
%   abstract          - "Abs" button revealing the abstract text (already handled automatically, see above)
%   preview           - filename (in assets/img/publication_preview/) or URL of a preview image shown next to the entry
%   award / award_name - "Awarded"/award-name button + expandable box with markdown text
%   doi               - "DOI" button linking to doi.org/<value>
%   arxiv             - "arXiv" button linking to the arXiv abstract page
%   hal               - "HAL" button (French HAL open archive)
%   bibtex_show       - "Bib" button revealing the raw BibTeX text
%   html              - "HTML" button (local file under assets/html/, or external URL)
%   pdf               - "PDF" button (local file under assets/pdf/, or external URL)
%   supp              - "Supp" button, supplementary material (local assets/pdf/ or external URL)
%   poster / slides   - "Poster"/"Slides" buttons (local assets/pdf/ or external URL)
%   video             - "Video" button (embedded player if enable_video_embedding is on in _config.yml, else opens the link)
%   blog              - "Blog" button linking to a blog post about the paper
%   code              - "Code" button linking to a code repository
%   website           - "Website" button linking to a project website
%   altmetric / dimensions / google_scholar_id / inspirehep_id - citation-metric badges (need the real external ID)
%   eprint / pmid / isbn - fallback identifiers used by the altmetric/dimensions badges
%   annotation        - small (i) info icon with a popover note
%   additional_info   - free markdown text appended after the venue/year line (already handled automatically: "Oral presentation at <event>, ..." from data/65-presentations.json)
%   selected          - also show this paper in the "selected publications" list on the About page (also requires selected_papers: true in the website's _pages/about.md)
"""


def inject_fields(bibtex: str, fields: dict) -> str:
    """Inserts `name = {value},` lines right after the opening `@type{key,` line,
    leaving the hand-written/publisher citation text itself untouched. A field
    is skipped if its value is empty or the citation already has it."""
    first_line, rest = bibtex.split("\n", 1)
    lines = [
        f"  {name} = {{{value}}},"
        for name, value in fields.items()
        if value and not re.search(rf"^\s*{re.escape(name)}\s*=", bibtex, re.MULTILINE)
    ]
    return first_line + "\n" + "\n".join(lines) + "\n" + rest if lines else bibtex


def presentation_notes() -> dict:
    """publication id -> "Oral presentation at <event>, <location>, 10–12 Nov 2026",
    so a paper's entry on the site says where it was presented."""
    notes: dict[str, list[str]] = {}
    for pres in load("65-presentations.json"):
        if not pres.get("publication"):
            continue
        notes.setdefault(pres["publication"], []).append(
            f"{PRESENTATION_LABELS[pres['type']]} at {pres['event']}, {pres['location']}, {presentation_when(pres)}"
        )
    return {pub_id: "; ".join(n) for pub_id, n in notes.items()}


def build_papers_bib() -> str:
    notes = presentation_notes()
    entries = [
        inject_fields(
            read_bibtex(pub["id"]),
            {"abbr": pub.get("venueAbbr"), "abstract": pub["abstract"], "additional_info": notes.get(pub["id"])},
        )
        for pub in load("60-publications.json")
    ]
    return BIB_HEADER + "\n" + "\n\n".join(entries) + "\n"


# ==========================================================================


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/build_website.py <output-dir>", file=sys.stderr)
        return 1
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    files = {
        "resume.json": json.dumps(build_resume(), indent=2, ensure_ascii=False) + "\n",
        "socials.yml": build_socials(),
        "papers.bib": build_papers_bib(),
    }
    for name, content in files.items():
        (out / name).write_text(content, encoding="utf-8", newline="\n")
        print(f"Wrote {(out / name).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
