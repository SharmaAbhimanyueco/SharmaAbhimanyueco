# What was wrong and what was fixed

This compares the original report (`source/`) with the reference report, section by section.
For each section it lists every formatting difference and how `tools/fix_report.py` corrects it.
[FORMATTING_RULES.md](FORMATTING_RULES.md) has the target values.

## The text was not changed

`tools/content_check.py` compares every paragraph of the original with the corrected report:

- All 372 chapter paragraphs, from "1. Introduction" to the end of the Conclusion, are still
  there, word for word and in the same order.
- So are the 23 references and every paragraph of the front matter, captions and appendices.

The only text changes are these:

- **Table of contents and lists of figures and tables.** Page numbers recalculated, a tab before
  each number, and an entry for the new chapter "4. SDG Alignment".
- **Chapter numbers.** "4. Conclusion" became "5. Conclusion" and "5. References" became
  "6. References", because the SDG chapter is now chapter 4, as in the reference.
- **Tabs instead of spaces.** Runs of spaces became one tab in:
  - the certificate's two signature lines;
  - the footers;
  - the references, where a tab now follows "[n]".
- **Appendix header.** A typed "2" in front of the page-number field was removed (see
  "Headers and footers").
- **Appendix 1.** The five box titles were moved into the five boxes. Their wording is unchanged.
- **New text.** The SDG Alignment chapter and the six progress reports in Appendix 2 were
  added. Both are in `content/`.
- **Appendix 3.** A line of text, a QR code and the URL it opens were added under the heading.
  They lead to the final presentation in [`presentation/`](presentation). The text is in
  `content/appendix3.json`.

## Page setup

| Original | Fixed |
|---|---|
| 2.54 cm margins on every page; header and footer at 1.25 cm | Cover and front matter: top 1.75 cm, bottom 1.61 cm. Header and footer at 1.27 cm throughout. Same as the reference. |
| Front-matter header and footer were empty paragraphs with no spacing, so the body of every front-matter page started about 0.3 in higher than in the reference | Each has one empty paragraph, 10 pt before and after, line 1.15, as in the reference. Titles now sit at the same height as the reference's. |
| Appendix pages continued the chapter numbering (22, 23, …), although the contents page numbered the appendices from 1 | Page numbers restart at 1 at Appendix 1, as in the reference |

## Cover

| Original | Fixed |
|---|---|
| Title: 12 pt before, 8 pt after | 10 / 10 pt |
| The line under the title was the border of an indented empty paragraph | A grey horizontal line, as in the reference |
| Gaps between the blocks were set with assorted values from 2 to 20 pt, all at single spacing | The reference's gaps (FORMATTING_RULES.md §4) and line spacing (1.15, single for the mentor block) |
| The whole "(Reg No: 24112309, 5 BSc EA )" line was bold | Only the register number is bold, as in the reference |
| Logo 2.60 in wide | 2.55 in, as in the reference |

## Certificate

| Original | Fixed |
|---|---|
| Logo at its original size | 2.55 in wide, right-aligned |
| "CERTIFICATE": 0 pt before, 12 pt after | 10 / 10 pt |
| Statement: line 1.25, 30 pt after | Line 1.15, 10 pt before, 45.8 pt after |
| The right-hand name and role ("Dr Lija Jacob", "Head of the Department") were pushed right with dozens of spaces, so they drift whenever the font or text changes | One right tab at the margin |
| No lines under the signature blocks | A grey line under the two roles and another under the internal guide, as in the reference |
| "Verified by", "Valued by", "1.", "2.", "Examination Centre" and "Date of Examination" used assorted gaps at line 1.15 | The reference's gaps at line 1.25. "1." and "2." are indented 0.64 cm. |

## Offer letter and completion certificate

| Original | Fixed |
|---|---|
| Titles: 0 pt before, 4 pt after, line 1.15 | 10 / 10 pt, line 1.25 |
| Images: 3 pt before and after | 0 / 0 pt |

## Student declaration

| Original | Fixed |
|---|---|
| Logo at its original size | 2.55 in wide, centred |
| Title: 0 pt before, 12 pt after | 10 / 10 pt |
| Paragraphs: 0 pt before, 10 pt after | 10 / 10 pt. The last paragraph has 45.8 pt after, so the signature block sits where the reference's does. |
| Name block at line 1.15 | Line 1.25 |

## Front-matter pages

| Original | Fixed |
|---|---|
| Page titles (About the Company, Internship Details, Abstract, Acknowledgement, Table of Contents, List of Acronyms, List of Figures, List of Tables) were ordinary paragraphs formatted by hand | Heading 1 style, as in the reference: 14 pt bold, centred, 0 / 10 pt, line 1.25 |
| About the Company text: 11 pt, 0 / 6 pt | 12 pt, 10 / 10 pt, line 1.15, justified |
| Abstract and Acknowledgement text: 11 pt, 0 / 8 pt, line 1.25 | 12 pt, 10 / 10 pt, line 1.15 |
| Internship Details bullets: 11 pt, 0 / 3 pt | 12 pt, 4 / 4 pt |

## Table of contents

| Original | Fixed |
|---|---|
| Page numbers were typed straight after the entry, with no tab, so the page showed "Certificatei", "Offer Letterii", "2. Project Details5" | Every number is right-aligned at the margin on a tab |
| "Acknowledgement" and "List of Acronyms" had no page number | All 61 entries have one |
| Numbers were typed by hand, so they cannot follow the text when it moves. In a rendering of the original, "3. On-Field Experiences", "4. Conclusion" and "5. References" were each listed one or two pages early. | Every number is read from the rendered report. The build repeats until two passes agree. |
| Entries were plain text | Each entry links to its heading |
| No entry for the SDG chapter | "4. SDG Alignment" added, and the Conclusion and References renumbered |

## Lists of acronyms, figures and tables

| Original | Fixed |
|---|---|
| 0.5 pt borders, grey (D9D9D9) header row, 11 pt text | 1 pt black borders, no shading, 12 pt, header row bold. Tables centred. |
| Page numbers typed by hand | Read from the rendered report, as for the contents page |

## Chapters

| Original | Fixed |
|---|---|
| Chapter titles: 0 pt before, 12 pt after, single spacing | Heading 1: 0 / 10 pt, line 1.25 |
| Section headings (1.1, 2.1, …) were left-aligned | Centred, 12 pt bold, 12 / 6 pt, as in the reference |
| Sub-section headings (1.4.1, …): 9 pt before, 5 pt after | 11 pt bold, left, 18 / 6 pt, line 1.15 |
| Body text: 11 pt, 0 / 6 pt | 12 pt, 0 / 10 pt, line 1.15, justified |
| Bullets: 11 pt, 0 / 4 pt, "•" | 12 pt, 4 / 4 pt, "●", as in the reference |
| Tables: 0.5 pt borders, grey header row, 10 pt text | 1 pt black grid, no shading, 12 pt, single-spaced cells |
| Captions: the whole caption bold, 10 pt | Only "Table 2.1:" or "Figure 2.1:" bold, the title regular, 12 pt. Table captions above the table at line 1.5, figure captions below the figure. |
| **"Source: Compiled by Author" under Table 1.1 was styled as Heading 2.** It showed up as a section heading in Word's navigation pane, and would have entered an automatic table of contents. | A normal Source line: "Source:" italic, 12 pt, centred |
| Source lines in assorted formats | All the same: 11 pt before, 10 pt after, single spacing |

## SDG Alignment (new chapter 4)

The reference has an SDG Alignment chapter between On-Field Experiences and the Conclusion; the
original did not. It was added in the reference's layout. It covers five goals: SDG 8, SDG 9,
SDG 10, SDG 4 and SDG 12. The target wording is cited to UN resolution A/RES/70/1, which is
already reference [21]. The text is in `content/sdg_alignment.json`.

## References

| Original | Fixed |
|---|---|
| The paragraphs had a 1 cm hanging indent and tab stop, but "[1]" ran straight into the text, so the second line of each entry did not line up with the first | A tab after "[n]", so every line of the entry starts at 1 cm |
| 11 pt, line 1.1, 5 pt after | 12 pt, single spacing, 12 pt after |

## Headers and footers

| Original | Fixed |
|---|---|
| **The Appendix 1 header had a "2" typed in front of the page-number field**, so every Appendix 1 page showed a stray "2" beside its page number | The typed "2" removed |
| The lines under the appendix headers and above every footer were paragraph borders | The reference's grey horizontal line everywhere |
| Two footers pushed the register number to the right with spaces | A right tab at the margin |
| The Appendix 2 and 3 header had the course code in italics | Regular, as in the Appendix 1 header and the reference |
| Header and footer spacing set by hand | The reference's spacing (FORMATTING_RULES.md §3) |

## Appendix 1: Learning and Reflection

| Original | Fixed |
|---|---|
| Only the first topic ("Connections and Experiences") was in a box. The other four were a plain title and description, one per page, with no box to write in. | Five boxes, one per topic, two pages each (10 pages), with the same row structure as the reference |

## Appendix 2: Progress Reports

The original had only the two screenshot boxes. Six progress reports covering 21 weeks were
added before them, in the reference's layout. The text is in `content/progress_reports.json`;
a readable copy is in [PROGRESS_REPORT.md](PROGRESS_REPORT.md).

The two screenshot boxes were empty in the original. They now show the navigatehr.in home page
(Figure A2.1) and the Navigate Wisdom blog (Figure A2.2), as their captions say. Two boxes in
the same format were added after them for loanswithppfs.com: its home page (Figure A2.3) and
its enquiry form (Figure A2.4). Those two captions are the only new text.

The screenshots were taken from the live sites on 4 December 2026, in a 1440 × 780 desktop
window, with `tools/take_screenshots.js`. `content/screenshots.json` lists them. Each is 15 cm
wide, centred in its box with a thin grey outline. Each box stays on the page of its caption,
two boxes to a page. The layout is in [FORMATTING_RULES.md](FORMATTING_RULES.md) §15.

## Appendix 3: Final Presentation Slides

The original had only the heading. It now has a line saying what the QR code opens, the QR code
(5 cm) and the URL as a link. The QR code opens [`presentation/`](presentation), which shows
every slide and has the slides as a PowerPoint file and a PDF. The layout is in
[FORMATTING_RULES.md](FORMATTING_RULES.md) §16. Adding the QR code did not change the page count.
The loanswithppfs.com screenshots later added one page before Appendix 3, so the report is now
67 pages and the contents entry for Appendix 3 moved from page 25 to page 26.

## Deliberate differences from the reference

- **Progress-report tables.** Their width is fitted to this report's 15.92 cm text width; the
  reference's tables are 16.51 cm and stick out past the right margin.
- **References.** They use a hanging indent with a tab. The reference indents every line by
  1 cm and separates entries with empty lines.
- **Appendix 1 row heights.** The first box's writing row (19.6 cm) and the second-page rows
  (21.9 cm) are slightly shorter than the reference's (20.0 cm and 22.7–23.0 cm). The
  reference's heights do not fit the page, so the reference itself renders with a header-only
  page before every box (15 pages instead of 10).
- **Section-heading alignment.** Section headings are centred, as the reference's XML says.
  LibreOffice ignores that setting and draws the reference's section headings at the left
  margin; Word centres them.

## Not changed: please check these yourself

These are content questions, so they were left as they are.

1. **Course code.** "ECO381A-5L" appears in the certificate, the declaration, the chapter
   header and the Appendix 1 header. "SCI381A-5L" appears in §1.1 and in the Appendix 2 and 3
   header.
2. **Semester.** The certificate says "during the VI semester" and, later, "V Semester
   Bachelor of Science". The declaration says "V semester".
3. **End date of the first term.** Internship Details says 18 August 2026; §1.1 says
   16 August 2026.
4. **Cover.** The reference has "Department of Statistics and Data Science" above
   "School of Sciences"; this cover does not.
5. **Appendix 1 heading.** The contents entry reads "Appendix 1: Learning and Reflection
   (Handwritten)"; the heading has no "(Handwritten)".
6. **Appendix 3.** It has a QR code to the slides instead of printed slides. If your
   department wants the slides on paper, print them from [`presentation/`](presentation) and
   add them after the QR code. (The Appendix 2 screenshot boxes, which were empty, are now
   filled; see above.)
7. **Start date.** §1.1 and Internship Details give 13 July 2026 as the start date. Progress
   report 1 covers 22 June to 12 July 2026, the website work done before the formal internship,
   as you described.
8. **Confidentiality.** Chapter 1 says that, because of the NDA, the report describes Needle
   "without its internal design". The SDG chapter, the progress reports and the presentation
   now name the retrieval methods (BM25, vector search, memory data files), the Gemini API and
   the cost figures, as you asked. The report and the slides are public on GitHub, and the QR
   code points there. Check that this is within what the NDA allows.
9. **Page numbers.** They were measured from the LibreOffice rendering. Word or Google Docs can
   break a page a few lines differently, so check the contents page once in the program you
   print from.
