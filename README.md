# Curriculum Vitae - Enea Manzi

This repository is the **single source of truth** for my Curriculum Vitae, Cover Letter, and personal website content. Everything - work experience, education, skills, projects, publications - lives once, under `data/`, and four different outputs are generated from it automatically:

1. **2 PDFs** (CV + Cover Letter, English) via LaTeX/LuaLaTeX.
2. **`resume.json`**, a JSON Resume-format file that feeds the `/cv/` page on [eneamanzi.github.io](https://github.com/eneamanzi/eneamanzi.github.io).
3. **`papers.bib`**, a BibTeX file that feeds the website's dedicated `/publications/` page.
4. **New project pages** on the website, auto-scaffolded from the same data whenever a project doesn't have one yet.

No content is ever typed twice.

## View the Compiled Documents (PDF)

The PDFs are automatically generated and hosted on the `pdf-release` branch.

| Document | Version | View |
| :--- | :--- | :--- |
| **Curriculum Vitae** | **English** | [**cv.pdf**](https://github.com/eneamanzi/curriculum-vitae/blob/pdf-release/cv.pdf) |
| **Curriculum Vitae** | **English, without photo and contact details** | [**cv_anonymous.pdf**](https://github.com/eneamanzi/curriculum-vitae/blob/pdf-release/cv_anonymous.pdf) |
| **Cover Letter** | **English** | [**cover_letter.pdf**](https://github.com/eneamanzi/curriculum-vitae/blob/pdf-release/cover_letter.pdf) |

## Architecture

```
data/*.json  (single source of truth, Markdown emphasis)
     │
     │   scripts/validate_data.py  - checked FIRST, before anything below is built
     │   (VS Code build recipe on Ctrl+S, and step 1 of the CI workflow)
     │
     ├──► commons/lua_data_loader.tex ──► LuaLaTeX ──► cv.pdf, cover_letter.pdf
     │
     └──► scripts/build_website.py ──► resume.json, socials.yml, papers.bib
                                                            │
     all pushed in ONE commit to eneamanzi.github.io  ◄─────┘
     (assets/pdf/, assets/json/, _data/, _bibliography/), together with any new
     project page created by the website's own scripts/scaffold_project_pages.py
```

A single GitHub Actions workflow builds and publishes everything (see [CI/CD](#cicd)). Each publication's citation lives in its own `data/bibtex/<id>.bib` file, as-is (hand-written while a paper is only submitted, pasted verbatim from the publisher once it's indexed) - the generator does not parse or reconstruct BibTeX from separate fields.

## Project Structure

* `data/`: **the database.** One JSON file per domain, numbered to reflect render order (step of 10, leaving room for future insertions):
  * `10-personal.json` - name, contact info, location, social profiles, the website bio/tagline, and which header details each CV variant hides (`hideIn`)
  * `20-education.json` - degrees, thesis, grades
  * `30-work.json` - work experience
  * `40-research.json` - research activities (has no PDF/JSON-Resume standard equivalent - see `commons/lua_data_loader.tex` and `scripts/build_website.py` for how it's handled)
  * `50-projects.json` - personal/academic projects (each needs a stable `id`, `category`, and `importance` - see [Common Tasks](#common-tasks))
  * `60-publications.json` - papers; each one's citation is in `bibtex/<id>.bib`, pasted as-is - see [Common Tasks](#common-tasks)
  * `65-presentations.json` - talks/posters given at conferences (a talk about one of your papers references it by `id`, so the title is never typed twice) - see [Common Tasks](#common-tasks)
  * `68-training.json` - courses and training programs (rendered as "Training" in the PDF, as "Training" on the website's CV page)
  * `70-languages.json` - spoken languages
  * `80-skills.json` - skills, including the "Soft Skills" category (rendered as its own section everywhere)
  * `90-meta.json` - GDPR/legal boilerplate (PDF-only, never reaches the website)
* `cv.tex` / `cover_letter.tex`: the LaTeX templates. They call the Lua loader. `cv_<variant>.tex` (e.g. `cv_anonymous.tex`): three-line files that build a variant of the CV.
* `commons/lua_data_loader.tex`: the Lua script that reads `data/*.json`, converts Markdown emphasis (`**bold**`/`*italic*`) to LaTeX, and populates the document sections.
* `scripts/`: all the Python tooling (requirements: `scripts/requirements.txt`, just `pydantic`).
  * `validate_data.py`: **the data checker** - see [Data Validation](#data-validation).
  * `build_website.py`: builds the three files the website gets from this repo (run by CI) - `resume.json` (the `/cv/` page, JSON Resume format), `socials.yml` (email, LinkedIn/GitHub usernames, CV PDF link - site-only settings such as the Google Scholar ID stay hand-maintained on the website side) and `papers.bib` (each publication's `data/bibtex/<id>.bib` as-is, plus `abstract`, `abbr` from `venueAbbr`, and an "Oral presentation at ..." note from `65-presentations.json`).
  * `cvdata/`: shared library used by the scripts. `models.py` describes what each `data/*.json` file may contain (the rules); `loader.py` reads and validates the files, so no script ever runs on malformed data; `dates.py` parses and formats dates.
  * `exports/`: manual, local-only tools (not part of the automated pipeline):
    * `dump_data_markdown.py`: **not part of the automated pipeline** - run by hand locally (see [Run Locally](#run-locally)) whenever you need a single readable reference document (e.g. to fill out a LinkedIn/Indeed profile by hand). Dumps every `data/*.json` file, in filename order - generic and complete (nothing hand-picked or stripped), so a field added to any data file later shows up automatically.
    * `generate_github_profile_skills.py`: prints the "Technical Skills" section of the GitHub profile README (skillicons.dev icons where one exists, plain text otherwise), to paste by hand.
* `.vscode/schemas/`: JSON Schemas generated from `scripts/cvdata/models.py` (never edit by hand) - give autocompletion and inline errors while editing `data/`.
* `img/`: static assets (profile picture, signature).

## Common Tasks

Where to make each kind of change - every one of these is just editing a JSON file and pushing; the PDFs and the website update themselves.

**Update your bio, contact info, or social links**
Edit `data/10-personal.json`: `email`, `phone`, `location`, `profiles` (LinkedIn/GitHub/WhatsApp), `summary` (the website's "Professional Summary" bio), `websiteLabel` (the tagline shown on the website, distinct from `label` which is the PDF's document title).

**Add a job or internship**
Add an entry to the array in `data/30-work.json`: `name`, `position`, `location`, `startDate`/`endDate` (`MM/YYYY`), `summary`, `highlights` (bullet list, Markdown allowed).

**Add a research activity**
Same shape as work, in `data/40-research.json`. Renders as its own "Research" section in both the PDF and the website (a website-only template override - see [Website Integration](#website-integration)).

**Add a degree**
Add an entry to `data/20-education.json`: `institution`, `location`, `area`, `studyType`, `startDate`/`endDate` (omit `endDate` while the degree is in progress: it shows as "Present", and the thesis title is labelled "Research topic" instead of "Thesis"), `score` (omit while in progress) (e.g. `"Final Grade: 110/110 cum laude"` - the "Final Grade:" prefix is stripped automatically for the website's dedicated `score` field). Add a `thesis: { title, supervisors }` object if there is one - it becomes two extra highlight lines ("Thesis: ...", "Supervisors: ...") automatically.

**Add a project**
Add an entry to `data/50-projects.json`:

```json
{
  "id": "some-stable-slug",       // assigned once, never changed - even if "name" changes later
  "importance": 50,                // website display order (step of 10) - independent of this array's own order
  "category": "Academic",
  "name": "...",
  "course": "...",
  "description": "...",
  "highlights": ["..."],
  "keywords": ["..."]
}
```

Push it, and a new `_projects/<id>.md` is auto-created on the website with no further action - see [Website Integration](#website-integration) for how the matching works and what to do if you want to expand that page with a full write-up afterward.

**Add a publication**
Add an entry to `data/60-publications.json`: `id` (e.g. `"manzi2026itadata"`), `status` (`"submitted"`, `"accepted"` or `"published"` - the PDF prints "Submitted to / Accepted at / Published in <venue>" accordingly), `venue`, `year`, `date`, `authors` (plain string, e.g. `"Enea Manzi, Marco Anisetti"`), `title`, `abstract` (feeds both the PDF/`resume.json` and, injected automatically, the website's `papers.bib`).

Then put its citation in `data/bibtex/<id>.bib`, pasted as-is (one entry per file, its key equal to `id` - validation checks both), e.g. `data/bibtex/manzi2026itadata.bib`:
```bibtex
@unpublished{manzi2026itadata,
  author = {Manzi, Enea and Anisetti, Marco},
  title  = {Security Assurance for Modern Big Data APIs},
  year   = {2026},
  note   = {Accepted at ITADATA 2026}
}
```
Write it by hand while the paper is only submitted (no DOI/pages/venue yet); once it's actually published somewhere, replace the file's content with the ready-made BibTeX citation copied from the publisher (IEEE/Springer/ACM/...) - just paste it, keeping the key equal to `id`. Add extra fields the website understands (`doi`, `pdf`, `video`, `code`, `selected`, `bibtex_show`, ...) directly inside that same `.bib` entry when you actually have a real value for them - see the header of a generated `papers.bib` for the full list, or `CUSTOMIZATIONS.md` in the website repo. Optionally add `"venueAbbr": "SOME-ABBR"` for a venue badge - it needs a matching entry in the website's `_data/venues.yml` (maintained by hand there, not generated - see [Website Integration](#website-integration)).

**Add a conference presentation**
Add an entry to `data/65-presentations.json`: `type` (`"oral"`, `"poster"` or `"invited"`), `event`, `location`, `startDate` and (for multi-day events) `endDate`, plus **either** `publication` (the `id` of a paper in `60-publications.json` - its title is reused, and it must be `"accepted"` or `"published"`) **or** `title` (a talk with no paper). It shows up in the website's `/cv/` page too ("Presentations", same content as the PDF), and a talk linked to a paper also adds an "Oral presentation at <event>, ..." note to that paper on the website's publications page, automatically. Conferences attended without presenting are deliberately not part of the CV.

Dates in these two files are `"DD/MM/YYYY"` (or `"MM/YYYY"` when the exact days aren't known). The PDF's date column shows month/year like every other section, and the exact days go on the detail line, e.g. "Oral presentation • 10–12 Nov 2026" / "30 Nov – 4 Dec 2026 • 35 hours".

**Add a course / training program**
Add an entry to `data/68-training.json`: `name`, `provider`, `location` (or `"Online"`), `startDate`/`endDate`; optionally `hours`, `ects`, `certificateUrl`, `highlights`. The optional ones appear in the PDF only when present (e.g. "35 hours • 4 ECTS • Certificate", the last one being a link).

**Add or update a skill category / language**
`data/80-skills.json` (keywords support Markdown emphasis, stripped automatically for the website since that template doesn't render it) / `data/70-languages.json`. The `"Soft Skills"` category name is special-cased everywhere (own section, per-item bold label rendering) - don't rename it.

**Hide an entry, or build a variant of the CV**
The data always stays fully written; two optional fields on any entry (a job, a degree, a project, a skill category, a paper, ...) decide where it is printed:
* `"hidden": true` - never printed, in the PDFs or on the website. The entry stays in the file and is still validated; remove the line to bring it back. A section with no visible entries disappears by itself.
* `"hideIn": ["anonymous"]` - left out of that variant's PDF only (the website always shows it).

A **variant** is the same CV with something removed, e.g. `anonymous` for offices that ask for a CV without photo and contact details. A variant exists when its `cv_<name>.tex` does, a three-line file:

```latex
\def\cvvariant{anonymous}
\input{cv}
```

Open `cv_anonymous.tex` in VS Code and press Ctrl+S to build `cv_anonymous.pdf` (so the variant is chosen by the file you build; there is no switch). CI builds every `cv*.tex` and publishes the PDFs on the `pdf-release` branch next to `cv.pdf`.

Header details are hidden the same way, with a `hideIn` block in `data/10-personal.json` mapping each detail (`image`, `phone`, `email`, `location`, `url`, `profiles`) to the variants that leave it out, e.g. `"phone": ["anonymous", "short"]`. `location` is the line under the name (the city next to the signature stays); the QR code points to `url`, so hiding `url` removes it too; name, signature line and GDPR text always stay. Only whole entries and these header details can be hidden, not single fields inside an entry.

To add a variant: copy `cv_anonymous.tex` to `cv_<name>.tex` and change the name inside, then write `"<name>"` in the `hideIn` of whatever it should leave out. `validate_data.py` checks that every `hideIn` names an existing variant and that each `cv_<name>.tex` names itself correctly.

**Emphasize text anywhere above**
Use `**bold**` / `*italic*` in any free-text field - never raw LaTeX or HTML (see [Data Conventions](#data-conventions)).

**Check your changes before pushing**
Compiling in VS Code already validates `data/` first (see [Data Validation](#data-validation)). Also see [Run Locally](#run-locally) to run the `generate_*.py` scripts and inspect the exact `resume.json`/`socials.yml`/`papers.bib` that would be pushed.

**Adding a new field or a new data file**
Declare it first in `scripts/cvdata/models.py` (otherwise validation rejects it as unknown), then regenerate the editor schemas with `python scripts/validate_data.py --write-schemas`, then make the consumers (Lua loader, `scripts/build_website.py`) actually use it.

For a new **section** (a new data file), also: register it in `FILE_MODELS` as `Required[...]` (must never be empty) or `Optional[...]` (may be `[]`), add a `print_...` function to the Lua loader, and add one `\cvsection{key}{icon}{Title}{\printX}` line to `cv.tex` - the Lua loader finds the file by itself, and `\cvsection` hides the section while it has no entries.

**Required vs optional**
Decided only in `scripts/cvdata/models.py`: every field is required (and non-empty) unless declared there with a default; every section listed as `Required[...]` must have at least one entry, while `Optional[...]` sections may be `[]` and are then simply left out of the PDF.

## Data Conventions

* **English only.** Every text field is a plain string. The CV used to be bilingual (English + Italian); that version is preserved under the git tag `last-bilingual`.
* **Emphasis** inside free text uses Markdown - `**bold**`, `*italic*` - never raw LaTeX or HTML. Each consumer converts it to whatever it needs (LaTeX via the Lua loader, HTML via Jekyll's `markdownify`, or stripped to plain text where a template doesn't support it - see `strip_md` in `scripts/build_website.py`).
* **Numbering** (`10-`, `20-`, ...): reflects render order, not creation order. The step of 10 leaves room to insert a new domain later (e.g. `45-awards.json`) without renumbering everything.

## CI/CD

A single GitHub Actions workflow, **`build-and-publish.yml`**, runs on every push that touches the data, the templates or the scripts. In order:

1. **Validate** - `scripts/validate_data.py --check-schemas` (same checks as the VS Code build, plus: `.vscode/schemas/` in sync with `scripts/cvdata/models.py` and wired in `.vscode/settings.json`). Invalid data stops everything here.
2. **Compile** the PDFs (`cv.pdf`, the variants `cv_<name>.pdf` and `cover_letter.pdf`) with the community-maintained `texlive/texlive` Docker image, pinned by digest - when you update TeX Live locally, update the digest too (see the comment in the workflow).
3. **Generate the website files** - `resume.json` (validated against the JSON Resume output model, then formatted with Prettier using the website's `--print-width 150`), `socials.yml`, `papers.bib`.
4. **Publish** - all the PDFs to the `pdf-release` branch, then everything for the website (`cv.pdf`, the three generated files, and any project page created by *the website's own* `scripts/scaffold_project_pages.py`) in **one commit** to `eneamanzi.github.io`.

On a pull request it runs steps 1-3 only: nothing is published. Publishing needs the `API_TOKEN_GITHUB` repository secret (a PAT with write access to `eneamanzi.github.io`).

## Website Integration

`eneamanzi.github.io` is a separate repository; this one only pushes files into it, it never contains its logic. Things worth knowing if you're debugging the website side:

* `_includes/cv/render.liquid`, `skills.liquid`, and `languages.liquid` are **local overrides** of the `al_folio_cv` gem's templates (Jekyll's `includes_load_paths` mechanism lets a site-local file take precedence). They lay out the `/cv/` page with the same sections, titles and order as the PDF, add the sections JSON Resume has no equivalent for ("Research Activities" and "Presentations", rendered by the site-local `research.liquid` and `presentations.liquid`; JSON Resume's `certificates` is titled "Training"), and fix a couple of upstream cosmetic bugs (empty `()`/icons when a field is blank). If the gem updates upstream, these need a manual diff/re-sync.
* `scripts/scaffold_project_pages.py` (in the website repo's own `scripts/` folder - same folder name, but unrelated to this repo's `scripts/`) is invoked directly by this repo's `build-and-publish.yml` (see [CI/CD](#cicd)), against the website checkout, before the commit - so it never needs a separate push of its own. For any project with no matching page yet, it creates one under `_projects/<id>.md`, seeded with the CV's summary and highlights under a "Summary (from CV)" heading. It matches by the project's stable `cv_id` frontmatter field, not by title, so renaming a project's display name or a page's title later never causes a duplicate page. The website's own `scaffold-projects.yml` workflow (triggered by a push touching `resume.json`) still exists as a dormant safety net - in the normal case it finds nothing left to do.
* `_bibliography/papers.bib` is generated (see above) - never edit it in the website repo. `_data/coauthors.yml` and `_data/venues.yml` are the opposite: they stay **manually maintained in the website repo**, since they're rendering preferences (which URL to link a coauthor's name to, what color a venue badge gets), not CV facts. See `CUSTOMIZATIONS.md` in the website repo (section "Publications") for a real build-crash this surfaced (a commented-out BibTeX-shaped example is not actually inert to the parser in use) and the full list of extra fields the publications template supports.

## Data Validation

Every `data/*.json` file is checked against the rules in `scripts/cvdata/models.py` before anything is built. It reports **all** problems at once, each with its file and location, for example:

```
DATA VALIDATION FAILED - 3 problem(s):

  data/30-work.json -> [1].hihglights: unknown field (typo? it would be ignored by every output)
  data/30-work.json -> [0].endDate: wrong format '13/2026' - expected "MM/YYYY", e.g. "09/2024"
  data/50-projects.json -> [2].description: unpaired '**' (bold marker) - every **bold** needs an opening and a closing '**'
```

What it catches: unknown fields (typos), missing required fields, wrong formats (dates, years, ids, email), end dates before start dates, values outside the allowed set (e.g. a publication `status`), `hideIn` names that match no `cv_<name>.tex`, unpaired Markdown emphasis markers, duplicate project `id`/`importance` or publication `id`, a publication without its `data/bibtex/<id>.bib` file (or with a different key, or more than one entry, in it), a `.bib` file with no matching publication, a presentation with both or neither of `publication`/`title`, a presentation pointing to a paper that doesn't exist or is still `"submitted"`, a missing profile image, soft skills not in `"**Label**: text"` form, invalid JSON syntax, and `data/` files that nothing reads.

Where it runs:
* **While typing** - VS Code underlines errors in `data/*.json` and autocompletes field names, via the generated schemas in `.vscode/schemas/` (cross-entry checks such as duplicate ids are only caught by the script, not inline).
* **On build** - the LaTeX Workshop recipe in `.vscode/settings.json` runs the validator before `latexmk`; if it fails the PDF is not compiled and the errors are in the *Output > LaTeX Compiler* panel. The Lua loader registers the JSON files as build dependencies, so saving a `data/*.json` file also triggers a build, and `latexmk` recompiles when only the data changed.
* **In CI** - first step of both workflows.
* **By hand** - `python scripts/validate_data.py`.

## Run Locally

### Compiling the PDFs

Requires a TeX distribution (TeX Live, MiKTeX, or MacTeX) that includes **LuaLaTeX**.

```bash
git clone https://github.com/eneamanzi/curriculum-vitae.git
cd curriculum-vitae
```

Edit the JSON files under `data/` with your own information (start with `data/10-personal.json`).

```bash
latexmk -lualatex cv.tex
latexmk -lualatex cover_letter.tex
latexmk -lualatex cv_anonymous.tex   # a variant of the CV, see Common Tasks
```

This produces `cv.pdf` / `cover_letter.pdf` / `cv_anonymous.pdf` - the same names everywhere: locally, in VS Code (LaTeX Workshop names the PDF after the `.tex` file), in CI, and on the website (`/assets/pdf/cv.pdf`).

### Testing the Website Data Generators

Requires Python 3 and the packages in `scripts/requirements.txt` (just `pydantic`):

```bash
pip install -r scripts/requirements.txt
python3 scripts/validate_data.py
python3 scripts/build_website.py /tmp/website
```

`build_website.py` writes `resume.json`, `socials.yml` and `papers.bib` into the given folder - exactly what CI would push. It refuses to run on invalid `data/` (same errors as `validate_data.py`), so nothing is ever written half-broken.

### Generating a plain reference document (LinkedIn, Indeed, ...)

There's no clean, ToS-compliant way to auto-publish to LinkedIn/Indeed (their APIs require formal partner approval for profile writes, and automating logins/scraping breaks their Terms of Service - real risk of account suspension). The pragmatic alternative: generate a plain-text reference, then paste by hand.

```bash
python3 scripts/exports/dump_data_markdown.py
```

Writes `cv_dump_linkedin.md` at the repo root (gitignored, regenerate on demand - never committed) - every `data/*.json` file, in order, with nothing hand-picked or reworded. Open it in any Markdown viewer and copy whichever section you need into a third-party site's form by hand.

## License
[MIT](https://choosealicense.com/licenses/mit/)
