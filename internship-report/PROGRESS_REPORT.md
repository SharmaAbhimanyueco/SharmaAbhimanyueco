# Week-wise progress report

Industry internship at Navigate Human Resources Consultants (Navigate HR), Ahmedabad.
This is the text of Appendix 2 of the report. The report has it in the progress-report
tables; this copy is for reading. Both are built from `content/progress_reports.json`.

| | |
|---|---|
| Name | Abhimanyu Sharma |
| Reg. No and Class | 24112309, 5 BSc EA |
| Sem. & Programme | 5th Semester, BSc Economics & Analytics |
| Details of Mentor | Mr. Ashish Sharma, Managing Director, Navigate Human Resources Consultants (Navigate HR), Ahmedabad |

## Overview

| Report | Period | What happened |
|---|---|---|
| 1 | 22 June – 12 July 2026 (Weeks 1–3) | Section-by-section redesign of navigatehr.in; Navigate Wisdom integration and launch of navigatehr.in; loanswithppfs.com and post-launch fixes |
| 2 | 13 – 26 July 2026 (Weeks 4–5) | Streamlit prototype of the résumé matcher; Two-stage pipeline, production interface and live pilot |
| 3 | 27 July – 16 August 2026 (Weeks 6–8) | Pilot support and the first interface rework; New screens and features; Safe changes on live data and end of the initial term |
| 4 | 17 August – 13 September 2026 (Weeks 9–12) | Start of the extension and pilot-requested features; Review of running cost; Scoping the e-mail integration; Memory data files |
| 5 | 14 September – 18 October 2026 (Weeks 13–17) | BM25 keyword ranking; Hybrid retrieval; Storing and querying the data; Personalised AI outputs; Measuring the result |
| 6 | 19 October – 16 November 2026 (Weeks 18–21) | End of the pilot period; Stabilisation; Documentation; Handover |

## Progress report 1: 22 June – 12 July 2026 (Weeks 1–3)

### Work assigned

- Redesign and build navigatehr.in, the corporate website of Navigate HR, and connect it to the Navigate Wisdom blog before launch.
- Develop loanswithppfs.com, the website of Loans with PPFS (Prosperity Partners), on the same basis.

### Work done and personal contribution

#### Week 1 (22 – 28 June 2026): Section-by-section redesign of navigatehr.in

- Reworked the Figma design of navigatehr.in into an editorial, magazine-style layout suited to an executive search firm: removed the dark mode and replaced standard grids of cards with asymmetric split-screen and typographic layouts.
- Applied the four-colour brand palette of navy, crimson, gold and warm ivory in an 80/15/5 proportion, so that each colour kept a consistent role across the site.
- Built each approved section in React as soon as the mentor signed it off, one section at a time.
- **Hurdle:** the mentor revised the design of each section several times before it matched what he had in mind, so most sections were redesigned more than once, often at midnight and through the night in working sessions with him.

#### Week 2 (29 June – 5 July 2026): Navigate Wisdom integration and launch of navigatehr.in

- Continued the section-wise redesign rounds until every section was approved, and added motion with Framer Motion.
- Set up WordPress as a headless CMS on wisdom.navigatehr.in and displayed its articles on navigatehr.in/navigate-wisdom through the WordPress REST API, so that staff can publish on their own.
- Implemented real reader comments and reactions through custom code snippets added with the WPCode plugin; the integration was live by 4 July 2026.
- Launched navigatehr.in on 5 July 2026 and fixed three launch-day problems with the enquiry form: a validation pattern that failed to compile on PHP 8.4, a server mail function that took about 20 seconds to respond, and browser autofill filling the hidden anti-spam (honeypot) field.

#### Week 3 (6 – 12 July 2026): loanswithppfs.com and post-launch fixes

- Developed loanswithppfs.com for Loans with PPFS (Prosperity Partners), a loan facilitation business in Gujarat with bank tie-ups, presenting its loan services and enquiry form.
- Took the site through the same section-by-section design and revision cycle with the mentor as navigatehr.in, again with several late-night redesign rounds.
- Traced a fault in which the WordPress editor and its featured-image picker stopped working to a Content Security Policy header in the main site's .htaccess that also applied to the WordPress admin area, and specified a fix that limits the policy to the public site.
- Carried out post-launch maintenance of navigatehr.in: content and layout updates, form checks, and hosting and uptime checks.

### Feedback from the industry mentor

- Reviewed every section of both websites personally and asked for repeated redesigns until the layout, typography and colours matched his vision for the brand.
- Worked through review sessions late into the night during the redesign, so that each change could be approved and built without delay.
- Assigned loanswithppfs.com, the website of an associated business, to the internship on the same basis as navigatehr.in.

### Learnings

**Conceptual Learning:**

- How an editorial layout and a fixed colour proportion (80/15/5) give a brand a consistent, recognisable identity.
- How a headless CMS separates content from presentation, so that non-technical staff can publish without a developer.
- How server configuration such as a security header is inherited across folders, and why a policy meant for the public site can break an admin area.

**Technical Skills:**

- Turning Figma designs into a production React website with Framer Motion animations.
- Consuming the WordPress REST API and extending WordPress with WPCode snippets.
- Debugging live-server problems: PHP 8.4 regular-expression compatibility, slow mail delivery and honeypot spam protection.

**Practical Exposure:**

- Working to a demanding client standard through rapid, repeated revision cycles under tight deadlines.
- Launching and supporting live websites where some problems appear only in production.

## Progress report 2: 13 – 26 July 2026 (Weeks 4–5)

### Work assigned

- Take end-to-end ownership of Needle, the company's internal AI-enabled recruitment platform, from an early idea to a production application used by the recruiting team.
- Keep its results consistent and its running cost suitable for everyday use, and record every design decision.

### Work done and personal contribution

#### Week 4 (13 – 19 July 2026): Streamlit prototype of the résumé matcher

- Started the formal internship on 13 July 2026 and built the first version of Needle as a Streamlit prototype of a résumé matcher: a recruiter enters a job description and the prototype ranks candidate résumés against it.
- Assembled a fixed reference (ground-truth) set of roles and suitable candidates, so that every later change could be checked against the same cases before it was adopted.
- Started a numbered decision log to keep design decisions consistent.
- Measured the cost of the first approach from real usage: sending résumés to the language model for every search would have cost around ₹1.5 lakh a month, far too much for everyday use.

#### Week 5 (20 – 26 July 2026): Two-stage pipeline, production interface and live pilot

- Reworked the matching into a two-stage pipeline: vector-based shortlisting across the candidate pool, followed by a language-model ranking stage (Gemini API) applied only to the shortlist, which cut the compute cost of each search by more than 95%.
- Replaced the Streamlit prototype with a production web application on a MongoDB back end, with login-based access so that only authorised recruiters reach the platform and its data.
- Launched a three-month live pilot with the company's recruiting team on 24 July 2026.

### Feedback from the industry mentor

- Chose to judge Needle on real hiring work rather than demonstrations, through a three-month live pilot from 24 July 2026.
- Recorded the two-stage pipeline, the reduction of more than 95% in per-search compute cost, the reusable evaluation set and the production launch in the company's letter of 28 July 2026.

### Learnings

**Conceptual Learning:**

- How text is represented as vectors so that résumés and job descriptions can be compared by meaning.
- Why language-model output varies between runs, and why a fixed reference set is needed to judge any change.
- Every call to a usage-priced AI service is a variable cost, so the architecture decides the running cost.

**Technical Skills:**

- Rapid prototyping in Python with Streamlit.
- Vector-based retrieval, language-model ranking through the Gemini API, and MongoDB.
- Building a production web application with login-based access.

**Practical Exposure:**

- Taking software from a prototype to real users in two weeks.

## Progress report 3: 27 July – 16 August 2026 (Weeks 6–8)

### Work assigned

- Support the live pilot of Needle, fix the problems found in real use, and rework the interface and workflow to match how the Managing Director wanted the recruiting team to work.
- Continue the maintenance of navigatehr.in and loanswithppfs.com.

### Work done and personal contribution

#### Week 6 (27 July – 2 August 2026): Pilot support and the first interface rework

- Fixed bugs that surfaced once recruiters used Needle on real searches, several of which appeared only after the pilot had started.
- Found that the mentor had a very different design, interface and functionality in mind from the initial design, which was hard to put into words; worked towards it through short rounds of working screens that he could react to.

#### Week 7 (3 – 9 August 2026): New screens and features

- Added functionality step by step; each bug fix or feature request tended to reveal the next need, which gave rise to new screens, each grouping several related features.
- Validated a newer version of the AI model against the reference set before adopting it, so that the upgrade was made on evidence rather than assumption.

#### Week 8 (10 – 16 August 2026): Safe changes on live data and end of the initial term

- Made changes reversible; rolled back changes that affected live records unexpectedly and re-checked assumptions before trying again.
- Carried out updates and checks on navigatehr.in and loanswithppfs.com alongside the pilot work.
- Completed the initial internship term on 16 August 2026; the company extended the internship for three months, from 17 August to 16 November 2026.

### Feedback from the industry mentor

- Reviewed each version of the interface and steered it, round by round, towards the workflow he wanted for the recruiting team.
- Requested new features as the recruiting team used the platform during the pilot.
- Extended the internship by three months (17 August – 16 November 2026) to continue the work on Needle.

### Learnings

**Conceptual Learning:**

- The difference between offline evaluation on a reference set and evidence from a live pilot.
- Requirements discovery: when a stakeholder cannot fully describe what they want, working prototypes converge faster than long written specifications.

**Technical Skills:**

- Iterative front-end development of screens that combine several features.
- Safe release practices on live data: reversible changes and rollbacks.

**Practical Exposure:**

- Supporting real users during a pilot, and keeping three live systems running so that a change to one never disrupted the others.

## Progress report 4: 17 August – 13 September 2026 (Weeks 9–12)

### Work assigned

- Build the features requested during the pilot, each tested with rollback, and review Needle's running cost from real usage.
- Scope the e-mail integration requested by the company during the pilot.

### Work done and personal contribution

#### Week 9 (17 – 23 August 2026): Start of the extension and pilot-requested features

- Began the extension period and built features requested by recruiters during the pilot, releasing each only after it behaved as expected on live data.
- Kept fixing bugs found after the pilot started; several of these fixes led to further screens and features.

#### Week 10 (24 – 30 August 2026): Review of running cost

- Reviewed the running cost measured from real usage to find where the AI features spent the most, as the basis for the next round of cost reduction.

#### Week 11 (31 August – 6 September 2026): Scoping the e-mail integration

- Scoped the e-mail integration requested during the pilot so that recruiters authorise access through their own organisation's sign-in (OAuth 2.0) and the platform never handles their passwords.
- Planned its release for after the pilot, so as not to disturb the pilot's measurements.

#### Week 12 (7 – 13 September 2026): Memory data files

- Designed and began building memory data files: compact, pre-processed records of the candidate data that the AI features read instead of raw résumés, so that profiles are not processed again for every search.

### Feedback from the industry mentor

- Requested an e-mail integration during the pilot; its release was planned for after the pilot so that the pilot's measurements would not be disturbed.
- Followed the back-end work, which had no visible change on screen, through regular plain-language updates on testing, rollbacks and cost research.

### Learnings

**Conceptual Learning:**

- Delegated authorisation with OAuth 2.0, and why a platform should never handle its users' passwords.
- Fixed and variable costs: why pre-computing and reusing data lowers the variable cost of each AI call.

**Technical Skills:**

- Designing pre-processed data stores (memory files) for AI features.
- Scoping a third-party integration with security and data protection in mind.

**Practical Exposure:**

- Running feature development alongside a live pilot without disturbing the pilot's measurements.

## Progress report 5: 14 September – 18 October 2026 (Weeks 13–17)

### Work assigned

- Bring the running cost of Needle's AI features down to a level suitable for everyday use, while matching against the whole candidate database and keeping the outputs personalised to each search.

### Work done and personal contribution

#### Week 13 (14 – 20 September 2026): BM25 keyword ranking

- Implemented BM25, a classical keyword-ranking algorithm from information retrieval, over the memory data files, so that the whole candidate pool could be ranked cheaply before any AI call.

#### Week 14 (21 – 27 September 2026): Hybrid retrieval

- Combined BM25 with vector search in a hybrid retrieval stage that captures both exact skills and keywords and overall meaning, so that only a small, relevant shortlist reaches the language model.

#### Week 15 (28 September – 4 October 2026): Storing and querying the data

- Reworked how candidate data is stored and indexed, so that it is stored once, efficiently, and queried in several targeted steps instead of being read in full for every search.

#### Week 16 (5 – 11 October 2026): Personalised AI outputs

- Tuned the pipeline so that the AI features return outputs personalised to each search inside the app, using the stored memory data instead of processing the database again.

#### Week 17 (12 – 18 October 2026): Measuring the result

- Checked each step of the pipeline against the reference set, so that the quality of results did not drop as the cost fell.
- Measured the running cost from real usage: it came down from around ₹1.5 lakh a month at the start to about ₹2,500 a month, even while matching against the whole candidate database.

### Feedback from the industry mentor

- Followed the cost-reduction work through regular updates, with the condition that the cost had to fall without any loss in the quality of results.

### Learnings

**Conceptual Learning:**

- Classical information retrieval: BM25 ranking, indexing, and the trade-off between keyword and semantic (vector) matching.
- Why retrieval methods from before modern AI still matter: they decide how much work the expensive AI stage has to do.

**Technical Skills:**

- Implementing BM25 and hybrid (keyword and vector) retrieval in Python.
- Designing storage and multi-step queries over a large candidate database in MongoDB.

**Practical Exposure:**

- Cost engineering on a live product: measuring, changing one thing at a time and checking quality at each step.

## Progress report 6: 19 October – 16 November 2026 (Weeks 18–21)

### Work assigned

- Consolidate the work on Needle: support the evaluation of the pilot, stabilise the platform, and document and hand over the work at the end of the internship.

### Work done and personal contribution

#### Week 18 (19 – 25 October 2026): End of the pilot period

- Supported the close of the three-month pilot that began on 24 July 2026 by providing usage, result and cost information for its evaluation.

#### Week 19 (26 October – 1 November 2026): Stabilisation

- Fixed the remaining bugs found during the pilot and in the new retrieval pipeline, and checked that the platform stayed stable at the reduced running cost.

#### Week 20 (2 – 8 November 2026): Documentation

- Updated the decision log and technical notes, so that the reasons behind Needle's design remain visible to the company.

#### Week 21 (9 – 16 November 2026): Handover

- Handed over the work on Needle, with the e-mail integration scoped and ready to build after the pilot.
- Continued the maintenance of navigatehr.in and loanswithppfs.com until the end of the internship on 16 November 2026.

### Feedback from the industry mentor

- Reviewed the pilot together with the cost and quality figures, and the plan for the e-mail integration after the pilot.

### Learnings

**Conceptual Learning:**

- Judging a product on real outcomes from a pilot rather than on assumptions.
- Why documentation keeps a system maintainable after its developer moves on.

**Technical Skills:**

- Stabilising and documenting a production system, and preparing a technical handover.

**Practical Exposure:**

- Owning a product end to end, from prototype to pilot to handover, inside a real business.
