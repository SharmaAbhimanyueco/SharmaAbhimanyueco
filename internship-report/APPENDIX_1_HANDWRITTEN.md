# Appendix 1: text to write by hand

This is the text to write by hand in the five boxes of **Appendix 1: Learning and Reflection**,
pages 1 to 10 of the appendices. Each box covers two pages.

**How much fits.** With average handwriting, a box holds about 350–400 words:

- about 20 lines on its first page;
- about 23 lines on its second page.

Each text below is 300–350 words, with about 165–185 words on the first page.

- If your handwriting is large, leave out the paragraph marked **[Optional]**.
- The line *(Page 2 of the box starts about here.)* shows where to be when you reach the bottom
  of the first page.

**Make it yours.** The facts come from your report and from what you told me. The feelings and
lessons are my reading of those facts, so change anything that doesn't sound like you. A
reflection reads best in your own words. You can also add moments of your own.

| Box | Title printed in the box | Appendix pages | Words |
|---|---|---|---|
| 1 | Connections and Experiences | 1–2 | 349 |
| 2 | Learnings at Workplace | 3–4 | 307 |
| 3 | Technical Learnings through Industry Project | 5–6 | 344 |
| 4 | Understanding of Roles & Responsibilities | 7–8 | 302 |
| 5 | Personal Contribution & Growth | 9–10 | 310 |

---

## Box 1: Connections and Experiences

*Printed in the box: "Connect the learnings at the University and Experiences at the Industry"*

Before this internship, the subjects of my BSc in Economics and Analytics felt separate to me:
economics in one class, statistics in another and programming in a third. At Navigate HR, I found
that one real problem needed all of them at once.

The clearest example was the running cost of Needle, the company's AI recruitment platform. My
first approach sent résumés to a language model for every search. When I measured its cost from
real usage, it would have come to around ₹1.5 lakh a month. This is where microeconomics became
practical. The AI service is priced by usage, so its cost is a variable cost that rises with
every search, unlike the mostly fixed cost of ordinary software. Thinking about the marginal and
average cost of each search showed me that a feature can work perfectly and still make no
economic sense.

Statistics was just as useful. Before adopting any change, I tested it against a fixed reference
set of roles and suitable candidates.

*(Page 2 of the box starts about here.)*

Testing in this way is the controlled comparison we studied in class: keep everything else the
same, so that only the effect of the change is measured. The three-month live pilot with the
recruiting team, which began on 24 July 2026, then showed me the difference between results in a
test and results in real work.

Programming and database concepts from university gave me a base, but real data was far messier
than classroom data, and code used by real people needed error handling, logging and a way to
undo changes. What I had studied about ethics and data protection also became real, because the
platform handled personal information from candidates' résumés.

**[Optional]** The connection worked the other way too. Bringing the cost down to about ₹2,500 a
month made me read well beyond the syllabus, into methods such as BM25 and vector search, and
showed me how much the basics from class help when I learn something new.

Overall, the internship taught me that what I learn at university is most useful when I can see
which real decision it helps me make.

---

## Box 2: Learnings at Workplace

*Printed in the box: "Presentation of experiences including challenges, opportunities, and
learnings"*

My work started even before the formal start date. From 22 June 2026, I worked on navigatehr.in,
the company's corporate website, and then on loanswithppfs.com for Loans with PPFS. The first big
challenge was the section-by-section redesign. The Managing Director, Mr. Ashish Sharma, reviewed
every section personally and revised it several times until it matched what he had in mind. Many
of these rounds happened at midnight and through the night, in working sessions with him. It was
tiring, but it taught me to listen closely, to show my work early and to accept feedback without
taking it personally.

The second challenge was Needle, the company's AI recruitment platform. The mentor had a very
different design, interface and set of features in mind from my first version, and it was hard
for him to describe it in words. Instead of waiting for a perfect brief, I built small working
screens that he could react to, and we moved towards his idea round by round. Bugs kept appearing
even after the pilot began, and each fix or new request often led to another screen.

*(Page 2 of the box starts about here.)*

From August, working from home for at least 45 hours a week alongside my classes was a challenge
of its own. I had to plan each week carefully and stay reachable during working hours.

The opportunities were just as real. The company trusted me with end-to-end ownership of Needle
and two live websites, and it extended my internship by three months.

The most important thing I learnt at the workplace is ownership. When a system is live, the work
does not end when the code runs. It also includes testing before release, watching for problems
after it and fixing them quickly.

**[Optional]** I also learnt to explain progress in plain language to someone non-technical, even
in weeks when my work produced nothing visible on screen.

---

## Box 3: Technical Learnings through Industry Project

*Printed in the box: "Specific details about project, new conceptual learnings"*

My main project was Needle, Navigate HR's internal AI platform that helps recruiters find
suitable candidates for a role. I started it on 13 July 2026 as a Streamlit prototype of a résumé
matcher: a recruiter enters a job description, and the tool ranks candidate résumés against it.

The first approach sent résumés to a language model for every search. It worked, but it would
have cost about ₹1.5 lakh a month. To solve this, I learnt how text can be turned into vectors,
so that a job description and a résumé can be compared by meaning rather than by exact words. I
built a two-stage pipeline: vector search first shortlists candidates from the whole pool, and
only the shortlist goes to the language model for ranking. This cut the compute cost of each
search by more than 95%.

Cost reduction took up most of my internship. I designed memory data files: compact,
pre-processed records of the candidate data that the AI features read instead of raw résumés, so
that profiles are not processed again for every search.

*(Page 2 of the box starts about here.)*

On top of the memory data files, I used BM25, a keyword-ranking method from information retrieval
that is much older than today's AI, and combined it with vector search. BM25 catches exact skills
and keywords, while vector search captures overall meaning. I also reworked how the data is stored and indexed, so that it is
stored once and queried in small, targeted steps. Together, these changes brought the cost down
to about ₹2,500 a month, while still matching against the whole candidate database.

Other technical learnings included building a production web application on MongoDB with
login-based access, and testing every change against a fixed reference set. I learnt that a
language model's output can vary between runs, so quality has to be measured, not assumed. On the
websites, I worked with React, Framer Motion and headless WordPress through its REST API.

**[Optional]** My biggest conceptual lesson was that the best solution is often a careful mix of
older methods and new AI, not simply a bigger model.

---

## Box 4: Understanding of Roles & Responsibilities

*Printed in the box: "Description of work allotment & expectations; Reflection on the effective
implementation of works"*

My role was Software Engineering Intern – AI & Full-Stack Development, and I reported directly to
the Managing Director. The work was allotted in three streams: developing Needle, the company's AI
recruitment platform; building and maintaining navigatehr.in with its Navigate Wisdom blog; and
developing and maintaining loanswithppfs.com.

The expectations were clear. I had to take end-to-end ownership of Needle, from its matching logic
to its front end and back end, support its live pilot with the recruiting team, and bring its
running cost down to a level suitable for everyday use. I was also expected to keep both websites
working, with content updates, form checks and uptime checks, to work at least 45 hours a week
during the extension, and to handle all company and candidate information confidentially.

Looking back, a few habits helped me carry out this work effectively. I turned informal requests,
which often came through calls, messages and voice notes, into clear tasks before starting. I kept
a numbered decision log and read it at the start of each session, so that my decisions stayed
consistent.

*(Page 2 of the box starts about here.)*

I tested every change against a fixed reference set, and I made changes reversible, so that I
could roll back when something went wrong on live data. I also gave the Managing Director regular
plain-language updates, especially when the work had no visible result.

Confidentiality was part of the job too. I used company and candidate data only as far as the work
required.

If I did this again, I would show rough working versions even earlier, because the mentor could
react to a screen far more easily than to a description.

**[Optional]** The launch of navigatehr.in on 5 July 2026, the pilot running since 24 July 2026
and the three-month extension of my internship showed me that my work met the company's
expectations.

---

## Box 5: Personal Contribution & Growth

*Printed in the box: "Reflection on the Personal Contribution resulting in the growth through the
Internship"*

My main contribution was taking Needle from an early idea to a platform that the recruiting team
used in real work. I built the first Streamlit prototype, replaced it with a production web
application with login-based access, and supported the live pilot that began on 24 July 2026. My
most important contribution was bringing its AI running cost down from around ₹1.5 lakh a month
to about ₹2,500 a month, using memory data files, BM25 and vector search, without lowering the
quality of the results.

I also redesigned and built navigatehr.in, which went live on 5 July 2026, connected the Navigate
Wisdom blog so that staff can publish on their own, and developed loanswithppfs.com. Around the
launch, I traced problems such as a form check that failed on a newer PHP version and a security
header that stopped the blog editor from working.

This work helped me grow in several ways. Technically, I learnt to run three live systems at once,
an AI platform in a pilot and two public websites, without a change in one breaking another.

*(Page 2 of the box starts about here.)*

Professionally, I learnt patience and persistence. Redesigning sections late at night, many times
over, until they matched the mentor's vision taught me that good work often comes through many
rounds of feedback. When he could not fully describe the interface he wanted for Needle, I learnt
to show working screens and improve them step by step instead of waiting for perfect
instructions.

I also became more disciplined. Balancing at least 45 hours of work a week with university classes
made me plan my time carefully, and I learnt to say honestly what was and was not working.

**[Optional]** The company's decision to extend my internship by three months gave me confidence
in my abilities. The internship has also made me surer of a career in machine learning
engineering, data analysis and software engineering.

---

## The other empty spaces

These are not for your handwriting:

- **"Internal Guide:" in each progress report (Appendix 2).** Your internal guide fills this in.
  The reference report leaves it blank too.
- **The screenshot boxes at the end of Appendix 2.** They now hold screenshots of navigatehr.in,
  the Navigate Wisdom blog and loanswithppfs.com, which print with the report. Nothing needs to
  be pasted in.
- **Appendix 3: Final Presentation Slides.** This page now has a QR code that opens your slides,
  so nothing needs to be written or inserted there. If your department wants the slides on
  paper as well, print them from [`presentation/`](presentation) and add them after this page.
