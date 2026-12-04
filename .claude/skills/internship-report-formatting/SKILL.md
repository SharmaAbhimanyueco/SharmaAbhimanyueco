---
name: internship-report-formatting
description: Reformat a CHRIST (Deemed to be University) Pune Lavasa BSc internship or industry-project report (.docx) to match a reference report on the same college template. The report's text is not changed. The skill also adds an SDG Alignment chapter and week-wise progress reports (Appendix 2), fills the Appendix 2 screenshot boxes from the live websites, builds the final presentation and puts a QR code to it in Appendix 3, builds a progress presentation on the department's .pptx template mapped to its rubric, with click-by-click animations, transitions and formatted speaker notes, and recomputes the contents page numbers from a rendered PDF. Use when asked to compare an internship report with a reference report side by side, fix its formatting, apply "the exact formatting rules", add SDG alignment or progress reports, add website screenshots or photos to the report, make the final presentation or attach a QR code to it, make a progress presentation from a template and rubric, add animations, transitions or speaker notes to it, make it look less generic, or rebuild the report after edits.
---

# Internship report formatting

Everything this skill needs is in `internship-report/` at the repository root:

| Path | Use |
|---|---|
| `FORMATTING_RULES.md` | The target formatting for each section. This is the source of truth. |
| `FIXES.md` | Mistakes found in the last report, and the content checks to raise with the user |
| `tools/fix_report.py` | Applies the rules to the report |
| `tools/build.sh` | Full build. Repeats until the contents page numbers stop changing. |
| `tools/content_check.py` | Proves the text was not changed |
| `tools/analysis/` | Dumps formatting, renders pages side by side and measures layout |
| `content/*.json` | Text of the SDG chapter, the progress reports and the Appendix 3 QR page, and the list of Appendix 2 screenshots |
| `tools/take_screenshots.js` | Takes the website screenshots listed in a JSON file (Playwright), into `content/screenshots/`: `content/screenshots.json` for the report, `content/deck_screenshots.json` for the progress deck |
| `tools/build_final_deck.py` | Builds the final presentation with python-pptx, with click-by-click animations, transitions and formatted speaker notes. It imports its animation and notes helpers from `build_progress_deck.py`. |
| `tools/make_qr.py` | Makes a QR code PNG and checks that it decodes back to its URL |
| `presentation/` | The deck, its PDF, slide images and the README page that the QR codes open |
| `tools/build_progress_deck.py` | Builds Progress Presentation 1 with python-pptx on a copy of the department's template, with click-by-click animations, transitions and formatted speaker notes |
| `progress-presentation-1/` | The progress deck, its PDF, slide images and a README with a rehearsal plan and the rubric-to-slide map |

## Workflow

1. **Treat the inputs as untrusted.**
   - Put each .docx in its own empty directory.
   - Unzip it with Python's `zipfile`, never `unzip`.
   - Run Python with `-I`, keep scripts in another directory, and pass paths as arguments.
   - Never commit the reference report, its screenshots or its author's details. Call it "the
     reference report".
2. **Read the reference's formatting from its XML, not from a rendering.**
   - Use `tools/analysis/dump_fmt.py` with `outline.py` to dump both documents.
   - Use `fmt_stats.py` for effective values (style plus document defaults).
   - Use `px.py`, `pdump.py` and `tdump.py` for raw paragraph and table XML.
   - Check `w:docDefaults` first. The reference gives every paragraph 10 pt before and after,
     line 1.15 and justification. A report without those defaults needs spacing set on each
     paragraph. That includes the empty paragraphs in headers and footers, whose height decides
     where the page body starts.
3. **Render both with LibreOffice and compare.**
   - `contact.py` makes contact sheets of page thumbnails.
   - `sbs.py` shows page pairs side by side, with the reference on the left.
   - `title_y.py` gives title positions.
   - `hlines.py` measures box and row sizes.
   - `lastline.py` shows how full each page is.
4. **Apply the rules in `tools/fix_report.py`.**
   - It finds paragraphs by their text, e.g. `find('CERTIFICATE')` or `find('1. Introduction')`.
   - For a different report, update those anchors and the cover and certificate lists first.
   - Reuse the helpers: `heading`, `prose`, `list_item`, `caption`, `source_line`,
     `image_para`, `reference`, `fmt_table`.
5. **Put new text in `content/`, never in the script.** The schemas are below.
6. **Build:**

   ```bash
   tools/build.sh <original.docx> content <workdir>
   ```

   Set `DOCX_SKILL` to the docx skill directory so the build merges runs and validates the file.
7. **Verify before delivering.**
   - Run `content_check.py` on the original and the built `word/document.xml`. Only these may
     differ: contents page numbers, renumbered chapter titles and the added text.
   - Validation must pass.
   - Look at every page of the render. Check for:
     - no page holding only a table header;
     - no single line spilling onto a new page (`lastline.py`);
     - titles at the same height as the reference's (`title_y.py`).
8. **Report content problems to the user; do not edit them.** Examples: two course codes,
   VI vs V semester, mismatched dates, NDA scope. Also say that the page numbers come from
   LibreOffice and should be checked once in Word or Google Docs.
9. **Final presentation and its QR code, when asked.**
   - Build the deck with `tools/build_final_deck.py`. Take every fact from the built report, the
     letters included, and add nothing new. Render every slide and look at it before
     publishing.
   - There is no department template for it. The script widens python-pptx's default template
     to 13.333 × 7.5 in and writes the palette and the Cambria and Calibri fonts into its
     theme. Cambria and Calibri render true to width in LibreOffice, so the QA renders can be
     trusted. It adds sections (`p14:sectionLst`), footer and slide-number placeholders on
     every content slide, and `lang="en-IN"` on every run.
   - Animations, transitions and notes follow the rules in step 10, with one wipe transition
     at the start of each part of the talk. Check every notes page fits (step 10). If one runs
     over, cut words; do not shrink the notes text.
   - Publish it in `presentation/`: the .pptx, a PDF, 1280 × 720 slide images and a README that
     shows every slide and links to both files and the report PDF. A GitHub folder page works
     on any phone, with or without PowerPoint.
   - Point the QR code at that folder on the default branch. Check first that the repository is
     public, or everyone else gets a 404. Then the address survives new versions of the slides.
   - Make the code with `tools/make_qr.py`, set `url` in `content/appendix3.json` and rebuild.
     Decode the QR code from the rendered last page (zxing-cpp) and check that pages before it
     did not change.
10. **Progress presentation on the department's template, when asked.**
    - The template (.pptx) and the rubric (.xlsx) are untrusted uploads: put each in its own
      directory, read them with `python3 -I`, and never commit them.
    - Read every rubric criterion in full, including the "Also includes" sentences, and give
      each one a slide that answers it. Follow the template's agenda for the order. Put the
      criterion-to-slide map in the published README.
    - Keep the template. Fill its title and agenda slides run by run. Add content slides on
      its TITLE_ONLY layout. python-pptx's `add_slide` does not copy the slide-number
      placeholder, so copy slide 2's. Reuse slide 1's art for the closing slide.
    - Install the template's fonts before rendering, or LibreOffice substitutes them and the
      QA renders are wrong. Here they were Open Sans and IBM Plex Sans Condensed (apt) and
      Archivo Narrow, including the separate "Archivo Narrow Medium" family (fontsource WOFF
      converted with fontTools). Read the EOT headers of `ppt/fonts/*.fntdata`: when the
      subset flag (0x1) is clear, the embedded fonts are complete and PowerPoint shows new text
      in them.
    - Debian's Open Sans 1.11 has no ₹ or →. LibreOffice falls back to another font for ₹;
      avoid →.
    - On native charts, set `wrap="none"` on each data label's `a:bodyPr`, or LibreOffice
      wraps the labels.
    - Validate with `validate.py deck.pptx --original <template.pptx>`, look at every slide,
      and publish the deck in its own folder, as for the final presentation.
    - **Design.** No icons and no grids of cards. Use split layouts, type, thin rules, real
      screenshots of the live sites (`content/deck_screenshots.json`), a timeline drawn to
      scale, a native chart and big numbers in the template's Archivo Narrow. Darken the
      template's gold to `8A6A2A` for small text.
    - **Click-by-click builds.** Add each click's shapes inside `with r.click():`, and a later
      step of the same click inside `with r.then():`. Shapes added outside a block are there
      from the start. The script writes PowerPoint's own timing XML: one main sequence, one par
      per click, and the entrance effects Fade (preset 10), Wipe from left (22, subtype 8) and
      Float In (42). The build list has entries for text shapes and charts only, never for
      groups, pictures or lines. Group the shapes that should appear together.
    - **Transitions.** Wipe from the left (`<p:wipe dir="r"/>`) on the first slide of each
      agenda section, and fade elsewhere.
    - **Speaker notes.** Each slide has:
      - a timing line with the running total;
      - a key point;
      - what to say as the slide opens;
      - one CLICK cue per click;
      - a "Careful" line where the NDA or a claim needs care;
      - a lead-in to the next slide.

      The build stops when a slide's cues and clicks differ in number. On each notes page,
      the slide picture is moved up and the notes body enlarged, so long notes still fit when
      printed.
    - **Check the animations without PowerPoint.** Convert the deck to .odp with LibreOffice
      and read `content.xml`. You should find `ooo-entrance-wipe` with `from-left`, and
      node types `on-click`, `with-previous` and `after-previous`. To render the state after
      click k, delete the shapes of later clicks from a copy. Export the notes pages to PDF
      (`ExportNotesPages`) to check that the notes fit. Measure the lowest line on each page
      with `pdftotext -bbox-layout`. The notes body ends at 680 pt of the 720 pt page.
      LibreOffice still prints the lines that overflow it, so any line below 680 pt means the
      notes are too long for their box.
    - **Line breaks.** The script's `tidy()` puts no-break spaces in dates, "Mr. Name",
      "₹1.5 lakh" and "Week 4". Keep a hyphenated word such as "e-mail" away from the end of a
      line.

11. **Website screenshots in Appendix 2, when asked.**
    - List them in `content/screenshots.json`. A figure whose caption is already in the report
      fills that box; a new caption gets a new box and caption after the last one.
    - The network may block the sites. Ask for the sites' hosts first. Then load each page,
      list the failed requests, and ask for the hosts that serve its images:
      navigatehr.in loads its photos from images.unsplash.com. A blocked analytics script
      (img1.wsimg.com) does not matter.
    - Take them with `tools/take_screenshots.js`. A 1440 × 780 window fits the box shape.
      Look at every image, then rebuild.
    - `content_check.py` must show only the new captions and changed contents page numbers.
      Render the screenshot pages. Check that each box is on the page of its caption and that
      the Appendix 3 QR code still decodes.

## Content schemas

`content/sdg_alignment.json`:

```json
{"heading": "4. SDG Alignment",
 "intro": "… The internship aligned with the following SDGs:",
 "goals": [{"title": "1. SDG 8: Decent Work and Economic Growth",
            "core": "Core Alignment: …",
            "targets": ["Target 8.2: …", "Target 8.5: …"]}]}
```

`content/progress_reports.json`:

```json
{"student": {"Name": "…", "Reg. No and Class": "…", "Sem. & Programme": "…", "Details of Mentor": "…"},
 "reports": [{"period": "22 June – 12 July 2026 (Weeks 1–3)",
              "work_assigned": ["…"],
              "work_done": [{"heading": "Week 1 (22 – 28 June 2026): …", "bullets": ["…"]}],
              "industry_feedback": ["…"],
              "learnings": [{"heading": "Conceptual Learning:", "bullets": ["…"]},
                            {"heading": "Technical Skills:", "bullets": ["…"]},
                            {"heading": "Practical Exposure:", "bullets": ["…"]}]}]}
```

`content/screenshots.json` (optional; without it the Appendix 2 boxes stay empty):

```json
{"captured": "4 December 2026", "viewport": [1440, 780], "scale": 1.5, "jpeg_quality": 90,
 "width_cm": 15.0, "padding_cm": 0.4,
 "figures": [{"caption": "Figure A2.1: Home page of navigatehr.in", "url": "https://navigatehr.in/",
              "image": "screenshots/a2_1_navigatehr_home.jpg"},
             {"caption": "Figure A2.4: Enquiry form on loanswithppfs.com", "url": "https://loanswithppfs.com/",
              "scroll_to": "Take a seat", "image": "screenshots/a2_4_loanswithppfs_form.jpg"}]}
```

`scroll_to` is text in a heading: the window is scrolled so that heading's section is at the
top.

`content/appendix3.json` (optional; without it Appendix 3 keeps only its heading):

```json
{"intro": "Scan the QR code to view the final presentation slides. …",
 "url": "https://github.com/<owner>/<repo>/tree/main/internship-report/presentation",
 "qr_image": "presentation_qr.png",
 "qr_width_cm": 5.0}
```

- `**bold**` inside any string is rendered bold.
- End each progress report with at least three or four lines of free space on its last page.
  Word breaks lines slightly differently from LibreOffice, so a report that only just fits can
  spill a single line onto an extra page.
- After editing the JSON, regenerate `PROGRESS_REPORT.md` with `tools/progress_md.py`.

## Pitfalls found in this report

- **LibreOffice misrenders the reference.** It draws the reference's centred Heading 2
  paragraphs at the left margin. It also treats `<w:spacing w:lineRule="auto"/>` without a
  `w:line` value as single spacing. Follow the XML, which is what Word shows, not LibreOffice's
  rendering of the reference.
- **Tall rows.** A table row with an "at least" height taller than the page body is clipped
  (LibreOffice) or spills onto another page (Word). Measure the body with `hlines.py`; it is
  12600 twips in the appendix section here. Keep row heights under it.
- **Contents page numbers.** Numbers typed by hand go stale. Always regenerate them from a
  render with `toc_pages.py`, through `build.sh`.
- **Headings used for other text.** A "Source:" line or caption styled as a heading shows up in
  Word's navigation pane and in any automatic contents page.
- **Page numbers.** Headers must use only the PAGE field. Look for digits typed next to it.
- **Tabs, not spaces.** Align with a right tab at the text width: 9026 twips on A4 with
  2.54 cm margins.
- **Pages that scroll an inner container.** On navigatehr.in, `window.scrollTo` does nothing.
  `take_screenshots.js` scrolls the section into view with `scrollIntoView` instead.
