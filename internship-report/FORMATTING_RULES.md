# Formatting rules for the internship report

These are the formatting rules of the **reference report**, another BSc Economics & Analytics
internship report from CHRIST (Deemed to be University), Pune Lavasa Campus, made from the same
college template. The values come from the reference's Word XML (styles, paragraph and table
properties). They were checked by rendering the reference and the corrected report side by side.
The reference itself is not in this repository.

The reference is not always consistent. For example, its sub-headings use six different spacing
combinations, and it makes gaps with empty lines. Where that happens, each rule gives one
consistent value: the most common one, or the spacing the empty lines actually produce on the
page. These are the values `tools/fix_report.py` applies.

## How to read the values

- **Spacing** means Word's *Paragraph → Spacing Before / After*, in points (pt).
- **Line** means *Line spacing → Multiple*:
  - 1.0 is single.
  - 1.15, 1.25 and 1.5 are multiples.
- **Indents** are given in cm (inches in brackets).
- Font sizes are in pt.
- In the XML, 20 twips = 1 pt and `w:sz` counts half-points (`w:sz="24"` = 12 pt).

## 1. Whole document

| Setting | Rule |
|---|---|
| Paper | A4 portrait, 21.0 × 29.7 cm |
| Font | Times New Roman everywhere, including headers, footers, tables and the contents page. Colour black. |
| Body text | 12 pt |
| Reference document defaults | 11 pt, justified, 10 pt before and after, line 1.15, right tab at 15.88 cm. Every paragraph without its own setting inherits these, so set spacing on each paragraph explicitly. |
| Bullet character | ● (black circle), not • or – |
| Page breaks | Start each page title with *Page break before*, or in its own section. Do not use typed blank lines to push text to the next page. |

## 2. Page setup and sections

| Part | Margins (top / bottom / left / right) | Header / footer distance | Header and footer |
|---|---|---|---|
| Cover | 1.75 / 1.61 / 2.54 / 2.54 cm | 1.27 cm | none |
| Front matter: Certificate to List of Tables | 1.75 / 1.61 / 2.54 / 2.54 cm | 1.27 cm | One empty paragraph in each: 10 pt before and after, line 1.15. This decides where the body starts and ends; without it, every title sits about 0.3 in too high. |
| Chapters: 1. Introduction to References | 2.54 cm all round | 1.27 cm | Chapter header and footer (section 3). Page numbers start at 1. |
| Appendices | 2.54 cm all round | 1.27 cm | Appendix header and footer (section 3). Page numbers restart at 1 at Appendix 1. |

Page numbering used in the table of contents:

- Front matter is numbered in lower-case roman numerals, and the certificate is page i. The cover is not numbered.
- Chapters are numbered 1, 2, 3 … from "1. Introduction".
- Appendices are numbered 1, 2, 3 … again from "Appendix 1".

## 3. Headers and footers

The **grey line** is Word's *Horizontal Line*: grey #A0A0A0, 1.5 pt high, full width, centred.

| Where | Element | Rule |
|---|---|---|
| Chapter header | Line 1 | "ECO381A-5L: Industry Project \| Final Report". 12 pt regular, left. The page number (PAGE field, 12 pt) sits at the right margin on a right tab. |
| Chapter header | Line 2 | The report title, 12 pt regular |
| Chapter header | Spacing | 0 pt between the two lines, line 1.15 |
| Chapter header | Grey line | Below line 2. Indent −1.27 cm left and −0.90 cm right, so it runs past both margins. 0 pt before, 10 pt after. |
| Appendix header | One line | Course code at 12 pt, then ": Industry Project \| Student's Reflection" at 9 pt. Page number (PAGE field, 9 pt) at the right margin on a right tab. 10 pt before and after, line 1.15. |
| Appendix header | Grey line | Below the line, same indents. 10 pt before and after. |
| Footer (chapters and appendices) | 1 | Empty 10 pt line, 10 pt before and after |
| Footer (chapters and appendices) | 2 | Grey line, indent −0.95 cm left and −0.58 cm right |
| Footer (chapters and appendices) | 3 | "School of Sciences, CHRIST (Deemed to be University), Pune Lavasa Campus" at 9 pt, left. Register number at 9 pt bold italic, right-aligned on a right tab. 10 pt before and after. |
| All | Tabs, not spaces | Separate left and right text with a right tab at the margin. Never type the page number; use only the PAGE field. |

## 4. Cover page

Every line is centred. The reference makes some gaps with empty lines; the spacing below gives
the same layout.

| Element | Font | Before / after | Line |
|---|---|---|---|
| Report title (2–3 lines) | 24 pt bold | 10 / 10 pt | 1.0 |
| Grey line under the title | — | 10 / 10 pt | 1.15 |
| "An Industry Internship Report Submitted by" | 14 pt bold italic | 10 / 10 pt | 1.15 |
| Student name, in capitals | 14 pt bold | 10 / 0 pt | 1.15 |
| "(Reg No: 24112309, 5 BSc EA )" | 14 pt, **only the register number bold** | 0 / 10 pt | 1.15 |
| "Under the guidance of" | 14 pt | 48.5 / 10 pt | 1.15 |
| Internal guide's name, then (line break) designation | Name 14 pt bold, designation 14 pt | 10 / 0 pt | 1.15 |
| "School of Sciences" | 14 pt | 0 / 0 pt | 1.15 |
| "and" | 14 pt italic | 8 / 18 pt | 1.15 |
| Industry mentor's name | 14 pt bold | 10 / 0 pt | 1.0 |
| Mentor's designation | 14 pt | 0 / 0 pt | 1.0 |
| Mentor's organisation | 14 pt | 0 / 10 pt | 1.0 |
| CHRIST logo | 2.55 in (6.48 cm) wide | 82 / 10 pt | — |
| "School of Sciences" | 14 pt | 10 / 0 pt | 1.15 |
| "CHRIST (Deemed to be University)" | 14 pt | 0 / 0 pt | 1.15 |
| "Pune Lavasa Campus - 'The Hub of Analytics'" | 14 pt | 0 / 10 pt | 1.15 |
| "September 2026 • Academic Year 2026-27" | 14 pt | 10 / 10 pt | 1.15 |

The reference also has the line "Department of Statistics and Data Science" (14 pt) between the
logo and "School of Sciences".

## 5. Certificate

| Element | Rule |
|---|---|
| CHRIST logo | Right-aligned, 2.55 in wide, 10 / 10 pt |
| "CERTIFICATE" | 16 pt bold, centred, 10 / 10 pt, line 1.15 |
| Certificate statement | 12 pt italic; the report title and the student's name and register number are bold italic. Justified. 10 pt before, 45.8 pt after, line 1.15. |
| Signature lines | Two lines: the two names, then the two roles. 12 pt. The left name is at the margin and the right name sits on a **right tab at the right margin** (not spaces). 0 / 0 pt, line 1.25. |
| Grey line | Under the roles line, and again under the internal guide's line |
| "Verified by:" | 12 pt, 10 pt before, 45.8 pt after, line 1.25 |
| Internal guide's line ("Prof. …, School of Sciences") | 12 pt, 0 / 0 pt, line 1.25 |
| "Valued by:" | 12 pt, 10 / 10 pt, line 1.25 |
| "1." | Indent 0.64 cm (0.25 in), 10 pt before, 25.8 pt after |
| "2." | Indent 0.64 cm (0.25 in), 10 pt before, 45.8 pt after |
| "Examination Centre: …" and "Date of Examination:" | 12 pt, 10 / 10 pt, line 1.25 |

## 6. Offer letter and completion certificate

| Element | Rule |
|---|---|
| Page title | 16 pt bold, centred, 10 / 10 pt, line 1.25, keep with next. Starts a new page. |
| Letter images | Centred, 0 / 0 pt, fitted inside the margins |

## 7. Student declaration

| Element | Rule |
|---|---|
| CHRIST logo | Centred, 2.55 in wide, 10 / 10 pt |
| "STUDENT DECLARATION" | 16 pt bold, centred, 10 / 10 pt, line 1.15 |
| Declaration paragraphs | 12 pt italic, justified, first-line indent 1.27 cm (0.5 in). 10 / 10 pt, line 1.25. The last paragraph has 45.8 pt after. |
| Name, register number, class, campus | 12 pt regular, left, 0 / 0 pt, line 1.25 |

## 8. Front-matter pages

| Element | Rule |
|---|---|
| Page titles: About the Company, Internship Details, Abstract, Acknowledgement, Table of Contents, List of Acronyms, List of Figures, List of Tables | **Heading 1** style: 14 pt bold, centred, 0 pt before, 10 pt after, line 1.25, keep with next. Each starts a new page, except "Internship Details" (30 pt before, on the same page as About the Company) and "List of Tables" (on the same page as List of Figures). |
| Paragraphs | 12 pt, justified, 10 / 10 pt, line 1.15 |
| Internship Details bullets | ● 12 pt. Label regular, value bold. 4 / 4 pt, line 1.15, indent 1.27 cm with a 0.64 cm hanging indent. |

## 9. Table of contents

| Element | Rule |
|---|---|
| Entries | 11 pt, 3 pt before, 0 pt after, line 1.0 |
| Bold entries | Front-matter entries, chapter titles and appendix titles |
| Regular entries | Sections (1.1) are indented 0.64 cm and sub-sections (1.1.1) 1.27 cm |
| Page numbers | Right-aligned on a **right tab at the right margin**, with no dot leader. Never typed straight after the text. |
| Links | Each entry links to its heading |
| Numbering | Front matter in roman numerals, chapters from 1, appendices from 1 again (section 2) |

## 10. Lists of acronyms, figures and tables

| Element | Rule |
|---|---|
| Tables | Single black border 1 pt on every cell and no shading (no grey header row). Header row bold. Cell text 12 pt, single-spaced, 0 / 0 pt. Table centred. |
| Columns | Acronyms: Acronym, Full Form. Figures and tables: Sl No, Figure No / Table No, Description / Title, Page No. |

## 11. Chapters

| Element | Rule |
|---|---|
| Chapter title (Heading 1), e.g. "1. Introduction" | 14 pt bold, centred, new page, 0 pt before, 10 pt after, line 1.25 |
| Section heading (Heading 2), e.g. "1.1 Internship Details Overview" | 12 pt bold, **centred**, 12 pt before, 6 pt after, line 1.15, keep with next |
| Sub-section heading (Heading 3), e.g. "1.4.1 Needle …" | 11 pt bold, left, 18 pt before, 6 pt after, line 1.15, keep with next |
| Body paragraph | 12 pt, justified, 0 pt before, 10 pt after, line 1.15. Use 10 pt before when it directly follows a table. |
| Bullets | ● 12 pt, 4 / 4 pt, line 1.15, indent 1.27 cm with a 0.64 cm hanging indent |
| Table caption (above the table) | "Table 2.1:" bold, then the title regular. 12 pt, centred, 11 pt before, 0 pt after, line 1.5, keep with next. |
| Table | 1 pt black grid, no shading, header row bold, 12 pt, single-spaced, 0 / 0 pt in cells |
| Source line (under a table or figure) | "Source:" italic, then the source regular. 12 pt, centred, 11 pt before, 10 pt after, line 1.0. **Normal text, never a heading style.** |
| Figure | Image centred, 10 pt before, 0 pt after, keep with next |
| Figure caption (below the figure) | "Figure 2.1:" bold, then the title regular. 12 pt, centred, 0 pt before, 10 pt after (0 pt when a Source line follows), line 1.15. |

## 12. SDG Alignment chapter

This chapter comes after On-Field Experiences, so the Conclusion and the References become
chapters 5 and 6.

| Element | Rule |
|---|---|
| "4. SDG Alignment" | Heading 1, as the other chapters |
| Introduction paragraph | 12 pt, justified, 0 pt before, 16 pt after, line 1.15. It ends with "…aligned with the following SDGs:". |
| Goal title, e.g. "1. SDG 8: Decent Work and Economic Growth" | 12 pt bold, indent 1.11 cm (0.44 in), 0 / 0 pt |
| "Core Alignment: …" | 12 pt, indent 1.59 cm (0.63 in), 0 pt before, 16 pt after |
| "Key Targets Addressed:" | 12 pt, indent 1.59 cm, 0 / 0 pt |
| "Target 8.2: …" lines | 12 pt, indent 2.54 cm (1 in), 0 / 0 pt. The last target of each goal has 16 pt after. |
| Order | Goals are numbered 1, 2, 3 … with the most relevant SDG first. Each goal has Core Alignment, then Key Targets Addressed, then its targets. |

## 13. Conclusion and references

| Element | Rule |
|---|---|
| "5. Conclusion" | Heading 1, then body paragraphs as in the chapters |
| "6. References" | Heading 1 |
| Reference entries | 12 pt, left-aligned. "[n]", a tab, then the entry, with a 1 cm hanging indent so the second line lines up with the first. Line 1.0, 0 pt before, 12 pt after. Titles of books, journals and reports in italics. |

## 14. Appendix 1: Learning and Reflection

| Element | Rule |
|---|---|
| Title | Heading 1 |
| Boxes | Five boxes, one per topic: Connections and Experiences; Learnings at Workplace; Technical Learnings through Industry Project; Understanding of Roles & Responsibilities; Personal Contribution & Growth |
| Box table | One-column table, 18.14 cm (7.14 in) wide, starting 1.16 cm to the left of the margin. 1 pt black border, cell margins 0.18 cm. |
| Header row | Topic in 11 pt bold, a line break, then the description in 11 pt regular. Centred, 0 / 0 pt, line 1.0. |
| Writing space | Row 2 fills the rest of the first page: 20.5 cm high. On the first box it is 19.6 cm, because the appendix title shares the page. Row 3 fills the whole next page: 21.9 cm. |
| Layout | Each box starts on a new page and takes two pages, so the appendix is 10 pages |

## 15. Appendix 2: Progress Reports

| Element | Rule |
|---|---|
| Title | "Appendix 2: Progress Reports", Heading 1 |
| Report heading | "Internship Progress Report N": 12 pt bold, centred, 10 / 10 pt, line 1.15. Each report starts on a new page. |
| Student table | Two columns. Labels in bold: Name; Reg. No and Class; Sem. & Programme; Progress Period; Details of Mentor. Values 12 pt. Single black borders 0.5 pt. Cell margins 0.18 cm top and bottom, 0.21 cm left and right. 0 / 0 pt, line 1.0. |
| "Progress Details" | 12 pt bold, centred, 12 pt before, 8 pt after, line 1.0 |
| Details table | Two columns, same borders. Labels in bold and aligned to the top of the cell. |
| Row "Details of Work Done and Personal Contribution" | "Work Assigned:" in bold, then the work assigned, then a bold heading per week or block, each followed by bullets |
| Row "Feedback given from Industry Mentor" | "Industry Guide:" in bold followed by bullets, then "Internal Guide:" in bold with room for the guide's feedback |
| Row "Learnings" | "Conceptual Learning:", "Technical Skills:" and "Practical Exposure:" in bold, each followed by bullets |
| Paragraphs in the details table | 12 pt, 8 pt before, 3 pt after, line 1.0 |
| Bullets in the details table | ● 12 pt, indent 0.89 cm with a 0.46 cm hanging indent, 0 pt before, 3 pt after, line 1.0 |
| Supporting screenshots | "Supporting Screenshots" 12 pt bold, centred, on a new page. Captions "Figure A2.1: …" as for chapter figures. |
| Screenshot boxes | One-cell table, full text width, 1 pt black border, content centred vertically. The screenshot is 15 cm wide, centred, with a 0.5 pt grey (A6A6A6) outline. The row is at least the picture's height plus 0.4 cm above and below, cannot break across pages, and keeps with its caption. Two boxes and captions to a page. |

The reference's two progress tables are 16.51 cm wide: columns of 4.23 + 12.28 cm and
4.59 + 11.92 cm. The corrected report keeps the same proportions inside its 15.92 cm text width
(4.08 + 11.84 cm and 4.42 + 11.50 cm), so the tables do not stick out past the right margin.

## 16. Appendix 3

The title "Appendix 3: Final Presentation Slides" is Heading 1 and starts a new page.

This report puts a QR code to the slides under the title instead of printed slides. The layout
below is this report's own, not taken from the reference:

| Element | Rule |
|---|---|
| Line of text | What the QR code opens, 12 pt, centred, 10 / 10 pt, line 1.15 |
| QR code | Inline picture 5.0 × 5.0 cm, centred, 12 pt before, 6 pt after, line 1.0, kept with the next line |
| URL | 10 pt, centred, 0 / 10 pt, line 1.0, on one line. A link in the .docx and the PDF, black and not underlined, so it prints as plain text. |
| QR code image | Black on white, error correction level Q (survives about 25% damage), a quiet zone of 4 modules. `tools/make_qr.py` makes it and checks that it decodes back to the URL. |

At 5 cm each module of the code is about 0.9 mm, which a phone reads easily from a printed page.
