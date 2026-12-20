#!/usr/bin/env python3
"""Virtual camera that follows the athlete: writes work/<clip>/analysis.json for render.py's
"crop": "track" mode, from the every-frame pose (pose_track.py) and the bag track (bag_track.py).

The frame centre follows the full body (head to feet, estimated from shoulders and hips), pulled
part of the way toward the bag so the bag stays in shot, then smoothed so it glides like an
operator following the action rather than jittering with every punch.

  python3 scripts/track_camera.py raw/c6.mp4 [--bag-weight 0.3] [--smooth 0.5]
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--bag-weight", type=float, default=0.3, help="0 = only the athlete, 1 = only the bag")
    ap.add_argument("--smooth", type=float, default=0.5, help="camera smoothing in seconds")
    a = ap.parse_args()
    work = ROOT / "work" / Path(a.clip).stem
    d = np.load(work / "pose.npz")
    t, P, V, fps = d["t"], d["P"], d["V"], float(d["fps"])
    W, H = 544.0, 960.0
    K = {"nose": 0, "ls": 1, "rs": 2, "le": 3, "re": 4, "lw": 5, "rw": 6, "lh": 7, "rh": 8}

    def g(n):
        q = P[:, K[n]].copy()
        q[V[:, K[n]] < 0.3] = np.nan
        for k in range(2):
            ok = ~np.isnan(q[:, k])
            q[:, k] = np.interp(t, t[ok], q[ok, k])
        return q

    sh = (g("ls") + g("rs")) / 2
    hp = (g("lh") + g("rh")) / 2
    torso = median_filter(np.linalg.norm(sh - hp, axis=1), size=int(fps))
    body_cx = median_filter((sh[:, 0] + hp[:, 0]) / 2, size=5)
    body_cy = sh[:, 1] + 1.1 * torso               # middle of head-to-feet
    body_h = 3.2 * torso
    bag = np.load(work / "bag_track.npy")          # t, x, y at half resolution
    bx = bag[:, 1] * 2
    okb = ~np.isnan(bx)
    bag_x = np.interp(t, bag[okb, 0], bx[okb])
    cx = (1 - a.bag_weight) * body_cx + a.bag_weight * bag_x
    sig = a.smooth * fps
    cx = gaussian_filter1d(cx, sig)
    cy = gaussian_filter1d(body_cy, sig)
    bh = gaussian_filter1d(body_h, sig)
    bw = bh * 0.45
    bbox = np.stack([(cx - bw / 2) / W, (cy - bh / 2) / H, (cx + bw / 2) / W, (cy + bh / 2) / H], 1)
    out = {"pose_fps": round(fps, 3), "source": "pose_track + bag_track (track_camera.py)",
           "track": {"t": [round(float(v), 3) for v in t], "bbox": [[round(float(v), 4) for v in b] for b in bbox]},
           "segments": []}
    (work / "analysis.json").write_text(json.dumps(out))
    print(f"camera track -> {work / 'analysis.json'}  (centre x {cx.min() / W:.2f}-{cx.max() / W:.2f}, "
          f"y {cy.min() / H:.2f}-{cy.max() / H:.2f}, body height {np.median(bh) / H:.0%} of frame)")


if __name__ == "__main__":
    main()
