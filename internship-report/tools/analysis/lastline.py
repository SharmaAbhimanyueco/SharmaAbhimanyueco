"""For each page, print the y (pt from top) of the lowest text line above the footer, as a fill gauge.
usage: python3 -I lastline.py <pdf> <first> <last>"""
import sys, subprocess, re
pdf, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
for p in range(a, b + 1):
    xml = subprocess.run(['pdftotext', '-bbox', '-f', str(p), '-l', str(p), pdf, '-'], capture_output=True, text=True).stdout
    ys = [(float(m.group(2)), m.group(3)) for m in re.finditer(r'<word xMin="[\d.]+" yMin="([\d.]+)" xMax="[\d.]+" yMax="([\d.]+)">([^<]*)</word>', xml)]
    body = [y for y, w in ys if y < 740]          # footer text sits below ~760pt on A4
    first_words = ' '.join(w for y, w in ys if y < 140 and y > 90)[:50]
    print(p, 'lowest body text at %.0fpt of 842' % max(body) if body else 'empty', '|', first_words)
