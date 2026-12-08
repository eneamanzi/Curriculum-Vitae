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
- [ ] **Use `hidden` / `hideIn`** (implemented 2026-12-08, see the README's Common Tasks) when reviewing the content: candidates are the high school diploma, the 2020 PCTO and the Soft Skills category. Decide with the rest of the review; nothing is hidden yet.
- [ ] Optional: more CV variants (e.g. a one-page CV) - copy `cv_anonymous.tex` to `cv_<name>.tex` and add the name to the `hideIn` of what it should drop.
- Skills stay as they are for now (decided 2026-12-06), "Tools" included.

## Website (eneamanzi.github.io)

- [ ] **Move the site's workflows to Ruby 3.4 before 31 March 2027**, when Ruby 3.3 reaches end of life. Since the switch of GitHub runners to ubuntu-26.04, they use `ruby-version: "3.3"` (latest 3.3.x). Do it when upstream al-folio does, or after a successful test build.
- [ ] Probably not needed (judged over-engineering on 2026-12-08, kept only as a note): `.github/dependabot.yml` (ecosystem `github-actions`) in both repos, so pinned action versions get update pull requests. The `JamesIves` action in the CV workflow could also be replaced by plain git commands; skipped (same result, not better, and only testable on `main`).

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
- [ ] The `\makecvhead` copy in `cv.tex` (about 90 lines of moderncv internals) is still needed: tested on 2026-12-08, without it the contacts touch the QR code. It already drifted once from the package shipped with TeX Live (the no-photo case broke). After a TeX Live update, check the header of `cv.pdf` and `cv_anonymous.pdf`, and re-test removing the copy: the package has its own, smaller gap that may be enough in a later version.
- [ ] Idea, only if ever needed: hiding single fields inside an entry (e.g. only the `highlights` of a project) with a `hideIn` map "field -> variants", the same shape as the header block in `10-personal.json`. Not done on purpose: variants so far only drop whole entries or personal details.
