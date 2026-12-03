#!/usr/bin/env python3
"""Work out the page numbers for the contents page and the lists of figures and tables.

usage: python3 -I toc_pages.py <rendered.pdf> <toc_targets.json> <pages.json>

Reads the PDF page by page (pdftotext -layout) and finds, in document order, the page on which
each heading (exact line) and each caption ('Figure 2.1:' at the start of a line) appears.
Numbering follows the report: front matter in lower-case roman numerals with the certificate
as page i (physical page minus one), chapters from 1 at '1. Introduction', appendices from 1
at 'Appendix 1'.
"""
import sys, re, json, subprocess


def roman(n):
    out = ''
    for v, s in ((1000, 'm'), (900, 'cm'), (500, 'd'), (400, 'cd'), (100, 'c'), (90, 'xc'),
                 (50, 'l'), (40, 'xl'), (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        while n >= v:
            out += s
            n -= v
    return out


def norm(s):
    return ' '.join(s.split())


def main():
    pdf, tj, out = sys.argv[1:4]
    spec = json.load(open(tj))
    info = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
    n = int(re.search(r'Pages:\s+(\d+)', info).group(1))
    pages = []
    for i in range(1, n + 1):
        txt = subprocess.run(['pdftotext', '-layout', '-f', str(i), '-l', str(i), pdf, '-'],
                             capture_output=True, text=True).stdout
        pages.append([norm(l) for l in txt.splitlines() if l.strip()])

    def locate(test, start):
        for i in range(start, n):
            if any(test(l) for l in pages[i]):
                return i
        raise SystemExit('not found after page %d' % (start + 1))

    phys = {}
    cur = 1                                   # skip the cover
    for e in spec['toc']:
        tgt = norm(e['target'])
        cur = locate(lambda l: l == tgt, cur)
        phys[e['title']] = (cur + 1, e['cat'])
    p_intro = phys['1. Introduction'][0]
    p_app = next(v[0] for k, v in phys.items() if k.startswith('Appendix 1'))
    toc = {}
    for title, (pg, cat) in phys.items():
        if cat == 'front':
            toc[title] = roman(pg - 1)
        elif cat == 'main':
            toc[title] = str(pg - p_intro + 1)
        else:
            toc[title] = str(pg - p_app + 1)
    res = {'toc': toc, 'fig': {}, 'tab': {}}
    start = p_intro - 1
    for c in spec['captions']:
        lab = c['label'] + ':'
        pg = locate(lambda l: l.startswith(lab), start) + 1
        res[c['kind']][c['label']] = str(pg - p_intro + 1)
    res['_physical'] = {k: v[0] for k, v in phys.items()}
    res['_total_pages'] = n
    json.dump(res, open(out, 'w'), indent=1, ensure_ascii=False)
    print('pages: %d, intro on physical page %d, appendix 1 on %d' % (n, p_intro, p_app))


if __name__ == '__main__':
    main()
