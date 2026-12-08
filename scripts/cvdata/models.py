r"""Pydantic models for the INPUT data in data/*.json - the single source of truth.

Every consumer (the LaTeX/Lua loader, build_website.py, the exports)
reads these files, so they are validated here, once, before anything is built:

* extra="forbid" everywhere: a field that is not declared here (typically a
  typo, e.g. "hihglights") is an error instead of being silently ignored by
  every consumer. Keep this file in sync with what the consumers actually
  read - a field declared here but read by nobody defeats the purpose.
* Field descriptions show up as hover text in VS Code, via the JSON Schemas
  generated from these models (see validate_data.py --write-schemas).

Required vs optional - two levels, both decided ONLY here:
* Fields: every field is REQUIRED (and, for text, non-empty) unless it is
  declared with a default (`= None` / `default_factory=...`). Making a field
  optional is therefore always an explicit, visible choice in this file.
* Sections: a data file whose model is `Required[...]` must contain at least
  one entry; the others may be an empty list `[]`, in which case the PDF
  simply omits that section (see \cvsection in commons/lua_data_loader.tex).

Cross-entry checks (unique ids, ...) live in validators on the list types at
the bottom of this file, so they are part of the generated JSON Schema's
documentation only as text - VS Code cannot enforce them, validate_data.py does.
"""

import re
from pathlib import Path
from typing import Annotated, Any, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, model_validator

from . import dates

REPO_ROOT = Path(__file__).resolve().parents[2]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


# --------------------------------------------------------------------------
# Reusable field types
# --------------------------------------------------------------------------


def _check_markdown_emphasis(s: str) -> str:
    """The Lua loader and the website convert **bold** / *italic* pairs; an
    unpaired marker would end up as a literal asterisk in the PDF."""
    if s.count("**") % 2:
        raise ValueError("unpaired '**' (bold marker) - every **bold** needs an opening and a closing '**'")
    if s.replace("**", "").count("*") % 2:
        raise ValueError("unpaired '*' (italic marker) - every *italic* needs an opening and a closing '*'")
    return s


NonEmptyStr = Annotated[str, StringConstraints(min_length=1)]
"""Plain non-empty string (names, ids, labels)."""

Text = Annotated[str, StringConstraints(min_length=1), AfterValidator(_check_markdown_emphasis)]
"""Free text that may contain Markdown emphasis (**bold**, *italic*)."""

# Format patterns, with the human-readable hint shown by validate_data.py when
# a value does not match (instead of the raw regex).
MONTH_YEAR_PATTERN = r"^(0[1-9]|1[0-2])/\d{4}$"
YEAR_PATTERN = r"^\d{4}$"
SLUG_PATTERN = r"^[a-z0-9]+(-[a-z0-9]+)*$"
EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
COUNTRY_CODE_PATTERN = r"^[A-Z]{2}$"
BIBTEX_KEY_PATTERN = r"^[A-Za-z0-9_:.-]+$"
URL_PATTERN = r"^https?://\S+$"
FLEX_DATE_PATTERN = r"^((0[1-9]|[12]\d|3[01])/)?(0[1-9]|1[0-2])/\d{4}$"

PATTERN_HINTS = {
    MONTH_YEAR_PATTERN: 'expected "MM/YYYY", e.g. "09/2024"',
    YEAR_PATTERN: 'expected a 4-digit year, e.g. "2026"',
    SLUG_PATTERN: 'expected a lowercase dash-separated slug, e.g. "apiguard-assurance"',
    EMAIL_PATTERN: "expected an email address",
    COUNTRY_CODE_PATTERN: 'expected a 2-letter uppercase country code, e.g. "IT"',
    BIBTEX_KEY_PATTERN: 'expected a BibTeX-style key (letters, digits, "_", ":", ".", "-"), e.g. "manzi2026itadata"',
    URL_PATTERN: 'expected a full URL starting with "http://" or "https://"',
    FLEX_DATE_PATTERN: 'expected "DD/MM/YYYY" (e.g. "10/11/2026"), or "MM/YYYY" if the exact days are not known',
}

MonthYear = Annotated[
    str,
    StringConstraints(pattern=MONTH_YEAR_PATTERN),
    Field(description='Month and year, "MM/YYYY" (e.g. "09/2024").'),
]


def _real_date(s: str) -> str:
    try:
        dates.parse(s)  # rejects impossible dates such as 31/02/2026
    except ValueError as e:
        raise ValueError(f"{s!r} is not a real date ({e})") from None
    return s


FlexDate = Annotated[
    str,
    StringConstraints(pattern=FLEX_DATE_PATTERN),
    AfterValidator(_real_date),
    Field(
        description='"DD/MM/YYYY" (e.g. "10/11/2026"), or "MM/YYYY" if the days are not known. '
        "The PDF date column shows month/year; exact days go on a separate line."
    ),
]

Highlights = Annotated[list[Text], Field(min_length=1, description="Bullet points (Markdown emphasis allowed).")]


def _month_index(mm_yyyy: str) -> int:
    mm, yyyy = mm_yyyy.split("/")
    return int(yyyy) * 12 + int(mm)


VariantName = Annotated[str, StringConstraints(pattern=SLUG_PATTERN)]
"""Name of a CV variant: the part of cv_<name>.tex after "cv_"."""


class Entry(Strict):
    """Base of every entry in a list file (education, work, projects, ...): the
    two switches that decide where an entry is printed. The data itself always
    stays written down; only what comes out changes."""

    hidden: bool = Field(
        default=False,
        description="true = never printed, neither in the PDFs nor on the website. The entry stays here and is still validated.",
    )
    hideIn: list[VariantName] = Field(
        default_factory=list,
        description=(
            'CV variants (a variant exists when its cv_<name>.tex does) whose PDF leaves this entry out, e.g. ["anonymous"]. '
            "The website always shows it."
        ),
    )


class DateRange(Entry):
    startDate: MonthYear
    endDate: MonthYear

    @model_validator(mode="after")
    def _end_not_before_start(self):
        if _month_index(self.endDate) < _month_index(self.startDate):
            raise ValueError(f"endDate ({self.endDate}) is before startDate ({self.startDate})")
        return self


# --------------------------------------------------------------------------
# 10-personal.json
# --------------------------------------------------------------------------


class Location(Strict):
    address: NonEmptyStr = Field(description='Location line printed in the PDF header (and cover letter), e.g. "Milan, Italy".')
    city: NonEmptyStr = Field(description="Used next to the signature date and on the website.")
    region: NonEmptyStr
    countryCode: Annotated[str, StringConstraints(pattern=COUNTRY_CODE_PATTERN)] = Field(description='ISO country code, e.g. "IT".')


class Profile(Strict):
    network: Literal["LinkedIn", "GitHub", "WhatsApp"] = Field(
        description="Only these networks are rendered by the PDF loader; add support there before adding a new one here."
    )
    username: NonEmptyStr
    url: str = Field(description='Profile URL; "" hides the profile on the website (e.g. WhatsApp).')


class Personal(Strict):
    name: NonEmptyStr
    surname: NonEmptyStr
    label: NonEmptyStr = Field(description="Title printed under the name in the PDF header.")
    websiteLabel: NonEmptyStr = Field(description="Tagline shown on the website (different from `label`).")
    summary: Text = Field(description='"Professional Summary" bio shown on the website.')
    email: Annotated[str, StringConstraints(pattern=EMAIL_PATTERN)]
    phone: NonEmptyStr
    url: NonEmptyStr = Field(description="Homepage, without protocol (also encoded in the PDF's QR code).")
    location: Location
    profiles: list[Profile]
    image: NonEmptyStr = Field(description='Photo path relative to the repo root, without extension (e.g. "img/cv_pic_resized").')
    hideIn: dict[Literal["image", "phone", "email", "location", "url", "profiles"], list[VariantName]] = Field(
        default_factory=dict,
        description=(
            'For each header detail, the CV variants whose PDF leaves it out, e.g. {"phone": ["anonymous"]}. '
            '"location" is the line under the name (the city next to the signature stays); the QR code points to '
            '"url", so hiding "url" removes it too. The name, the signature line and the GDPR text always stay.'
        ),
    )

    @model_validator(mode="after")
    def _image_exists(self):
        candidates = [REPO_ROOT / f"{self.image}{ext}" for ext in (".png", ".jpg", ".jpeg", ".pdf")]
        if not any(p.is_file() for p in candidates):
            raise ValueError(f'image "{self.image}" not found (looked for .png/.jpg/.jpeg/.pdf from the repo root)')
        return self

    @model_validator(mode="after")
    def _site_profiles_present(self):
        # The website's socials.yml needs both usernames (scripts/build_website.py).
        networks = [p.network for p in self.profiles]
        for required in ("LinkedIn", "GitHub"):
            if networks.count(required) != 1:
                raise ValueError(f"profiles must contain exactly one {required} entry (the website uses it)")
        return self


# --------------------------------------------------------------------------
# 20-education.json
# --------------------------------------------------------------------------


class Thesis(Strict):
    title: Text
    supervisors: NonEmptyStr = Field(description='Comma-separated names, e.g. "Marco Anisetti, Claudio Agostino Ardagna".')


class Education(Entry):
    institution: NonEmptyStr
    location: NonEmptyStr
    startDate: MonthYear
    endDate: MonthYear | None = Field(
        default=None, description='Omit while the degree is in progress: shown as "Present" (PDF and website).'
    )
    studyType: NonEmptyStr = Field(description="e.g. \"Master's Degree\".")
    area: NonEmptyStr = Field(description='Field of study, e.g. "Cyber Security".')
    thesis: Thesis | None = Field(
        default=None,
        description='Labelled "Thesis" for a completed degree, "Research topic" for one in progress (no endDate).',
    )
    score: NonEmptyStr | None = Field(
        default=None,
        description='e.g. "Final Grade: 110/110 cum laude" (the prefix is stripped for the website). Omit while in progress.',
    )

    @model_validator(mode="after")
    def _dates(self):
        if self.endDate is not None and _month_index(self.endDate) < _month_index(self.startDate):
            raise ValueError(f"endDate ({self.endDate}) is before startDate ({self.startDate})")
        return self


# --------------------------------------------------------------------------
# 30-work.json / 40-research.json
# --------------------------------------------------------------------------


class Work(DateRange):
    name: NonEmptyStr = Field(description="Employer / organization.")
    location: NonEmptyStr
    position: NonEmptyStr
    summary: Text = Field(description="One line, printed in italics above the highlights.")
    highlights: Highlights


class Research(DateRange):
    name: NonEmptyStr = Field(description="Lab / organization.")
    location: NonEmptyStr
    summary: Text = Field(description="One line, printed in italics above the highlights.")
    highlights: Highlights


# --------------------------------------------------------------------------
# 50-projects.json
# --------------------------------------------------------------------------


class Project(Entry):
    id: Annotated[str, StringConstraints(pattern=SLUG_PATTERN)] = Field(
        description="Stable slug (lowercase, dash-separated). Assigned once, never changed: the website matches its project pages on it."
    )
    importance: int = Field(gt=0, description="Display order on the website (steps of 10), independent of this array's order.")
    name: NonEmptyStr
    category: NonEmptyStr = Field(description='e.g. "Academic".')
    course: NonEmptyStr = Field(description="Context line, e.g. \"Master's Thesis Project (A.Y. 2025/2026)\".")
    description: Text
    highlights: Highlights
    keywords: list[NonEmptyStr] = Field(default_factory=list, description="Website only (technology tags).")


def _unique(*fields: str):
    """List validator: each of `fields` must have a different value in every entry."""

    def check(entries: list) -> list:
        for field in fields:
            seen: dict[object, int] = {}
            for i, entry in enumerate(entries):
                value = getattr(entry, field)
                if value in seen:
                    raise ValueError(f"duplicate {field} {value!r} in entries [{seen[value]}] and [{i}]")
                seen[value] = i
        return entries

    return AfterValidator(check)


# --------------------------------------------------------------------------
# 60-publications.json
# --------------------------------------------------------------------------


BIBTEX_DIR = REPO_ROOT / "data" / "bibtex"
_BIBTEX_ENTRY_RE = re.compile(r"^\s*@\w+\s*\{\s*([^,\s]+)\s*,", re.MULTILINE)


class Publication(Entry):
    id: Annotated[str, StringConstraints(pattern=BIBTEX_KEY_PATTERN)] = Field(
        description='Stable id, e.g. "manzi2026itadata". The citation lives in data/bibtex/<id>.bib '
        "(pasted as-is: hand-written while submitted, the publisher's one once published) and its key must equal this id. "
        "Referenced by 65-presentations.json."
    )
    status: Literal["submitted", "accepted", "published"] = Field(
        description='PDF/website wording: "Submitted to" / "Accepted at" / "Published in" <venue>.'
    )
    venue: NonEmptyStr = Field(description='e.g. "ITADATA 2026".')
    venueAbbr: NonEmptyStr | None = Field(
        default=None, description="Website venue badge; needs a matching entry in the website's _data/venues.yml."
    )
    year: Annotated[str, StringConstraints(pattern=YEAR_PATTERN)]
    date: NonEmptyStr = Field(description='Shown in the PDF\'s date column, e.g. "Jun 2026".')
    authors: NonEmptyStr = Field(description='Plain string, e.g. "Enea Manzi, Marco Anisetti".')
    title: NonEmptyStr
    abstract: Text

    @model_validator(mode="after")
    def _bibtex_file(self):
        path = BIBTEX_DIR / f"{self.id}.bib"
        if not path.is_file():
            raise ValueError(f"missing citation file data/bibtex/{self.id}.bib (paste the BibTeX entry there)")
        keys = _BIBTEX_ENTRY_RE.findall(path.read_text(encoding="utf-8"))
        if len(keys) != 1:
            raise ValueError(f"data/bibtex/{self.id}.bib must contain exactly one BibTeX entry (found {len(keys)})")
        if keys[0] != self.id:
            raise ValueError(f"the BibTeX key in data/bibtex/{self.id}.bib ({keys[0]!r}) must be equal to id ({self.id!r})")
        return self


def read_bibtex(pub_id: str) -> str:
    """Citation text of a publication, as written in data/bibtex/<id>.bib."""
    return (BIBTEX_DIR / f"{pub_id}.bib").read_text(encoding="utf-8").strip("\n")


def _check_flex_range(start: str, end: str | None) -> None:
    if end is None:
        return
    if (dates.parse(start)[2] is None) != (dates.parse(end)[2] is None):
        raise ValueError(f'startDate ({start}) and endDate ({end}) must use the same format: both "DD/MM/YYYY" or both "MM/YYYY"')
    if dates.sort_key(end) < dates.sort_key(start):
        raise ValueError(f"endDate ({end}) is before startDate ({start})")


# --------------------------------------------------------------------------
# 65-presentations.json
# --------------------------------------------------------------------------


class Presentation(Entry):
    publication: NonEmptyStr | None = Field(
        default=None,
        description="id of the presented paper in 60-publications.json - its title is used. Give this OR `title`, not both.",
    )
    title: Text | None = Field(default=None, description="Only for a talk with no paper in 60-publications.json. Give this OR `publication`.")
    type: Literal["oral", "poster", "invited"] = Field(
        description='"oral" = Oral presentation, "poster" = Poster presentation, "invited" = Invited talk.'
    )
    event: NonEmptyStr = Field(description='Conference / event name, e.g. "5th Italian Conference on Big Data and Data Science (ITADATA 2026)".')
    location: NonEmptyStr = Field(description='e.g. "Bari, IT".')
    startDate: FlexDate
    endDate: FlexDate | None = Field(default=None, description="Last day of the event; omit for a one-day event. Same format as startDate.")

    @model_validator(mode="after")
    def _publication_xor_title(self):
        if (self.publication is None) == (self.title is None):
            raise ValueError('give exactly one of "publication" (id of a paper) or "title" (talk without a paper)')
        _check_flex_range(self.startDate, self.endDate)
        return self


# --------------------------------------------------------------------------
# 68-training.json
# --------------------------------------------------------------------------


class Training(Entry):
    startDate: FlexDate
    endDate: FlexDate
    name: NonEmptyStr = Field(description="Course / program name.")
    provider: NonEmptyStr = Field(description='Organizer, e.g. "Huawei".')
    location: NonEmptyStr = Field(description='e.g. "Shenzhen, CN", or "Online".')
    hours: int | None = Field(default=None, gt=0, description="Total hours, as stated on the certificate.")
    ects: float | None = Field(default=None, gt=0, description="ECTS credits (CFU), if recognized.")
    certificateUrl: Annotated[str, StringConstraints(pattern=URL_PATTERN)] | None = Field(
        default=None, description="Link to the certificate; shown as a link in the PDF and on the website."
    )
    highlights: list[Text] = Field(default_factory=list, description="Optional bullet points (what you learned/built).")

    @model_validator(mode="after")
    def _dates(self):
        _check_flex_range(self.startDate, self.endDate)
        return self


# --------------------------------------------------------------------------
# 70-languages.json / 80-skills.json / 90-meta.json
# --------------------------------------------------------------------------


class Language(Entry):
    language: NonEmptyStr
    fluency: NonEmptyStr
    details: NonEmptyStr | None = Field(default=None, description="e.g. CEFR levels per skill.")


class SkillCategory(Entry):
    name: NonEmptyStr = Field(description='Category name. "Soft Skills" is special-cased everywhere: do not rename it.')
    keywords: Annotated[list[Text], Field(min_length=1)]

    @model_validator(mode="after")
    def _soft_skills_have_labels(self):
        # The PDF renders each soft skill as "Label | text", splitting on the first ':'.
        if self.name == "Soft Skills":
            for i, k in enumerate(self.keywords):
                if not re.match(r"^.+?:\s*\S", k):
                    raise ValueError(f'keywords[{i}]: soft skills must look like "**Label**: text", got {k!r}')
        return self


class Meta(Strict):
    gdpr: Text = Field(description="PDF-only footer (privacy consent); never reaches the website.")


# --------------------------------------------------------------------------
# File registry: every data/*.json file must be listed here (an unknown file
# would be read by nobody, so it is reported as an error).
#
#   Required[X]  -> list of X with at least one entry (the section must exist)
#   Optional[X]  -> list of X, may be [] (the PDF then omits the section)
# --------------------------------------------------------------------------


class _SectionKinds:
    """Required[X] / Optional[X] spelled as subscriptable helpers, so the
    registry below reads as a table of which sections may be empty."""

    def __init__(self, min_entries: int):
        self.min_entries = min_entries

    def __getitem__(self, item_type):
        return Annotated[list[item_type], Field(min_length=self.min_entries)]


Required = _SectionKinds(min_entries=1)
Optional = _SectionKinds(min_entries=0)


FILE_MODELS: dict[str, object] = {
    "10-personal.json": Personal,
    "20-education.json": Required[Education],
    "30-work.json": Required[Work],
    "40-research.json": Optional[Research],
    "50-projects.json": Annotated[Optional[Project], _unique("id", "importance")],
    "60-publications.json": Annotated[Optional[Publication], _unique("id")],
    "65-presentations.json": Optional[Presentation],
    "68-training.json": Optional[Training],
    "70-languages.json": Required[Language],
    "80-skills.json": Required[SkillCategory],
    "90-meta.json": Meta,
}


# --------------------------------------------------------------------------
# Cross-file checks: run by validate_data.py only after every file passed its
# own validation, on the parsed JSON (filename -> data).
# --------------------------------------------------------------------------


def cross_file_errors(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    publications: dict[str, dict[str, Any]] = {p["id"]: p for p in data["60-publications.json"]}
    presentations: list[dict[str, Any]] = data["65-presentations.json"]
    for i, pres in enumerate(presentations):
        pub_id = pres.get("publication")
        if pub_id is None:
            continue
        where = f"data/65-presentations.json -> [{i}].publication"
        if pub_id not in publications:
            known = ", ".join(sorted(publications)) or "none"
            errors.append(f"{where}: no publication with id {pub_id!r} in 60-publications.json (known ids: {known})")
        elif publications[pub_id]["status"] == "submitted":
            errors.append(
                f'{where}: publication {pub_id!r} is still "submitted" - a presented paper must be "accepted" or "published"'
            )
    # A .bib file with no matching publication would be read by nobody.
    for path in sorted(BIBTEX_DIR.glob("*")):
        if path.suffix != ".bib" or path.stem not in publications:
            errors.append(f"data/bibtex/{path.name}: no publication with id {path.stem!r} in 60-publications.json - nothing reads it")
    errors += _variant_errors(data)
    return errors


_VARIANT_DEF_RE = re.compile(r"\\def\\cvvariant\{([^}]*)\}")


def _variant_errors(data: dict[str, Any]) -> list[str]:
    """A CV variant exists when its cv_<name>.tex does (a three-line file that
    names the variant and loads cv.tex); hideIn entries refer to those names."""
    errors: list[str] = []
    variants: set[str] = set()
    for path in sorted(REPO_ROOT.glob("cv_*.tex")):
        name = path.stem.removeprefix("cv_")
        variants.add(name)
        defined = _VARIANT_DEF_RE.search(path.read_text(encoding="utf-8"))
        if defined is None or defined.group(1) != name:
            errors.append(f"{path.name}: must contain \\def\\cvvariant{{{name}}} (the name of the variant it builds)")

    known = ", ".join(sorted(variants)) or "none"

    def check(where: str, names: list[str]) -> None:
        for name in names:
            if name not in variants:
                errors.append(f"{where}: unknown variant {name!r} (no cv_{name}.tex; existing variants: {known})")

    for filename, raw in data.items():
        if isinstance(raw, list):
            for i, entry in enumerate(raw):
                check(f"data/{filename} -> [{i}].hideIn", entry.get("hideIn", []))
    for field, names in data["10-personal.json"].get("hideIn", {}).items():
        check(f"data/10-personal.json -> hideIn.{field}", names)
    return errors
