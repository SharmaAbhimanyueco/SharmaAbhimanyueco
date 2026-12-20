#!/usr/bin/env python3
"""Find punch impacts by watching the heavy bag (its purple top band) instead of listening.

Snapchat's noise suppression flattens the thuds in these clips, but every clean hit jolts the bag:
the band's position and tilt change direction abruptly. We track the band's centroid and angle
on every frame, then flag sharp accelerations as impacts.

  python3 scripts/bag_track.py raw/c5.mp4          # -> work/c5/impacts.json (+ bag_track.json)
  python3 scripts/bag_track.py raw/c5.mp4 --plot 150 156   # -> work/c5/bag_plot_150-156.png
"""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FrameReader, probe  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
W, H = 272, 480   # analysis size (half of 544x960)


def band_mask(rgb):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    # violet/purple: OpenCV hue 118-160 (of 180), clearly saturated, not too dark
    m = cv2.inRange(hsv, (118, 60, 70), (162, 255, 255))
    return cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))


def track(path):
    info = probe(path)
    fps = info["fps"]
    out = []
    prev = None
    for k, f in enumerate(FrameReader(path, W, H, fps=fps)):
        m = band_mask(f)
        n, lab, stats, cents = cv2.connectedComponentsWithStats(m, 8)
        best = None
        for i in range(1, n):
            area = stats[i, cv2.CC_STAT_AREA]
            if area < 40:
                continue
            cx, cy = cents[i]
            # prefer the blob closest to last frame's band (other purple things are small/far)
            d = 0 if prev is None else np.hypot(cx - prev[0], cy - prev[1])
            score = area - 4 * d
            if best is None or score > best[0]:
                best = (score, i, cx, cy, area)
        if best is None:
            out.append((k / fps, np.nan, np.nan, np.nan, 0))
            continue
        _, i, cx, cy, area = best
        ys, xs = np.nonzero(lab == i)
        ang = np.nan
        if len(xs) > 10:
            (_, _), (rw, rh), a = cv2.minAreaRect(np.column_stack([xs, ys]).astype(np.float32))
            ang = a if rw >= rh else a - 90  # angle of the band's long side
            ang = ((ang + 45) % 90) - 45
        prev = (cx, cy)
        out.append((k / fps, cx, cy, ang, int(area)))
    return np.array(out, float), fps


def _slopes(v, n):
    """Least-squares slope of v over the n frames before / after each frame (per frame)."""
    k = np.arange(n + 1) - n / 2.0
    k = k / np.sum(k * k)
    pad = np.pad(v, (n, n), mode="edge")
    before = np.array([np.dot(pad[i:i + n + 1], k) for i in range(len(v))])
    after = np.array([np.dot(pad[i + n:i + 2 * n + 1], k) for i in range(len(v))])
    return before, after


def impacts_from_track(arr, fps):
    """Impact = abrupt step in the band's velocity (slope after minus slope before)."""
    t, x, y, ang, area = arr.T
    ok = ~np.isnan(x)
    if ok.sum() < 10:
        return [], {}
    xi = gaussian_filter1d(np.interp(t, t[ok], x[ok]), 0.6)
    yi = gaussian_filter1d(np.interp(t, t[ok], y[ok]), 0.6)
    n = max(3, int(round(0.14 * fps)))
    bx, axx = _slopes(xi, n)
    by, ayy = _slopes(yi, n)
    dv = np.hypot(axx - bx, ayy - by) * fps          # px/s change in velocity
    med = np.median(dv)
    mad = np.median(np.abs(dv - med)) * 1.4826 + 1e-6
    z = (dv - med) / mad
    peaks, _ = find_peaks(z, height=4.0, distance=max(1, int(0.16 * fps)), prominence=2.5)
    hits = []
    if len(peaks):
        top = np.percentile(z[peaks], 90) + 1e-6
        for p in peaks:
            if not ok[max(0, p - 2):p + 3].all():   # band not seen around the peak: unreliable
                continue
            hits.append((round(float(t[p]), 3), round(float(min(1.0, z[p] / top)), 2)))
    return hits, dict(t=t, x=xi, y=yi, z=z)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--plot", nargs=2, type=float, default=None)
    a = ap.parse_args()
    clip = Path(a.clip)
    work = ROOT / "work" / clip.stem
    work.mkdir(parents=True, exist_ok=True)
    cache = work / "bag_track.npy"
    if cache.exists():
        arr, fps = np.load(cache), probe(clip)["fps"]
    else:
        arr, fps = track(clip)
        np.save(cache, arr)
    hits, sig = impacts_from_track(arr, fps)
    seen = float(np.mean(~np.isnan(arr[:, 1])))
    (work / "impacts.json").write_text(json.dumps({"clip": str(clip), "source": "bag band acceleration",
                                                   "band_visible": round(seen, 3), "impacts": hits}))
    print(f"{clip.name}: band visible {seen:.0%} of frames, {len(hits)} impacts -> {work / 'impacts.json'}")
    if a.plot:
        t0, t1 = a.plot
        m = (sig["t"] >= t0) & (sig["t"] <= t1)
        Wp, Hp = 1400, 420
        img = np.full((Hp, Wp, 3), 20, np.uint8)
        tt = sig["t"][m]
        X = ((tt - t0) / (t1 - t0) * (Wp - 1)).astype(int)
        for name, v, col, top in (("x", sig["x"][m], (0, 220, 255), 10), ("z", np.clip(sig["z"][m], -5, 40), (255, 80, 80), 220)):
            vv = (v - v.min()) / (np.ptp(v) + 1e-6)
            Y = (top + 180 - vv * 180).astype(int)
            for i in range(1, len(X)):
                cv2.line(img, (X[i - 1], Y[i - 1]), (X[i], Y[i]), col, 2)
            cv2.putText(img, name, (5, top + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, col, 1)
        for s in np.arange(np.ceil(t0 * 5) / 5, t1, 0.2):
            xx = int((s - t0) / (t1 - t0) * (Wp - 1))
            cv2.line(img, (xx, Hp - 18), (xx, Hp - 10 if abs(s - round(s)) > 1e-6 else Hp - 2), (200, 200, 0), 1)
            if abs(s - round(s)) < 1e-6:
                cv2.putText(img, f"{s:.0f}", (xx + 2, Hp - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 0), 1)
        for ht, s in hits:
            if t0 <= ht <= t1:
                xx = int((ht - t0) / (t1 - t0) * (Wp - 1))
                cv2.line(img, (xx, 0), (xx, Hp - 20), (255, 255, 255), 1)
                cv2.putText(img, f"{ht:.2f}", (xx + 2, 205), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        out = work / f"bag_plot_{t0:g}-{t1:g}.png"
        cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
        print(out)


if __name__ == "__main__":
    main()
