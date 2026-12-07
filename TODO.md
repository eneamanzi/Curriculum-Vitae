# TODO

Open items and ideas for this repo and the website it feeds. Tick or delete items when they are done.

## Data to update

- [ ] **ITADATA 2026 paper**, once published:
  - paste the publisher's BibTeX into `data/bibtex/manzi2026itadata.bib`;
  - in `data/60-publications.json`, set `status` to `"published"` and the real `date`.
- [ ] **Huawei training**: when the certificate arrives, add `hours`, `ects` and `certificateUrl` in `data/68-training.json`. The course ended with an exam: if passed, say so in a highlight. If the certificate turns out to be a named Huawei certification (e.g. HCIA-…, with a certificate ID), consider a separate "Certifications" section.

## Content review

- [ ] **Merge SESAR Lab into "Research Experience".** Agreed on 2026-12-06, to be done calmly, re-reading how the texts merge. The two SESAR Lab internships appear in both Work Experience and Research Activities. Plan:
  - one "Research Experience" section right after Education; each entry has the role as title (e.g. "Research Intern (Master's Thesis)"), the lab and the detailed research bullets;
  - drop the SESAR entries from Work Experience, merging into the research bullets anything worth keeping from their single highlight;
  - keep the thesis title and supervisors in Education, and APIGuard in Projects (it describes the software, not the method);
  - technical side: a `position` field for research entries, used by the PDF and the site (`research.liquid` already shows `position`); `30-work.json` becomes optional if it ends up empty.
- [ ] Possibly add a short "Research Interests" line (4–7 topics), as academic CV guides suggest. Not yet, decided 2026-12-07.
- [ ] **Hide switches and CV variants** (idea from 2026-12-07; the data always stays fully written, only what is printed changes). Today, producing a CV without photo and personal data (asked by an administrative office) needs hand edits to the loader. Proposal, pending approval:
  - an optional `"hidden": true` on any entry or category: never printed (PDF and website), still validated and kept in the data. Candidates: the high school diploma, the 2020 PCTO, the Soft Skills category;
  - an optional `"hideIn": ["anonymous"]` on any entry: hidden only in that variant's PDF;
  - a variant is a short file listing which personal fields to drop (photo, phone, email, address, profiles, GDPR text...), plus a 3-line wrapper such as `cv_anonymous.tex` (`\def\cvvariant{anonymous}` + `\input{cv}`), so Ctrl+S in VS Code builds `cv_anonymous.pdf`.
  - Approved 2026-12-07 as a structure, to be done later, planned carefully but kept simple (no over-engineering).
  - Variants are for the PDF only (the website always shows the full CV, minus `hidden` entries), but CI publishes them with a meaningful name next to the others on `pdf-release` (`cv_anonymous.pdf`). The CI step compiles every `cv*.tex` instead of a fixed list, so a new variant needs no workflow edit.
  - Still to decide before starting: what exactly `anonymous` drops (proposal: photo, phone, email, address, website, profiles, GDPR text, and the "Milan, date" line, keeping the name), and whether other variants are wanted (e.g. a one-page CV).
- Skills stay as they are for now (decided 2026-12-06), "Tools" included.

## Website (eneamanzi.github.io)

- [ ] Rewrite `_projects/cv-automation.md`. It still describes the old architecture: bilingual CV, two workflows, the old scripts.
- [ ] **Move the site's workflows to Ruby 3.4 before 31 March 2027**, when Ruby 3.3 reaches end of life. Since the switch of GitHub runners to ubuntu-26.04, they use `ruby-version: "3.3"` (latest 3.3.x). Do it when upstream al-folio does, or after a successful test build.
- [ ] Optional: add `.github/dependabot.yml` (ecosystem `github-actions`) in both repos, so pinned action versions get update pull requests. The `JamesIves` action in the CV workflow could also be replaced by plain git commands; skipped on 2026-12-07 (same result, not better, and only testable on `main`).
- [ ] Refresh the checksums in `.al-folio-overrides.yml`. The one for `_includes/cv/render.liquid` was already out of date before the "Training" rename. Run `bundle install`, then `bundle exec al-folio upgrade overrides accept --all`.

## Ideas (maybe later)

- [ ] **RenderCV as a backup renderer.** A test on 2026-12-06 used RenderCV 2.8 with the `moderncv` theme and a throwaway converter from `data/*.json`. Every field fits, with a few custom entry fields (thesis, supervisors, course, days). Limits found:
  - The current look has no equivalent without writing Typst templates: coloured header band, round photo, QR code, section-title icons.
  - Fixed labels ("Supervisors:", "Research topic:") must be stored in the data. A label written in the template stays even when the field is missing.
  - Custom field names must not clash with built-in ones. A field named `details` made it misdetect the section type.
  - Phone and WhatsApp numbers must use the international format (`+39 …`).
  - There is no signature block, no GDPR text without a section title, and no cover letter.
  - A presentation cannot reference its publication, so its title must be copied by hand.
  - The website's RenderCV mode (`cv_format: rendercv`) recognises only fixed section names (e.g. "Experience") and ignores custom fields.

  To set it up: write `scripts/exports/to_rendercv.py` (JSON → RenderCV YAML), then `pip install "rendercv[full]"` and `rendercv render <file>.yaml`.
- [ ] Write a real cover letter when an application needs one. `cover_letter.tex` still holds placeholder text.
