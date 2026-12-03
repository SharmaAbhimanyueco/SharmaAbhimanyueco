#!/usr/bin/env python3
"""Write PROGRESS_REPORT.md from content/progress_reports.json (the text of Appendix 2).

usage: python3 -I tools/progress_md.py content/progress_reports.json PROGRESS_REPORT.md
"""
import sys, json, re

src, out = sys.argv[1:3]
d = json.load(open(src))
s = d['student']
L = ['# Week-wise progress report',
     '',
     'Industry internship at Navigate Human Resources Consultants (Navigate HR), Ahmedabad.',
     'This is the text of Appendix 2 of the report. The report has it in the progress-report',
     'tables; this copy is for reading. Both are built from `content/progress_reports.json`.',
     '',
     '| | |', '|---|---|']
for k, v in s.items():
    L.append('| %s | %s |' % (k, v))
L += ['', '## Overview', '', '| Report | Period | What happened |', '|---|---|---|']
for i, r in enumerate(d['reports'], 1):
    weeks = '; '.join(re.sub(r'^Week \d+ \([^)]*\):\s*', '', b['heading']) for b in r['work_done'])
    L.append('| %d | %s | %s |' % (i, r['period'], weeks))
for i, r in enumerate(d['reports'], 1):
    L += ['', '## Progress report %d: %s' % (i, r['period']), '', '### Work assigned', '']
    L += ['- %s' % a for a in r['work_assigned']]
    L += ['', '### Work done and personal contribution']
    for b in r['work_done']:
        L += ['', '#### %s' % b['heading'], '']
        L += ['- %s' % x for x in b['bullets']]
    L += ['', '### Feedback from the industry mentor', '']
    L += ['- %s' % x for x in r['industry_feedback']]
    L += ['', '### Learnings']
    for b in r['learnings']:
        L += ['', '**%s**' % b['heading'], '']
        L += ['- %s' % x for x in b['bullets']]
open(out, 'w').write('\n'.join(L) + '\n')
print('wrote', out)
