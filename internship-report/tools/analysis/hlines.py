"""Print y (in twips, 72dpi -> 20 twips/px) of horizontal lines spanning > 40% width, plus first/last ink rows.
usage: python3 -I hlines.py <img.pgm|png>..."""
import sys
from PIL import Image
for f in sys.argv[1:]:
    im = Image.open(f).convert('L'); w, h = im.size; px = im.load()
    lines = []; ink = []
    for y in range(h):
        row = [px[x, y] for x in range(w)]
        dark = sum(1 for v in row if v < 200)
        if dark: ink.append(y)
        if dark > 0.4 * w: lines.append(y)
    # merge consecutive
    m = []
    for y in lines:
        if m and y - m[-1][1] <= 1: m[-1][1] = y
        else: m.append([y, y])
    print(f.split('/')[-1], 'size', w, h, 'lines(twips):', [(a * 20, b * 20) for a, b in m], 'ink', ink[0] * 20 if ink else None, ink[-1] * 20 if ink else None)
