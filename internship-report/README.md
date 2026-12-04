# Internship report: AI-Assisted Recruitment Technology and Full-Stack Web Development

This is my industry internship report for the BSc in Economics & Analytics at CHRIST (Deemed to
be University), Pune Lavasa Campus. The internship was at Navigate Human Resources Consultants,
Ahmedabad.

The report was reformatted to match a reference report built on the same college template. Three
things were added:

- an SDG Alignment chapter;
- week-by-week progress reports;
- the final presentation, with a QR code to it in Appendix 3.

None of the existing text was changed.

The folder also has [Progress Presentation 1](progress-presentation-1), built on the
department's template and mapped to its rubric. Its slides build click by click and have speaker
notes for every click.

## Files

| Path | What it is |
|---|---|
| [`report/Internship_Report_Abhimanyu_Sharma.docx`](report/Internship_Report_Abhimanyu_Sharma.docx) | The corrected report in Word format, 67 pages |
| [`report/Internship_Report_Abhimanyu_Sharma.pdf`](report/Internship_Report_Abhimanyu_Sharma.pdf) | The same report as a PDF, rendered with LibreOffice |
| [`FORMATTING_RULES.md`](FORMATTING_RULES.md) | The exact formatting rules for every section: fonts, sizes, spacing, indents, tables, headers and footers |
| [`FIXES.md`](FIXES.md) | What was wrong, section by section, how each problem was fixed, and nine points to check before submitting |
| [`PROGRESS_REPORT.md`](PROGRESS_REPORT.md) | The week-by-week progress report, 22 June to 16 November 2026. The report has the same text in Appendix 2. |
| [`APPENDIX_1_HANDWRITTEN.md`](APPENDIX_1_HANDWRITTEN.md) | The text to write by hand in the five Appendix 1 reflection boxes, with how much fits on each page |
| [`presentation/`](presentation) | The final presentation: 18 slides as a PowerPoint file and a PDF, and a page that shows every slide. The QR codes in Appendix 3 and on the last slide open this page. |
| [`progress-presentation-1/`](progress-presentation-1) | Progress Presentation 1 on the department's template: 17 slides that build click by click, as a PowerPoint file and a PDF, and a page that shows every slide, a rehearsal plan and which slides answer each rubric criterion |
| [`content/`](content) | The new text and pictures: `sdg_alignment.json` (chapter 4), `progress_reports.json` (Appendix 2), `screenshots.json` with the website screenshots in `screenshots/` (end of Appendix 2), `deck_screenshots.json` for two more screenshots used only in Progress Presentation 1, and `appendix3.json` with `presentation_qr.png` (Appendix 3) |
| [`source/`](source) | The original report, untouched |
| [`tools/`](tools) | The scripts that build and check the report; `take_screenshots.js` for the website screenshots; `build_final_deck.py` and `make_qr.py` for the final presentation and its QR code; `build_progress_deck.py` for Progress Presentation 1 |

## What changed

- **Formatting.** Every section now follows the reference: cover, certificate, letters,
  declaration, front matter, contents page, lists, chapters, captions, tables, references,
  headers, footers and appendices.
  - Body text went from 11 to 12 pt.
  - Section headings are centred.
  - The grey header and footer lines match the reference.
  - Alignment uses tab stops instead of typed spaces.
- **Contents page.** Page numbers are right-aligned and linked to their headings. They are read
  from the rendered report, not typed by hand.
- **New chapter "4. SDG Alignment".** It covers SDG 8, 9, 10, 4 and 12. The Conclusion and
  References are now chapters 5 and 6.
- **Appendix 1.** Rebuilt as five two-page reflection boxes, as in the reference.
- **Appendix 2.** Six progress reports covering 21 weeks:
  1. the navigatehr.in and loanswithppfs.com redesigns;
  2. the Streamlit résumé-matcher prototype and the move to production;
  3. the pilot and the interface rework;
  4. the cost review and the memory data files;
  5. BM25 and hybrid retrieval, which brought the AI cost down from about ₹1.5 lakh to about
     ₹2,500 a month;
  6. stabilisation and handover.
- **Website screenshots.** The two boxes at the end of Appendix 2, which the original left
  empty, now show the navigatehr.in home page (Figure A2.1) and the Navigate Wisdom blog
  (Figure A2.2). Two new boxes in the same format show the loanswithppfs.com home page
  (Figure A2.3) and its enquiry form (Figure A2.4). They were taken from the live sites on
  4 December 2026.
- **Appendix 3.** A QR code that opens the final presentation, with a line saying what it opens
  and the URL as a link.

The report is 67 pages. The loanswithppfs.com screenshots added one page before Appendix 3.

[FIXES.md](FIXES.md) lists every change.

## Rebuilding the report

The tools need:

- python3 with `lxml`;
- LibreOffice (`soffice`);
- poppler-utils (`pdftotext`, `pdfinfo`, `pdftoppm`).

From this folder, run:

```bash
tools/build.sh source/Internship_Report_Abhimanyu_Sharma_original.docx content /tmp/report-build
```

The script:

1. formats the original (`tools/fix_report.py`);
2. renders the result to PDF;
3. reads the page of every contents entry and caption back from the PDF (`tools/toc_pages.py`);
4. rebuilds until two passes give the same page numbers.

The output is `/tmp/report-build/report.docx` and `report.pdf`.

If `DOCX_SKILL` points to Claude's docx skill, the build also merges runs and validates the
file. The published report was built that way.

To change the progress reports or the SDG chapter, edit the JSON in `content/` and rebuild.
Then regenerate the readable copy:

```bash
python3 tools/progress_md.py content/progress_reports.json PROGRESS_REPORT.md
```

### Retaking the website screenshots

`content/screenshots.json` lists the four screenshots: the caption each one goes above, the page
address and the image file. To take them again, for example after a site changes, run this from
this folder:

```bash
node tools/take_screenshots.js content/screenshots.json
```

It needs Node.js with Playwright and its Chromium, and a network that reaches the sites and
images.unsplash.com, where navigatehr.in keeps its photos. Each screenshot is a 1440 × 780
desktop window, which fits the shape of the boxes. Then rebuild the report.

`content/deck_screenshots.json` lists two more navigatehr.in screenshots, used only on slides 3
and 11 of Progress Presentation 1. Pass that file to the same script to take them again.

`tools/fix_report.py` puts each image in the box above its caption. A caption the original does
not have, such as Figures A2.3 and A2.4, gets a new box in the same format after the last one.

## Checking a build

To prove no text was changed, unzip the original and the build into two folders, then compare
the two `document.xml` files:

```bash
python3 tools/content_check.py original/word/document.xml build/word/document.xml
```

It lists:

- every original paragraph that is not in the build word for word;
- every new paragraph.

Expect only the contents page numbers, the renumbered chapter titles and the added text.

The `tools/analysis/` folder has the comparison tools:

| Tool | What it does |
|---|---|
| `sbs.py` | Puts two PDFs' pages side by side |
| `contact.py` | Makes contact sheets of page thumbnails |
| `title_y.py` | Shows where a title sits on its page |
| `lastline.py` | Shows how full each page is, which catches a single line spilling onto a new page |
| `hlines.py` | Measures table and box borders |
| `dump_fmt.py`, `outline.py`, `pdump.py`, `tdump.py`, `px.py`, `fmt_stats.py` | Dump a .docx's formatting so it can be compared with another |

The project skill `.claude/skills/internship-report-formatting` explains the whole workflow for
the next report.

## The presentation

[`presentation/`](presentation) has the final presentation, 18 slides with speaker notes for
about 14 minutes:

- `Final_Presentation_Abhimanyu_Sharma.pptx`, to present from;
- the same slides as a PDF;
- `README.md`, the page the QR codes open. It shows every slide, gives a rehearsal plan and links
  to both files and to the report.

The slides use the navigatehr.in palette and follow its redesign's rule: no icons and no grids
of cards. They show real material instead: screenshots of the live websites, a timeline drawn to
scale and a cost chart made of squares. They build click by click: 56 clicks, two to six on each
content slide. Slides 2, 5, 7, 13 and 17, where a new part of the talk starts, wipe in, and the
others fade. Each slide's notes give its time, its key point, one CLICK cue for each click and a line into the next
slide. Present from the PowerPoint file in Presenter View. The PDF shows each slide after its
last click.

Both QR codes, in Appendix 3 and on the last slide, encode
`https://github.com/SharmaAbhimanyueco/SharmaAbhimanyueco/tree/main/internship-report/presentation`.
The address stays the same when the files in that folder change, so you can replace the slides
with your own without reprinting the report. Replace both files and the images in `slides/`.

### Rebuilding the slides

`tools/build_final_deck.py` builds the deck with python-pptx. It uses the animation, transition
and notes helpers in `tools/build_progress_deck.py`, so keep the two scripts together. The slide
text is in the script's `s_*` functions, one for each slide, and the speaker notes are in its
`NOTES` table. The website screenshots come from `content/screenshots/`. The script stops if a
slide's CLICK cues and its clicks differ in number.

It needs:

- `python-pptx` (`pip install python-pptx`);
- `segno` for the QR code (`pip install segno`), and `zxing-cpp` and `Pillow` for the check that
  the code decodes back to its URL.

From this folder, make a working folder:

```bash
mkdir -p /tmp/deck
```

Make the navy QR code for the last slide:

```bash
python3 tools/make_qr.py https://github.com/SharmaAbhimanyueco/SharmaAbhimanyueco/tree/main/internship-report/presentation /tmp/deck/qr.png --color 14213D
```

Take the university logo from the original report:

```bash
python3 -I -c 'import sys, zipfile; open(sys.argv[2], "wb").write(zipfile.ZipFile(sys.argv[1]).read("word/media/image9.png"))' source/Internship_Report_Abhimanyu_Sharma_original.docx /tmp/deck/logo.png
```

Build the deck:

```bash
python3 tools/build_final_deck.py /tmp/deck/deck.pptx /tmp/deck/logo.png /tmp/deck/qr.png
```

Render it to PDF:

```bash
soffice --headless --convert-to pdf --outdir /tmp/deck /tmp/deck/deck.pptx
```

Make the slide images for the page:

```bash
pdftoppm -jpeg -jpegopt quality=85 -scale-to-x 1280 -scale-to-y 720 /tmp/deck/deck.pdf presentation/slides/slide
```

Then copy `deck.pptx` and `deck.pdf` over the two files in `presentation/`.

The black QR code in the report is `content/presentation_qr.png`. If the address ever changes,
remake it with `tools/make_qr.py`, change `url` in `content/appendix3.json`, rebuild the report
and remake the navy code for the deck.

## Progress Presentation 1

[`progress-presentation-1/`](progress-presentation-1) has the progress presentation, built on
the department's `Progress_Presentation_1.pptx` template:

- `Progress_Presentation_1_Abhimanyu_Sharma.pptx`, 17 slides with speaker notes for about
  13 minutes;
- the same slides as a PDF;
- `README.md`, which shows every slide, gives a rehearsal plan and maps the five rubric criteria
  to the slides that answer them.

The template's title and agenda slides, layouts, logos, footer band and fonts are kept. Every
fact comes from the report, its letters and the progress reports. That README also explains how
to rebuild the slides with `tools/build_progress_deck.py`. The template and the rubric are not
in this repository.

The slides build click by click: 51 clicks, two to six on each content slide. The first slide of
each agenda section wipes in, and the others fade. Each slide's notes give its time, its key
point, one CLICK cue for each click with what to say, and a line into the next slide. Present
from the PowerPoint file in Presenter View. The PDF shows each slide after its last click.

Before presenting:

- **Rehearse with the clicks.** Each CLICK cue in the notes matches one click on the slide.
- **Show a sample.** The technical-content criterion asks for samples or demos. Slides 3, 10
  and 11 show screenshots of the live websites. You can also open navigatehr.in during
  slide 10.
- **Check the NDA.** Slides 7 to 9 name BM25, vector search, the Gemini API and the cost
  figures, at the level the report gives them. Confirm with the company that this is fine to
  show.
- **Check the title slide.** It keeps the template's "Semester VI" line and gives the class as
  "5 BSc EA", as the report does.

## Before you submit

Write the five Appendix 1 boxes by hand after printing. The text is in
[APPENDIX_1_HANDWRITTEN.md](APPENDIX_1_HANDWRITTEN.md).

Scan the printed QR code in Appendix 3 once with your phone to check that it opens the slides.

Read the last section of [FIXES.md](FIXES.md). It lists nine content points that were left
unchanged on purpose:

- the course code ECO381A-5L vs SCI381A-5L;
- VI vs V semester;
- 16 vs 18 August as the end of the first term;
- the missing department line on the cover;
- Appendix 3, which has a QR code instead of printed slides;
- the NDA scope;
- three other points.
