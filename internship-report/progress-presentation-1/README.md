# Progress Presentation 1

**Software Engineering Intern – AI & Full-Stack Development**

Industry internship at Navigate Human Resources Consultants, Ahmedabad, 13 July to 16 November
2026. Website work for the company began earlier, on 22 June, so the slides cover 21 weeks.

Abhimanyu Sharma · Reg. No. 24112309 · 5 BSc EA · School of Sciences, CHRIST (Deemed to be
University), Pune Lavasa Campus · Under the guidance of Prof. Milan Chakraborty

- [Download the slides as a PowerPoint file](Progress_Presentation_1_Abhimanyu_Sharma.pptx?raw=true)
- [View the slides as a PDF](Progress_Presentation_1_Abhimanyu_Sharma.pdf)
- [Read the full internship report (PDF)](../report/Internship_Report_Abhimanyu_Sharma.pdf)

The slides are built on the department's Progress Presentation 1 template. Its title and agenda
slides, layouts, logos, footer band and fonts are kept, and the slides follow its six-part
agenda. There are 17 slides, with speaker notes for about 12 minutes of talking.

## Rubric coverage

Each criterion is marked out of 5, for 25 in total.

| Criterion | What it asks for | Slides |
|---|---|---|
| Connecting Classroom Learnings & Sharing Relevant Experiences | Links between classroom learning and the industry experience, and how relevant the project is to that learning | 13, with the cost economics on 9 |
| Learnings at Workplace | The challenges, opportunities and learnings at the workplace | 14, with the launch-day problems on 11 |
| Presentation of Technical Content | Learnings, progress and work completed, with the technical detail kept, and samples or demos | 6 to 11 |
| Understanding of Internship & Role | The role's expectations and the performance against them, and the allotted work and projects | 4 to 6, with the projects on 7 and 10 |
| Critical Analysis on Personal Contribution & Growth | Contribution to the objectives, and personal contribution to the allotted projects | 15 and 16 |

| Agenda section | Slides |
|---|---|
| About the Company | 3 |
| Overview on the Internship | 4 to 6 |
| Assigned Project 1: Needle | 7 to 9 |
| Assigned Project 2: the websites | 10 and 11 |
| Feedback and Future Plans | 12 |
| Learning Outcomes: Experiences and Challenges | 13 to 16 |

## Slides

### 1. Title

![Slide 1: Software Engineering Intern – AI & Full-Stack Development](slides/slide-01.jpg)

### 2. Agenda of Presentation

![Slide 2: Agenda of Presentation](slides/slide-02.jpg)

### 3. About the Company

![Slide 3: About the Company](slides/slide-03.jpg)

### 4. Overview on the Internship

![Slide 4: Overview on the Internship](slides/slide-04.jpg)

### 5. Role, Expectations and Performance

![Slide 5: Role, Expectations and Performance](slides/slide-05.jpg)

### 6. Progress: 21 Weeks in Six Phases

![Slide 6: Progress, 21 weeks in six phases](slides/slide-06.jpg)

### 7. Needle: Problem and Objectives

![Slide 7: Needle, problem and objectives](slides/slide-07.jpg)

### 8. How Needle Finds Candidates

![Slide 8: How Needle finds candidates](slides/slide-08.jpg)

### 9. Needle: Lower Cost, Same Quality

![Slide 9: Needle, lower cost, same quality](slides/slide-09.jpg)

### 10. Websites: Design to Launch

![Slide 10: Websites, design to launch](slides/slide-10.jpg)

### 11. Websites: Launch-Day Debugging

![Slide 11: Websites, launch-day debugging](slides/slide-11.jpg)

### 12. Feedback and Future Plans

![Slide 12: Feedback and future plans](slides/slide-12.jpg)

### 13. Classroom to Workplace

![Slide 13: Classroom to workplace](slides/slide-13.jpg)

### 14. Challenges, Opportunities and Learnings

![Slide 14: Challenges, opportunities and learnings](slides/slide-14.jpg)

### 15. My Contribution to the Objectives

![Slide 15: My contribution to the objectives](slides/slide-15.jpg)

### 16. Critical Reflection and Growth

![Slide 16: Critical reflection and growth](slides/slide-16.jpg)

### 17. Thank You

![Slide 17: Thank you, questions and discussion](slides/slide-17.jpg)

## Rebuilding the slides

[`../tools/build_progress_deck.py`](../tools/build_progress_deck.py) builds the deck with
python-pptx on a copy of the department's template, `Progress_Presentation_1.pptx`. The
template and the rubric are not in this repository. Use the copies the department shared.

To change the text of a slide, edit that slide's function in the script, for example
`s_needle_results` for slide 9. The speaker notes are in its `NOTES` dictionary.

The build needs:

- python3 with `python-pptx` and `lxml`;
- Node.js with `react`, `react-dom`, `react-icons` and `sharp`, for the icons;
- LibreOffice and poppler-utils, for the PDF and the slide images;
- the template's fonts, installed: Open Sans, Archivo Narrow (with Archivo Narrow Medium) and
  IBM Plex Sans Condensed.

The .pptx embeds those fonts in full, so PowerPoint shows them without installing anything.
LibreOffice may not use the embedded copies, so install the fonts before making the PDF.
Without them it substitutes other fonts and the PDF no longer matches the slides.

From the `internship-report` folder, make a working folder:

```bash
mkdir -p /tmp/pp1/icons
```

Build the deck:

```bash
python3 tools/build_progress_deck.py <path to Progress_Presentation_1.pptx> /tmp/pp1/icons /tmp/pp1/deck.pptx
```

The first time, the script stops and prints two `render_icons.js` commands that make the icons
it needs: one for the navy icons and one for the white ones. Run each with `NODE_PATH` set to a
`node_modules` folder that has `react`, `react-dom`, `react-icons` and `sharp`. The white one
starts like this:

```bash
NODE_PATH=<node_modules folder> node tools/render_icons.js /tmp/pp1/icons FFFFFF LuUsers LuSearch
```

Then run the build again.

Render the deck to PDF:

```bash
soffice --headless --convert-to pdf --outdir /tmp/pp1 /tmp/pp1/deck.pptx
```

Make the slide images for this page:

```bash
pdftoppm -jpeg -jpegopt quality=85 -scale-to-x 1280 -scale-to-y 720 /tmp/pp1/deck.pdf progress-presentation-1/slides/slide
```

Then copy `deck.pptx` and `deck.pdf` over the two files in this folder.
