# TODO

Open items and ideas for this repo and the website it feeds. Tick or delete items when they are done.

## Data to update

- [ ] **ITADATA 2026 paper**, once published:
  - paste the publisher's BibTeX into `data/bibtex/manzi2026itadata.bib`;
  - in `data/60-publications.json`, set `status` to `"published"` and the real `date`.
- [ ] **Huawei training**: when the certificate arrives, add `hours`, `ects` and `certificateUrl` in `data/68-training.json`.

## Content review (postponed)

- [ ] **SESAR Lab overlap.** The two SESAR Lab internships appear in both Work Experience and Research Activities, with the same dates and overlapping text. APIGuard also appears in Projects. A possible direction: a single "Research Experience" section that includes the role, keeping APIGuard in Projects.
- [ ] **Weak entries for a Ph.D. CV:**
  - skills "Fresh OS installation" and "Visual Studio Code, GitHub";
  - generic soft skills;
  - the 2020 PCTO (DaTrik Solutions) in Work Experience.

## Code

- [ ] Tidy `commons/lua_data_loader.tex` (indentation and small clean-ups), keeping the PDF unchanged.

## Website (eneamanzi.github.io)

- [ ] Rewrite `_projects/cv-automation.md`. It still describes the old architecture: bilingual CV, two workflows, the old scripts.
- [ ] Decide whether to show Presentations on the `/cv/` page. Today they appear only in the PDF and as notes in `papers.bib`. If so, also consider moving Training next to it, to follow the PDF order (today it is near the end of the page).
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
