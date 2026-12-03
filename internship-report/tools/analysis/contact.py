"""Make contact sheets (grids of page thumbnails) from a PDF.

usage: python3 -I contact.py <pdf> <outprefix> [cols=5] [rows=2] [dpi=40] [first] [last]
"""
import sys, subprocess, os, glob, tempfile
from PIL import Image, ImageDraw

pdf, outp = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 5
rows = int(sys.argv[4]) if len(sys.argv) > 4 else 2
dpi = int(sys.argv[5]) if len(sys.argv) > 5 else 40
first = sys.argv[6] if len(sys.argv) > 6 else None
last = sys.argv[7] if len(sys.argv) > 7 else None

tmp = tempfile.mkdtemp(dir=os.path.dirname(outp) or '.')
cmd = ['pdftoppm', '-r', str(dpi), '-png']
if first:
    cmd += ['-f', first]
if last:
    cmd += ['-l', last]
subprocess.run(cmd + [pdf, os.path.join(tmp, 'p')], check=True)
files = sorted(glob.glob(os.path.join(tmp, 'p-*.png')), key=lambda f: int(f.rsplit('-', 1)[1].split('.')[0]))
ims = [Image.open(f) for f in files]
w, h = ims[0].size
per = cols * rows
for s in range(0, len(ims), per):
    sheet = Image.new('RGB', (cols * (w + 8) + 8, rows * (h + 24) + 8), (90, 90, 90))
    d = ImageDraw.Draw(sheet)
    for i, im in enumerate(ims[s:s + per]):
        x = 8 + (i % cols) * (w + 8)
        y = 8 + (i // cols) * (h + 24)
        sheet.paste(im, (x, y + 16))
        num = int(files[s + i].rsplit('-', 1)[1].split('.')[0])
        d.text((x + 2, y + 2), 'p%d' % num, fill=(255, 255, 0))
    sheet.save('%s-%02d.png' % (outp, s // per + 1))
    print('%s-%02d.png' % (outp, s // per + 1))
for f in files:
    os.remove(f)
os.rmdir(tmp)
