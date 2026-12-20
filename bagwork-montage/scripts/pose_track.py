#!/usr/bin/env python3
"""Every-frame pose pass: find every punch and every dodge, so nothing between sampled frames is missed.

MediaPipe Pose Landmarker (CPU) runs on every frame. From the landmarks:
  * punch  = an arm extension peak: wrist-to-shoulder distance (in torso lengths) rises fast and
             peaks near full reach; the arm is labelled L/R from the athlete's own side.
  * dodge  = the head drops well below its standing height (duck / roll / level change) or shifts
             sideways fast (slip).
Output: work/<clip>/pose.npz (landmarks), work/<clip>/moves.json (events) and a per-second log.

  python3 scripts/pose_track.py raw/c6.mp4
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FrameReader, probe  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
KEY = {"nose": 0, "ls": 11, "rs": 12, "le": 13, "re": 14, "lw": 15, "rw": 16, "lh": 23, "rh": 24}


def run_pose(clip):
    import mediapipe as mp
    from mediapipe.tasks.python import BaseOptions, vision
    info = probe(clip)
    fps = info["fps"]
    W, H = info["width"], info["height"]
    opts = vision.PoseLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(ROOT / "models" / "pose_landmarker_full.task")),
        running_mode=vision.RunningMode.VIDEO, num_poses=1,
        min_pose_detection_confidence=0.4, min_pose_presence_confidence=0.4, min_tracking_confidence=0.4)
    pts, vis = [], []
    with vision.PoseLandmarker.create_from_options(opts) as lm:
        for k, f in enumerate(FrameReader(clip, W, H, fps=fps)):
            img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(f))
            r = lm.detect_for_video(img, int(round(k * 1000 / fps)))
            if r.pose_landmarks:
                p = r.pose_landmarks[0]
                pts.append([[p[i].x * W, p[i].y * H] for i in KEY.values()])
                vis.append([p[i].visibility for i in KEY.values()])
            else:
                pts.append([[np.nan, np.nan]] * len(KEY))
                vis.append([0.0] * len(KEY))
    t = np.arange(len(pts)) / fps
    return t, np.array(pts, float), np.array(vis, float), fps


def analyse(t, P, V, fps):
    idx = {k: i for i, k in enumerate(KEY)}

    def g(name):
        a = P[:, idx[name]].copy()
        bad = V[:, idx[name]] < 0.3
        a[bad] = np.nan
        for d in range(2):
            ok = ~np.isnan(a[:, d])
            if ok.sum() > 2:
                a[:, d] = np.interp(t, t[ok], a[ok, d])
        return a

    sh_l, sh_r, hp_l, hp_r = g("ls"), g("rs"), g("lh"), g("rh")
    torso = np.linalg.norm((sh_l + sh_r) / 2 - (hp_l + hp_r) / 2, axis=1)
    torso = median_filter(np.nan_to_num(torso, nan=np.nanmedian(torso)), size=int(fps))  # stable scale
    moves = []
    for side, sh, wr in (("L", sh_l, g("lw")), ("R", sh_r, g("rw"))):
        ext = gaussian_filter1d(np.linalg.norm(wr - sh, axis=1) / torso, 0.8)
        spd = np.abs(np.gradient(ext)) * fps
        pk, pr = find_peaks(ext, height=0.85, prominence=0.28, distance=max(1, int(0.18 * fps)))
        for p in pk:
            lo = max(0, p - int(0.35 * fps))
            moves.append(dict(t=round(float(t[p]), 2), kind="punch", arm=side,
                              reach=round(float(ext[p]), 2), speed=round(float(spd[lo:p + 1].max()), 1)))
    nose = g("nose")
    head_y = gaussian_filter1d(nose[:, 1], 1.0)
    stand = median_filter(head_y, size=int(3 * fps))            # rolling standing height
    drop = (head_y - stand) / torso                             # + = lower than usual
    pk, _ = find_peaks(drop, height=0.35, prominence=0.3, distance=int(0.4 * fps))
    for p in pk:
        moves.append(dict(t=round(float(t[p]), 2), kind="duck", depth=round(float(drop[p]), 2)))
    head_x = gaussian_filter1d(nose[:, 0], 1.0)
    vx = np.gradient(head_x) * fps / torso
    pk, _ = find_peaks(np.abs(vx), height=2.2, distance=int(0.4 * fps))
    for p in pk:
        moves.append(dict(t=round(float(t[p]), 2), kind="slip/shift", dir="viewer-left" if vx[p] < 0 else "viewer-right",
                          speed=round(float(abs(vx[p])), 1)))
    moves.sort(key=lambda m: m["t"])
    return moves


def main():
    clip = Path(sys.argv[1])
    work = ROOT / "work" / clip.stem
    work.mkdir(parents=True, exist_ok=True)
    cache = work / "pose.npz"
    if cache.exists():
        d = np.load(cache)
        t, P, V, fps = d["t"], d["P"], d["V"], float(d["fps"])
    else:
        t, P, V, fps = run_pose(clip)
        np.savez(cache, t=t, P=P, V=V, fps=fps)
    seen = float(np.mean(V[:, 0] > 0.3))
    moves = analyse(t, P, V, fps)
    (work / "moves.json").write_text(json.dumps(moves, indent=0))
    print(f"{clip.name}: pose found in {seen:.0%} of {len(t)} frames; "
          f"{sum(m['kind'] == 'punch' for m in moves)} punches, {sum(m['kind'] == 'duck' for m in moves)} ducks, "
          f"{sum(m['kind'] == 'slip/shift' for m in moves)} fast head shifts")
    for s in range(int(t[-1]) + 1):
        ev = [m for m in moves if s <= m["t"] < s + 1]
        if ev:
            print(f"  {s:3d}s: " + "  ".join(
                f"{m['t']:.2f} {m['arm'] + '-punch' if m['kind'] == 'punch' else m['kind']}" for m in ev))


if __name__ == "__main__":
    main()
