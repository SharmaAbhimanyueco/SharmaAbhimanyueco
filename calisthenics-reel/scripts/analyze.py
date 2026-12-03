#!/usr/bin/env python3
"""Look inside raw calisthenics clips.

For every clip in raw/ (or the paths given) this:
  * tracks the body with MediaPipe Pose Landmarker (Apache-2.0, runs locally),
  * classifies the body position over time (inverted / lever / flag / planche / L-sit /
    hanging / upright), finds reps (shoulder-height cycles) and static holds,
  * scores each segment so the best moments float to the top,
and writes
  work/<clip>/analysis.json   per-frame body track (render.py uses it for auto-crop) + segments
  work/<clip>/sheet.jpg       contact sheet with skeleton + labels, for a person (or Claude) to look at
  work/summary.md             one table for all clips

Position labels are geometry-based hints, not ground truth: always confirm on the contact sheet.
"""
import argparse
import contextlib
import json
import os
import sys
import warnings
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
from scipy.signal import find_peaks, savgol_filter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import VIDEO_EXT, FrameReader, even, probe  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
POSE_FPS = 10
SKELETON = [(11, 12), (11, 13), (13, 15), (12, 14), (14, 16), (11, 23), (12, 24), (23, 24),
            (23, 25), (25, 27), (24, 26), (26, 28), (0, 11), (0, 12)]
HINT = {
    "inverted": "handstand / HSPU / headstand",
    "flag": "human flag",
    "lever": "front / back lever",
    "planche": "planche / push-up / plank",
    "lsit": "L-sit / V-sit",
    "hang": "pull-up / muscle-up / hanging",
    "upright": "standing / dips / squats / setup",
    "none": "no person detected",
}
SKILL = {"flag": 4.0, "lever": 3.5, "inverted": 3.0, "planche": 2.5, "lsit": 2.5,
         "hang": 2.0, "upright": 0.7, "none": 0.0}
HOLD_CLASSES = {"inverted", "flag", "lever", "planche", "lsit"}
COLOR = {"inverted": (255, 80, 80), "flag": (255, 0, 255), "lever": (255, 170, 0),
         "planche": (0, 200, 255), "lsit": (160, 255, 0), "hang": (0, 255, 140),
         "upright": (200, 200, 200), "none": (90, 90, 90)}


def joint_angle(a, b, c):
    ba, bc = a - b, c - b
    cos = np.sum(ba * bc, -1) / (np.linalg.norm(ba, axis=-1) * np.linalg.norm(bc, axis=-1) + 1e-9)
    return np.degrees(np.arccos(np.clip(cos, -1, 1)))


def fill_nan(x):
    x = np.asarray(x, float).copy()
    ok = ~np.isnan(x)
    if ok.sum() == 0:
        return np.zeros_like(x)
    idx = np.arange(len(x))
    x[~ok] = np.interp(idx[~ok], idx[ok], x[ok])
    return x


@contextlib.contextmanager
def quiet_native_stderr():
    """MediaPipe/TFLite print warnings from C++ straight to fd 2; hide them while tracking."""
    sys.stderr.flush()
    saved = os.dup(2)
    null = os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 2)
    try:
        yield
    finally:
        os.dup2(saved, 2)
        os.close(null)
        os.close(saved)


def run_pose(path, info, model, max_side=640, thumb_every=5, roi=None):
    """roi=(x0,y0,x1,y1) fractions: run the detector on that region only (a small/far athlete gets
    enlarged before MediaPipe shrinks the image to its ~256px input); landmarks are mapped back."""
    if roi:
        max_side = int(max_side / max(roi[2] - roi[0], roi[3] - roi[1]))
    s = min(1.0, max_side / max(info["width"], info["height"]))
    w, h = even(info["width"] * s), even(info["height"] * s)
    if roi:
        rx0, ry0, rx1, ry1 = int(roi[0] * w), int(roi[1] * h), int(roi[2] * w), int(roi[3] * h)
    opts = vision.PoseLandmarkerOptions(
        base_options=mpt.BaseOptions(model_asset_path=str(model)),
        running_mode=vision.RunningMode.VIDEO, num_poses=1,
        min_pose_detection_confidence=0.4, min_pose_presence_confidence=0.4,
        min_tracking_confidence=0.4)
    lms, motion, thumbs = [], [], {}
    prev = None
    with vision.PoseLandmarker.create_from_options(opts) as det:
        for i, f in enumerate(FrameReader(path, w, h, fps=POSE_FPS)):
            src = f[ry0:ry1, rx0:rx1] if roi else f
            img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(src))
            res = det.detect_for_video(img, int(i * 1000 / POSE_FPS))
            if res.pose_landmarks:
                pts = [[p.x, p.y, p.z, p.visibility if p.visibility is not None else 1.0]
                       for p in res.pose_landmarks[0]]
                if roi:
                    pts = [[roi[0] + x * (roi[2] - roi[0]), roi[1] + y * (roi[3] - roi[1]), z, v]
                           for x, y, z, v in pts]
                lms.append(pts)
            else:
                lms.append(np.full((33, 4), np.nan).tolist())
            g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY), (96, max(2, int(96 * h / w))))
            motion.append(0.0 if prev is None else float(np.mean(cv2.absdiff(g, prev))) / 255.0)
            prev = g
            if i % thumb_every == 0:
                thumbs[i] = f.copy()
    return np.array(lms, float).reshape(-1, 33, 4), np.array(motion), thumbs, (w, h)


def majority(labels, win):
    out = labels.copy()
    half = win // 2
    for i in range(len(labels)):
        seg = list(labels[max(0, i - half): i + half + 1])
        out[i] = max(set(seg), key=seg.count)
    return out


def describe(lm, W, H, motion):
    n = len(lm)
    t = np.arange(n) / POSE_FPS
    xy = lm[..., :2] * np.array([W, H])
    vis = np.nan_to_num(lm[..., 3])
    present = vis[:, [11, 12, 23, 24]].mean(1) > 0.5
    sh = (xy[:, 11] + xy[:, 12]) / 2
    hip = (xy[:, 23] + xy[:, 24]) / 2
    an = (xy[:, 27] + xy[:, 28]) / 2
    torso = np.linalg.norm(sh - hip, axis=1)
    T = float(np.nanmedian(torso[present])) if present.any() else 1.0
    v = sh - hip
    axis = np.degrees(np.arctan2(np.abs(v[:, 0]), -v[:, 1]))      # 0 head up, 90 flat, 180 head down
    lg = an - hip
    leg_axis = np.degrees(np.arctan2(np.abs(lg[:, 0]), lg[:, 1]))  # 0 feet below hips, 90 legs flat
    lwr, rwr = xy[:, 15], xy[:, 16]
    wrist_up = ((sh[:, 1] - lwr[:, 1]) + (sh[:, 1] - rwr[:, 1])) / 2 / T
    wrist_spread = np.abs(lwr[:, 1] - rwr[:, 1]) / T
    over_head = (xy[:, 0, 1] - (lwr[:, 1] + rwr[:, 1]) / 2) / T > 0.1
    elbow = (joint_angle(xy[:, 11], xy[:, 13], xy[:, 15]) + joint_angle(xy[:, 12], xy[:, 14], xy[:, 16])) / 2

    cls = np.array(["none"] * n, dtype=object)
    for i in range(n):
        if not present[i]:
            continue
        a = axis[i]
        if a > 130:
            cls[i] = "inverted"
        elif a >= 50:
            if wrist_spread[i] > 0.9:
                cls[i] = "flag"
            elif wrist_up[i] > 0.4:
                cls[i] = "lever"
            else:
                cls[i] = "planche"
        elif over_head[i]:
            cls[i] = "hang"
        elif leg_axis[i] > 60 and a < 40:
            cls[i] = "lsit"
        else:
            cls[i] = "upright"
    cls = majority(cls, POSE_FPS)

    # body speed in torso-lengths per second
    key = [11, 12, 23, 24, 15, 16, 27, 28]
    d = np.linalg.norm(np.diff(xy[:, key], axis=0), axis=2) / T * POSE_FPS
    d = np.where(vis[1:, key] > 0.5, d, np.nan)
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        speed = np.concatenate([[0.0], np.nanmean(d, axis=1)])
    speed = np.convolve(fill_nan(speed), np.ones(5) / 5, mode="same")

    # framing track: body bbox from visible landmarks (normalized 0..1)
    good = vis > 0.5
    lmx = np.where(good, lm[..., 0], np.nan)
    lmy = np.where(good, lm[..., 1], np.nan)
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        bbox = np.stack([np.nanmin(lmx, 1), np.nanmin(lmy, 1), np.nanmax(lmx, 1), np.nanmax(lmy, 1)], 1)
    bbox[~present] = np.nan

    # segments = runs of one position class
    segs, start = [], 0
    for i in range(1, n + 1):
        if i == n or cls[i] != cls[start]:
            segs.append((cls[start], start, i))
            start = i
    sh_y = fill_nan(sh[:, 1] / T)
    if n >= 7:
        sh_y = savgol_filter(sh_y, 7, 2)
    mnorm = motion / (motion.max() + 1e-9)
    out = []
    for c, a, b in segs:
        dur = (b - a) / POSE_FPS
        if dur < 0.5:
            continue
        rec = dict(position=c, hint=HINT[c], start=round(a / POSE_FPS, 2), end=round(b / POSE_FPS, 2),
                   dur=round(dur, 2), reps=[], holds=[])
        if c != "none" and b - a >= 12:
            y = sh_y[a:b]
            tops, _ = find_peaks(-y, prominence=0.3, distance=7)
            bots, _ = find_peaks(y, prominence=0.3, distance=7)
            if len(bots):
                rec["reps"] = [round(float(a + k) / POSE_FPS, 2) for k in tops if k > bots.min()] or \
                              [round(float(a + k) / POSE_FPS, 2) for k in tops]
        if c in HOLD_CLASSES:
            still = speed[a:b] < 0.5
            k = 0
            while k < len(still):
                if still[k]:
                    j = k
                    while j < len(still) and still[j]:
                        j += 1
                    if (j - k) / POSE_FPS >= 1.0:
                        rec["holds"].append([round(float(a + k) / POSE_FPS, 2), round(float(a + j) / POSE_FPS, 2)])
                    k = j
                else:
                    k += 1
        hold = max([e - s for s, e in rec["holds"]], default=0.0)
        rec["longest_hold"] = round(hold, 2)
        rec["elbow_min"] = None if c == "none" else round(float(np.nanmin(elbow[a:b])), 1)
        rec["motion"] = round(float(mnorm[a:b].mean()), 3)
        rec["score"] = round(SKILL[c] * (1 + 0.2 * min(len(rec["reps"]), 10) + 0.3 * min(hold, 6))
                             + 2 * rec["motion"], 2)
        if rec["reps"]:
            best = [max(rec["start"], rec["reps"][0] - 1.0), min(rec["end"], rec["reps"][-1] + 0.4)]
        elif rec["holds"]:
            best = max(rec["holds"], key=lambda r: r[1] - r[0])
        else:
            mid = (rec["start"] + rec["end"]) / 2
            best = [max(rec["start"], mid - 1.0), min(rec["end"], mid + 1.0)]
        rec["best"] = [round(float(best[0]), 2), round(float(best[1]), 2)]
        out.append(rec)

    track = dict(t=np.round(t, 2).tolist(), present=present.astype(int).tolist(),
                 position=list(cls),
                 bbox=np.where(np.isnan(bbox), -1, np.round(bbox, 4)).tolist(),
                 speed=np.round(speed, 3).tolist(), motion=np.round(motion, 4).tolist())
    return out, track


def contact_sheet(name, info, thumbs, lm, track, segs, out_path, max_tiles=40):
    idx = sorted(thumbs)
    if len(idx) > max_tiles:
        idx = [idx[int(round(k))] for k in np.linspace(0, len(idx) - 1, max_tiles)]
    vertical = info["height"] >= info["width"]
    cols = 8 if vertical else 5
    tw = 1600 // cols
    th = int(round(tw * info["height"] / info["width"]))
    rows = (len(idx) + cols - 1) // cols
    head = 70
    sheet = np.full((head + rows * th, cols * tw, 3), 18, np.uint8)
    for k, i in enumerate(idx):
        im = cv2.resize(thumbs[i], (tw, th), interpolation=cv2.INTER_AREA)
        c = track["position"][i]
        col = COLOR[c]
        if track["present"][i]:
            p = lm[i]
            for a, b in SKELETON:
                if p[a, 3] > 0.4 and p[b, 3] > 0.4:
                    cv2.line(im, (int(p[a, 0] * tw), int(p[a, 1] * th)), (int(p[b, 0] * tw), int(p[b, 1] * th)),
                             col, 2, cv2.LINE_AA)
        cv2.rectangle(im, (0, 0), (tw, 22), (0, 0, 0), -1)
        cv2.putText(im, f"{i / POSE_FPS:5.1f}s {c}", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, col, 1, cv2.LINE_AA)
        r, q = divmod(k, cols)
        sheet[head + r * th: head + (r + 1) * th, q * tw: (q + 1) * tw] = im
        cv2.rectangle(sheet, (q * tw, head + r * th), ((q + 1) * tw - 1, head + (r + 1) * th - 1), (50, 50, 50), 1)
    best = max(segs, key=lambda s: s["score"]) if segs else None
    line1 = f"{name}  {info['width']}x{info['height']} {info['fps']:.0f}fps {info['duration']:.1f}s"
    line2 = (f"best: {best['position']} {best['best'][0]}-{best['best'][1]}s  reps={len(best['reps'])} "
             f"hold={best['longest_hold']}s") if best else "no person detected"
    cv2.putText(sheet, line1, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(sheet, line2, (10, 58), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 220, 255), 2, cv2.LINE_AA)
    cv2.imwrite(str(out_path), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clips", nargs="*", help="clip files (default: everything in raw/)")
    ap.add_argument("--work", default=str(ROOT / "work"))
    ap.add_argument("--model", default=str(ROOT / "models" / "pose_landmarker_full.task"))
    ap.add_argument("--roi", default=None,
                    help="x0,y0,x1,y1 (fractions): detect only in this region, for small/far athletes")
    args = ap.parse_args()
    clips = [Path(c) for c in args.clips] or sorted(p for p in (ROOT / "raw").iterdir()
                                                       if p.suffix.lower() in VIDEO_EXT)
    if not clips:
        sys.exit("no clips found in raw/")
    work = Path(args.work)
    roi = tuple(float(v) for v in args.roi.split(",")) if args.roi else None
    rows = []
    for clip in clips:
        info = probe(clip)
        print(f"\n== {clip.name}: {info['width']}x{info['height']} {info['fps']}fps {info['duration']:.1f}s",
              flush=True)
        with quiet_native_stderr():
            lm, motion, thumbs, (w, h) = run_pose(clip, info, args.model, roi=roi)
        segs, track = describe(lm, w, h, motion)
        d = work / clip.stem
        d.mkdir(parents=True, exist_ok=True)
        (d / "analysis.json").write_text(json.dumps(dict(clip=str(clip), info=info, pose_fps=POSE_FPS,
                                                         segments=segs, track=track)))
        contact_sheet(clip.name, info, thumbs, lm, track, segs, d / "sheet.jpg")
        cover = float(np.mean(track["present"])) if track["present"] else 0.0
        print(f"   person visible {cover:.0%} of the time -> {d / 'sheet.jpg'}")
        for s in sorted(segs, key=lambda s: -s["score"])[:6]:
            print(f"   {s['start']:6.1f}-{s['end']:6.1f}s  {s['position']:8s} reps={len(s['reps']):2d} "
                  f"hold={s['longest_hold']:4.1f}s score={s['score']:5.2f} best={s['best']}  ({s['hint']})")
        print(flush=True)
    for a in sorted(work.glob("*/analysis.json")):  # every clip analysed so far, not just this run
        d = json.loads(a.read_text())
        rows += [(Path(d["clip"]).name, s) for s in d["segments"]]
    md = ["| clip | from | to | position (guess) | reps | longest hold | score | best window |",
          "|---|---|---|---|---|---|---|---|"]
    for name, s in sorted(rows, key=lambda r: -r[1]["score"]):
        md.append(f"| {name} | {s['start']} | {s['end']} | {s['position']} ({s['hint']}) | {len(s['reps'])} | "
                  f"{s['longest_hold']}s | {s['score']} | {s['best'][0]}-{s['best'][1]}s |")
    (work / "summary.md").write_text("# Clip analysis (best first)\n\n" + "\n".join(md) + "\n")
    print(f"\nsummary -> {work / 'summary.md'}")


if __name__ == "__main__":
    main()
