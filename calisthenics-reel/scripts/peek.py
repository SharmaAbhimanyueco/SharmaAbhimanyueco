#!/usr/bin/env python3
"""Zoomed, finely timed contact sheet of one part of a clip, for naming moves precisely.

  python3 scripts/peek.py raw/clip.mp4 --start 22 --end 50 --every 0.5 --roi 0.3,0.05,0.85,0.7
  -> work/<clip>/peek_22-50.jpg   (roi = x0,y0,x1,y1 as fractions of the frame)
"""
import argparse
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FrameReader, even, probe  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--every", type=float, default=0.5)
    ap.add_argument("--roi", default="0,0,1,1")
    ap.add_argument("--cols", type=int, default=8)
    ap.add_argument("--tile", type=int, default=200, help="tile width in px")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    info = probe(a.clip)
    end = min(a.end or info["duration"], info["duration"])
    x0, y0, x1, y1 = [float(v) for v in a.roi.split(",")]
    W, H = even(info["width"] / 2), even(info["height"] / 2)
    rx0, ry0, rx1, ry1 = int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)
    tw = a.tile
    th = int(round(tw * (ry1 - ry0) / (rx1 - rx0)))
    tiles = []
    for k, f in enumerate(FrameReader(a.clip, W, H, start=a.start, duration=end - a.start, fps=1.0 / a.every)):
        t = a.start + k * a.every
        im = cv2.resize(f[ry0:ry1, rx0:rx1], (tw, th), interpolation=cv2.INTER_AREA)
        cv2.rectangle(im, (0, 0), (tw, 18), (0, 0, 0), -1)
        cv2.putText(im, f"{t:.2f}s", (4, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 0), 1, cv2.LINE_AA)
        tiles.append(im)
    while len(tiles) % a.cols:
        tiles.append(np.zeros_like(tiles[0]))
    sheet = np.vstack([np.hstack(tiles[i:i + a.cols]) for i in range(0, len(tiles), a.cols)])
    out = Path(a.out) if a.out else ROOT / "work" / Path(a.clip).stem / f"peek_{a.start:g}-{end:g}.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(out)


if __name__ == "__main__":
    main()
