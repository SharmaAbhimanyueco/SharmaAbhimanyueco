#!/usr/bin/env python3
"""Build plans/bagwork_montage.json: the shot list, with every key hit landing on a beat.

Each shot names its main hit (source seconds, verified frame by frame on the work/verify peeks)
and the beat inside the shot where that hit should land. For constant speed the in-point is
hit - beat*B*speed; for speed ramps the in/out points are solved from the ramp shape (the same
integration render.py uses), so the slow-motion part is centred on the impact.

  python3 plans/build_plan.py && python3 scripts/render.py plans/bagwork_montage.json --preview
"""
import json
from pathlib import Path

import numpy as np

BPM = 92        # Rap Killa (Karan Aujla, MXRCI, Azaad 4L) - add the song in-app
B = 60 / BPM
CAPTION = [216, 465, 112, 27]      # burned-in Snapchat caption box (c1, c2, c4), source pixels


def cum_frac(keys, u):
    """Fraction of the shot's source span played by output position u (0-1) for a ramp."""
    keys = sorted((float(a), float(b)) for a, b in keys)
    if keys[0][0] > 0:
        keys.insert(0, (0.0, keys[0][1]))
    if keys[-1][0] < 1:
        keys.append((1.0, keys[-1][1]))
    ug = np.linspace(0, 1, 2001)
    sg = np.interp(ug, [k[0] for k in keys], [k[1] for k in keys])
    cum = np.concatenate([[0], np.cumsum((sg[1:] + sg[:-1]) / 2 * np.diff(ug))])
    return float(np.interp(u, ug, cum) / cum[-1])


def const(clip, hit, land, beats, speed=1.0, **kw):
    """Constant speed: the hit lands `land` beats after the cut."""
    seg = dict(clip=f"raw/{clip}.mp4", **{"in": round(hit - land * B * speed, 3)}, beats=beats, speed=speed)
    seg.update(kw)
    return seg


def ramp(clip, hit, land, beats, span, keys, **kw):
    """Speed ramp (keys = [[u, speed], ...]); the hit lands `land` beats after the cut, and the
    shot plays `span` seconds of source."""
    r = cum_frac(keys, land / beats)
    t_in = hit - span * r
    seg = dict(clip=f"raw/{clip}.mp4", **{"in": round(t_in, 3), "out": round(t_in + span, 3)},
               beats=beats, speed=keys)
    seg.update(kw)
    return seg


SLOWMO = [[0, 1.0], [0.36, 1.0], [0.44, 0.3], [0.64, 0.3], [0.76, 1.1], [1, 1.1]]   # slow part centred at u=0.5
SLOW_AT_3_OF_4 = [[0, 1.0], [0.6, 1.0], [0.68, 0.27], [0.84, 0.27], [0.92, 1.0], [1, 1.0]]  # centred at u=0.75

segments = [
    # ---- bar 1, black and white: dips under the bag, springs back into a high guard (slow motion);
    #      the cross lands exactly on the downbeat of bar 2
    dict(clip="raw/c5.mp4", **{"in": 39.05, "out": 40.40}, beats=4,
         speed=[[0, 0.6], [0.74, 0.5], [1, 1.2]], bw=True, zoom=[1.12, 1.22], frame_x=0.42,
         frame_y=0.54, fade_in=0.12,
         text=[{"text": "SUNDAY\n*BAG WORK*", "style": "hook", "anim": "pop", "dur": 2.45}]),
    # ---- bar 2 downbeat: colour, flash, boom; the same shot carries on from the impact in slow motion
    dict(clip="raw/c5.mp4", **{"in": 40.38, "out": 41.10}, beats=2, speed=0.55, zoom=[1.24, 1.16],
         frame_x=0.42, frame_y=0.54, flash=True, punch=0.14, impact=True, riser=2.0,
         reps=[40.40], rep_shake=True),
    # c3: jab 50.44, cross 50.58 (bag flies), guard back
    const("c3", 50.58, 1, 2, zoom=[1.12, 1.16], frame_x=0.36, frame_y=0.53,
          reps=[50.44, 50.58], hit_sfx=True, rep_pulse=0.05, whoosh=0.5),
    # c5 side-on 1-2 rhythm: crosses 92.36, 93.36 (on beat 2), 94.10 (best form of the day)
    const("c5", 93.36, 2, 4, zoom=[1.1, 1.2], frame_x=0.40, frame_y=0.54,
          reps=[92.24, 92.36, 93.12, 93.36, 94.00, 94.10], hit_sfx=True, rep_pulse=0.04),
    # c4 silhouette against the windows: 1-2 at 73.50/73.66 and 74.28/74.46
    const("c4", 73.66, 1, 3, zoom=[1.08, 1.14], frame_x=0.26, frame_y=0.50, gamma=0.82,
          black_frames=2, reps=[73.50, 73.66, 74.28, 74.46], hit_sfx=True, rep_pulse=0.05),
    # ---- power and defence
    # c2: stepping jab, deep lunging power shot 110.75 in slow motion
    ramp("c2", 110.75, 1.5, 3, 1.1, SLOWMO, zoom=[1.1, 1.18], frame_x=0.58, frame_y=0.47, gamma=0.75,
         whoosh=0.6, reps=[110.75], hit_sfx=True, rep_shake=True),
    # c5: bob-and-weave roll, then jab 49.36 / cross 49.58
    const("c5", 49.58, 2.6, 3, zoom=[1.12, 1.2], frame_x=0.38, frame_y=0.54,
          reps=[49.36, 49.58], hit_sfx=True, rep_pulse=0.05),
    # c3: jab, deep duck, rising right 92.84
    const("c3", 92.84, 1.5, 2, speed=0.9, zoom=[1.12, 1.18], frame_x=0.32, frame_y=0.53,
          reps=[92.04, 92.84], hit_sfx=True, rep_pulse=0.05),
    # c3: two 1-2s, crosses 75.32 and 76.34
    const("c3", 75.32, 0.5, 3, zoom=[1.12, 1.18], frame_x=0.36, frame_y=0.53,
          reps=[75.04, 75.32, 76.06, 76.34], hit_sfx=True, rep_pulse=0.05),
    # ---- climax
    # c3: jab-cross, deep duck, explosive lunging cross 60.72 in slow motion (lands on beat 3)
    ramp("c3", 60.72, 3, 4, 1.65, SLOW_AT_3_OF_4, zoom=[1.12, 1.24], frame_x=0.36, frame_y=0.53,
         black_frames=2, reps=[59.92, 60.04, 60.72], hit_sfx=True, rep_shake=True),
    # c5: explodes in from long range, jab 156.06, cross 156.26 in slow motion (lands on beat 3)
    ramp("c5", 156.26, 3, 4, 1.5, [[0, 1.0], [0.55, 1.0], [0.64, 0.25], [0.86, 0.25], [0.94, 1.0], [1, 1.0]],
         zoom=[1.1, 1.22], frame_x=0.40, frame_y=0.54, whoosh=0.6,
         reps=[156.26], hit_sfx=True, rep_shake=True),
    # c5: long side-on straights 157.10, 157.80, 158.58 at real speed
    const("c5", 157.80, 1.5, 3, zoom=[1.14, 1.2], frame_x=0.40, frame_y=0.54,
          reps=[157.10, 157.80, 158.58], hit_sfx=True, rep_pulse=0.05),
    # ---- outro: last four combos, then the walk up to the camera; fade to black on the last bar
    dict(clip="raw/c5.mp4", **{"in": 179.40}, beats=7, speed=0.88, zoom=[1.1, 1.34], frame_x=0.44,
         frame_y=0.55, reps=[179.56, 179.68, 180.44, 180.55, 181.14, 181.24, 181.98], hit_sfx=True,
         fade_out=0.8,
         text=[{"text": "SUNDAY *BAG WORK*", "style": "hook2", "anim": "fade", "at": 3.15, "dur": 1.42},
               {"text": "20 · 12 · 2026", "style": "sub", "anim": "fade", "at": 3.3, "dur": 1.27}]),
]

plan = {
    "name": "bagwork_montage_rapkilla_92bpm",
    "fps": 30,
    "grade": "cinema",
    "clarity": 0.5,
    "letterbox": 100,
    "music": {"bpm": BPM},          # beat grid only: Rap Killa is added in the Instagram/Snapchat app
    "export_no_music": False,       # the main file already has no music (punch SFX only)
    "sfx_volume": 0.8,
    "loudness": -16,                # SFX sit under the song: Instagram/Snapchat mix them with the track
    "captions": {"raw/c1.mp4": CAPTION, "raw/c2.mp4": CAPTION, "raw/c4.mp4": CAPTION},
    "segments": segments,
    "cover_t": round(33 * B + 0.05, 2),   # the long-range cross landing (climax)
}

out = Path(__file__).resolve().parent / "bagwork_montage.json"
out.write_text(json.dumps(plan, indent=1, ensure_ascii=False))
total = sum(s["beats"] for s in segments)
print(f"{out.name}: {len(segments)} shots, {total} beats = {total * B:.2f}s at {BPM} BPM")
for s in segments:
    print(f"  {s['clip'][4:6]}  in {s['in']:7.3f}" + (f"  out {s['out']:7.3f}" if 'out' in s else "") +
          f"  {s['beats']} beats")
