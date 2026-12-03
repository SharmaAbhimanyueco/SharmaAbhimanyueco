"""Check that the text of every paragraph in the original report survives in the fixed report.

usage: python3 -I content_check.py <original document.xml> <fixed document.xml>

Compares paragraph text (runs, tabs as spaces, whitespace collapsed) of document.xml in document
order. Prints original paragraphs whose text is missing from the fixed document, and new
paragraphs that do not occur in the original, so every content change can be reviewed.
"""
import sys, re
from collections import Counter
from lxml import etree
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q = lambda t: '{%s}%s' % (W, t)


def paras(path):
    root = etree.parse(path).getroot()
    out = []
    for p in root.iter(q('p')):
        if any(a.tag == q('p') for a in p.iterancestors()):
            continue
        s = ''.join((x.text or '') if x.tag == q('t') else ' '
                    for x in p.iter(q('t'), q('tab'), q('br')))
        s = ' '.join(s.split())
        if s:
            out.append(s)
    return out


a, b = paras(sys.argv[1]), paras(sys.argv[2])
ca, cb = Counter(a), Counter(b)
missing = [(s, n - cb[s]) for s, n in ca.items() if cb[s] < n]
added = [(s, n - ca[s]) for s, n in cb.items() if ca[s] < n]
print('original paragraphs: %d, fixed: %d' % (len(a), len(b)))
print('\n== original paragraphs not found verbatim in the fixed report (%d)' % len(missing))
for s, n in missing:
    print('  [x%d] %s' % (n, s[:160]))
print('\n== paragraphs in the fixed report that are not in the original (%d)' % len(added))
for s, n in added:
    print('  [x%d] %s' % (n, s[:110]))
