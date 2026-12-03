"""Print page, top y (pt) and left x (pt) of a text, for the last two pages it appears on
(the contents page usually holds the first).
usage: python3 -I title_y.py <pdf> <text>..."""
import sys, re, subprocess
pdf = sys.argv[1]
xml = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True).stdout
pages = xml.split('<page ')[1:]
for want in sys.argv[2:]:
    w0 = want.split()[0]
    hits = []
    for i, pg in enumerate(pages, 1):
        words = re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="[\d.]+" yMax="[\d.]+">([^<]*)</word>', pg)
        for k, (x, y, w) in enumerate(words):
            seq = ' '.join(t for _, _, t in words[k:k + len(want.split())])
            if seq == want.replace('&', '&amp;'):
                hits.append((i, float(y), float(x)))
    print('%-40s %s' % (want[:40], ' '.join('p%d:y=%.1f,x=%.0f' % h for h in hits[-2:])))
