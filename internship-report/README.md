# Internship report: AI-Assisted Recruitment Technology and Full-Stack Web Development

This is my industry internship report for the BSc in Economics & Analytics at CHRIST (Deemed to
be University), Pune Lavasa Campus. The internship was at Navigate Human Resources Consultants,
Ahmedabad.

The report was reformatted to match a reference report built on the same college template. Two
things were added:

- an SDG Alignment chapter;
- week-by-week progress reports.

None of the existing text was changed.

## Files

| Path | What it is |
|---|---|
| [`report/Internship_Report_Abhimanyu_Sharma.docx`](report/Internship_Report_Abhimanyu_Sharma.docx) | The corrected report in Word format, 66 pages |
| [`report/Internship_Report_Abhimanyu_Sharma.pdf`](report/Internship_Report_Abhimanyu_Sharma.pdf) | The same report as a PDF, rendered with LibreOffice |
| [`FORMATTING_RULES.md`](FORMATTING_RULES.md) | The exact formatting rules for every section: fonts, sizes, spacing, indents, tables, headers and footers |
| [`FIXES.md`](FIXES.md) | What was wrong, section by section, how each problem was fixed, and nine points to check before submitting |
| [`PROGRESS_REPORT.md`](PROGRESS_REPORT.md) | The week-by-week progress report, 22 June to 16 November 2026. The report has the same text in Appendix 2. |
| [`APPENDIX_1_HANDWRITTEN.md`](APPENDIX_1_HANDWRITTEN.md) | The text to write by hand in the five Appendix 1 reflection boxes, with how much fits on each page |
| [`content/`](content) | The new text: `sdg_alignment.json` (chapter 4) and `progress_reports.json` (Appendix 2) |
| [`source/`](source) | The original report, untouched |
| [`tools/`](tools) | The scripts that build and check the report |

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

## Before you submit

Write the five Appendix 1 boxes by hand after printing. The text is in
[APPENDIX_1_HANDWRITTEN.md](APPENDIX_1_HANDWRITTEN.md).

Read the last section of [FIXES.md](FIXES.md). It lists nine content points that were left
unchanged on purpose:

- the course code ECO381A-5L vs SCI381A-5L;
- VI vs V semester;
- 16 vs 18 August as the end of the first term;
- the missing department line on the cover;
- Appendix 3, which has no slides yet;
- the empty screenshot boxes;
- the NDA scope;
- two other points.
