"""Side-by-side page comparison image.

usage: python3 -I sbs.py <left.pdf> <right.pdf> <out.png> <dpi> L1:R1 [L2:R2 ...]
Each pair renders left page L and right page R next to each other; pairs stack vertically.
"""
import sys, subprocess, os, tempfile, glob
from PIL import Image, ImageDraw

lpdf, rpdf, out, dpi = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
pairs = [tuple(int(x) for x in a.split(':')) for a in sys.argv[5:]]
tmp = tempfile.mkdtemp(dir=os.path.dirname(out) or '.')


def page(pdf, n, tag):
    base = os.path.join(tmp, '%s%d' % (tag, n))
    subprocess.run(['pdftoppm', '-r', str(dpi), '-png', '-f', str(n), '-l', str(n), pdf, base],
                   check=True, stderr=subprocess.DEVNULL)
    f = glob.glob(base + '*.png')[0]
    im = Image.open(f).convert('RGB')
    os.remove(f)
    return im


rows = []
for l, r in pairs:
    a, b = page(lpdf, l, 'L'), page(rpdf, r, 'R')
    w = a.width + b.width + 30
    h = max(a.height, b.height) + 20
    s = Image.new('RGB', (w, h), (70, 70, 70))
    s.paste(a, (0, 20))
    s.paste(b, (a.width + 30, 20))
    d = ImageDraw.Draw(s)
    d.text((4, 4), 'REF p%d' % l, fill=(255, 255, 0))
    d.text((a.width + 34, 4), 'MINE p%d' % r, fill=(0, 255, 255))
    rows.append(s)
W = max(x.width for x in rows)
H = sum(x.height for x in rows)
sheet = Image.new('RGB', (W, H), (70, 70, 70))
y = 0
for x in rows:
    sheet.paste(x, (0, y))
    y += x.height
sheet.save(out)
os.rmdir(tmp)
print(out, sheet.size)
