#!/usr/bin/env python3
"""Build plans/classy_c6.json: a calm, classy montage from one clip (Snapchat-308994635 = raw/c6.mp4).

Rules for this cut (from the brief: continuous punches, dodges, clean form, little text, camera that
follows the athlete, keep the bag-blocked far-side work):
  * long continuous runs; complete combos only (every shot starts with the guard set and ends with the
    guard back, so no punch is cut in half)
  * the 20-33 s run plays continuously across four shots; the cuts only change the zoom ("operator")
  * slow motion only on the dodges and on one 1-2, never on a cut-off punch
  * virtual camera tracks the body (render.py "crop": "track", track from track_camera.py)
  * soft film grade, letterbox, no flash/shake/glitch; one small end tag
Speed shapes are written as source pieces (from, to, speed); the renderer keeps the shape and scales
it so each shot fills its beats exactly.

  python3 plans/build_classy.py && python3 scripts/render.py plans/classy_c6.json --preview
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from bag_track import _slopes  # noqa: E402

BPM = 92            # Rap Killa grid (same as the first montage); change it to re-time the whole cut
B = 60 / BPM


def ramp_keys(pieces, ease=0.04):
    """Source pieces [(a, b, speed), ...] -> renderer keys [[u, speed], ...] (u = output position)."""
    durs = [(b - a) / s for a, b, s in pieces]
    total = sum(durs)
    keys, u = [], 0.0
    for (a, b, s), d in zip(pieces, durs):
        u0, u1 = u / total, (u + d) / total
        keys += [[round(u0 + (ease if u0 > 0 else 0), 4), s], [round(u1 - (ease if u1 < 1 else 0), 4), s]]
        u += d
    return keys, total


def hits_in(a, b):
    """Bag contacts: steps in the bag's velocity (bag_track) that coincide with an arm-reach peak
    (pose_track), plus contacts verified by eye on the 0.1 s frame grids where the arm is hidden."""
    cand = json.loads((ROOT / "work" / "c6" / "hit_list.json").read_text())
    return [h for h in cand if a <= h <= b]


def shot(a, b, beats, pieces=None, zoom=1.35, **kw):
    pieces = pieces or [(a, b, 1.0)]
    keys, total = ramp_keys(pieces)
    seg = {"clip": "raw/c6.mp4", "in": a, "out": b, "beats": beats, "speed": keys, "crop": "track",
           "zoom": zoom, "reps": hits_in(a, b), "hit_sfx": 0.45}
    seg.update(kw)
    seg["_note"] = f"natural length {total:.2f}s -> {beats} beats ({beats * B:.2f}s), x{total / (beats * B):.2f}"
    return seg


segments = [
    # 0  opener: two step-in jab -> lunging right cross combos (13.08, 14.04), guard set before and after
    shot(12.20, 14.75, 4, zoom=[1.30, 1.36], fade_in=0.15),
    # 1  the build-up: punches into the bag (17.2-19.7), tracking wide
    shot(17.05, 19.98, 4, zoom=[1.34, 1.38]),
    # 2  steady punching on the swinging bag, then the duck under it in slow motion (23.25-23.95)
    shot(19.98, 23.95, 7, [(19.98, 23.25, 1.0), (23.25, 23.95, 0.45)], zoom=[1.36, 1.42]),
    # 3  sets side-on: the 1-2 at 24.5/24.7 in slow motion, then five seconds of non-stop punching
    shot(23.95, 30.02, 10, [(23.95, 24.40, 1.0), (24.40, 24.95, 0.45), (24.95, 30.02, 1.0)], zoom=[1.46, 1.52]),
    # 4  the roll (slow), jab-cross-cross, and the level-change duck at 32.7 (slow)
    shot(30.02, 32.95, 6, [(30.02, 30.55, 0.45), (30.55, 32.55, 1.0), (32.55, 32.95, 0.5)], zoom=[1.38, 1.42]),
    # 5  far side, the bag in front of him: punches 37-39.7, then ducks back under the bag (slow)
    shot(36.90, 40.70, 7, [(36.90, 39.95, 1.0), (39.95, 40.45, 0.5), (40.45, 40.70, 1.0)], zoom=[1.30, 1.36]),
    # 6  side-on step-ins, slightly slowed (optical flow)
    shot(50.40, 52.55, 4, [(50.40, 52.55, 0.82)], zoom=[1.42, 1.46]),
    # 7  close-up flurry square to the camera, last right hand in slow motion, fade out; small tag
    shot(53.85, 57.25, 6, [(53.85, 56.95, 1.0), (56.95, 57.25, 0.45)], zoom=[1.34, 1.46], fade_out=0.9,
         text=[{"text": "{\\fsp18}BAG WORK", "style": "tag_small", "anim": "fade", "at": 2.45, "dur": 1.46}]),
]

plan = {
    "name": "classy_bagwork_c6_92bpm",
    "fps": 30,
    "grade": "film",
    "clarity": 0.3,
    "letterbox": 120,
    "flow_below": 0.95,             # optical-flow in-betweens for every slowed frame (smooth 0.82x too)
    "music": {"bpm": BPM},          # grid only: add the song in the app
    "export_no_music": False,
    "sfx_volume": 0.8,
    "loudness": -18,                # soft thuds under the song
    "segments": segments,
    "cover_t": round(18 * B + 1.2, 2),
}

out = Path(__file__).resolve().parent / "classy_c6.json"
out.write_text(json.dumps(plan, indent=1, ensure_ascii=False))
total = sum(s["beats"] for s in segments)
print(f"{out.name}: {len(segments)} shots, {total} beats = {total * B:.2f}s at {BPM} BPM")
for s in segments:
    print(f"  {s['in']:6.2f}-{s['out']:6.2f}  {s['beats']:2d} beats  {s['_note']}  hits {len(s['reps'])}")
