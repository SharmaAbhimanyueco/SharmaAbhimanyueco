#!/usr/bin/env python3
"""Frame sheets for writing second-by-second notes on a bagwork clip.

One sheet per 5-second block: 5 rows (one per second) x 5 frames (every 0.2 s), cropped to the
area where the athlete and the bag are. Optional (--impacts): bag impacts found in the audio are
drawn on each row. Off by default: Snapchat's noise suppression flattens the bag thuds in these
clips, so the audio markers are unreliable.

  python3 scripts/notes_sheets.py raw/c1.mp4            # -> work/c1/sheets/block_000-005.jpg ...
  python3 scripts/notes_sheets.py raw/c1.mp4 --only 10   # just the block that starts at 10 s
Also writes work/<clip>/impacts.json (time, strength 0-1) for the montage.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import probe  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FPS = 5           # frames per second on the sheet
BLOCK = 5         # seconds per sheet
TILE_W = 200


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def load_audio(path, sr=22050):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy(), sr


def detect_impacts(path):
    """Bag impacts = strong onsets in the 60-2000 Hz band with a loud, short burst after them."""
    import librosa
    y, sr = load_audio(path)
    hop = 256
    S = np.abs(librosa.stft(y, n_fft=1024, hop_length=hop))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=1024)
    band = (freqs >= 60) & (freqs <= 2000)
    env = librosa.onset.onset_strength(S=librosa.amplitude_to_db(S[band], ref=np.max), sr=sr, hop_length=hop)
    rms = librosa.feature.rms(S=S, frame_length=1024, hop_length=hop)[0]
    times = librosa.times_like(env, sr=sr, hop_length=hop)
    peaks = librosa.util.peak_pick(env, pre_max=6, post_max=6, pre_avg=40, post_avg=40, delta=0.5, wait=8)
    if len(peaks) == 0:
        return [], times, env
    # loudness right after the onset vs the clip's typical level
    db = 20 * np.log10(rms + 1e-6)
    floor = np.percentile(db, 30)
    feats = []
    for p in peaks:
        loud = db[p:p + 6].max() - floor
        feats.append((times[p], env[p], loud))
    feats = np.array(feats)
    e_n = feats[:, 1] / (np.percentile(feats[:, 1], 95) + 1e-9)
    l_n = feats[:, 2] / (np.percentile(feats[:, 2], 95) + 1e-9)
    score = np.clip(0.5 * e_n + 0.5 * l_n, 0, 1.5)
    keep = (feats[:, 2] > 12) & (score > 0.45)
    out = [(round(float(t), 3), round(float(min(1.0, s)), 2)) for (t, _, _), s, k in zip(feats, score, keep) if k]
    return out, times, env


def frames_at(path, t0, n, roi, size):
    """n frames from t0 at FPS, cropped to roi (fractions) and scaled to size."""
    info = probe(path)
    W, H = info["width"], info["height"]
    x0, y0, x1, y1 = roi
    cw, ch = int((x1 - x0) * W) // 2 * 2, int((y1 - y0) * H) // 2 * 2
    cx, cy = int(x0 * W), int(y0 * H)
    vf = f"fps={FPS}:start_time={t0:.3f},crop={cw}:{ch}:{cx}:{cy},scale={size[0]}:{size[1]}:flags=area"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{t0:.3f}", "-i", str(path), "-t",
                          f"{n / FPS + 0.05:.3f}", "-vf", vf.replace(f":start_time={t0:.3f}", ""), "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fs = len(raw) // (size[0] * size[1] * 3)
    arr = np.frombuffer(raw[: fs * size[0] * size[1] * 3], np.uint8).reshape(fs, size[1], size[0], 3)
    return list(arr[:n])


def make_sheet(clip, t0, dur_total, impacts, roi, out_path, title):
    W, H = probe(clip)["width"], probe(clip)["height"]
    tw = TILE_W
    th = int(round(tw * (roi[3] - roi[1]) * H / ((roi[2] - roi[0]) * W)))
    nsec = int(min(BLOCK, np.ceil(dur_total - t0)))
    frames = frames_at(clip, t0, nsec * FPS, roi, (tw, th))
    strip = 26 if impacts else 6
    label_w = 84
    head = 30
    sheet = Image.new("RGB", (label_w + FPS * tw, head + nsec * (th + strip)), (18, 18, 18))
    d = ImageDraw.Draw(sheet)
    f_small, f_mid, f_big = font(13), font(15), font(17)
    d.text((6, 6), title, fill=(255, 255, 255), font=f_big)
    for r in range(nsec):
        s0 = t0 + r
        y = head + r * (th + strip)
        d.text((4, y + th // 2 - 18), f"{s0:.0f}-{s0 + 1:.0f}s", fill=(255, 220, 0), font=f_mid)
        hits = [(t, s) for t, s in impacts if s0 <= t < s0 + 1]
        if impacts:
            d.text((6, y + th // 2 + 2), f"{len(hits)} hit" + ("" if len(hits) == 1 else "s"), fill=(255, 90, 90)
                   if hits else (130, 130, 130), font=f_small)
        for c in range(FPS):
            k = r * FPS + c
            ft = s0 + c / FPS
            x = label_w + c * tw
            if k < len(frames):
                sheet.paste(Image.fromarray(frames[k]), (x, y))
            near = [s for t, s in impacts if abs(t - ft) <= 0.5 / FPS]
            if near:
                w = 2 + int(3 * max(near))
                d.rectangle([x + 1, y + 1, x + tw - 2, y + th - 2], outline=(255, 40, 40), width=w)
            d.rectangle([x, y, x + 44, y + 16], fill=(0, 0, 0))
            d.text((x + 3, y + 1), f"{ft:.1f}", fill=(255, 255, 0), font=f_small)
        # impact timeline strip under the row
        sy = y + th
        if not impacts:
            continue
        d.rectangle([label_w, sy, label_w + FPS * tw, sy + strip], fill=(30, 30, 30))
        for c in range(FPS + 1):
            xx = label_w + c * tw
            d.line([xx, sy, xx, sy + 5], fill=(110, 110, 110))
        for t, s in hits:
            xx = label_w + (t - s0) * FPS * tw
            d.line([xx, sy + 2, xx, sy + strip - 2], fill=(255, 40, 40), width=2 + int(2 * s))
        txt = "  ".join(f"{t:.2f}" for t, _ in hits) or ("no impact sound" if impacts else "")
        d.text((label_w + 6, sy + 6), txt, fill=(255, 150, 150) if hits else (120, 120, 120), font=f_small)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=86)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--roi", default="0,0.15,1,0.86", help="x0,y0,x1,y1 crop as fractions")
    ap.add_argument("--only", type=float, default=None)
    ap.add_argument("--name", default=None, help="original file name for the sheet titles")
    ap.add_argument("--impacts", action="store_true", help="draw audio-detected impacts (unreliable here)")
    a = ap.parse_args()
    clip = Path(a.clip)
    info = probe(clip)
    roi = [float(v) for v in a.roi.split(",")]
    work = ROOT / "work" / clip.stem
    work.mkdir(parents=True, exist_ok=True)
    impacts = []
    if a.impacts:
        impacts, _, _ = detect_impacts(clip)
        (work / "impacts_audio.json").write_text(json.dumps({"clip": str(clip), "duration": info["duration"],
                                                             "impacts": impacts}, indent=0))
    print(f"{clip.name}: {info['duration']:.1f}s" + (f", {len(impacts)} audio impacts" if a.impacts else ""))
    starts = [a.only] if a.only is not None else list(np.arange(0, info["duration"] - 0.3, BLOCK))
    for t0 in starts:
        t1 = min(t0 + BLOCK, info["duration"])
        name = a.name or clip.stem
        out = work / "sheets" / f"block_{int(t0):03d}-{int(round(t1)):03d}.jpg"
        make_sheet(clip, float(t0), info["duration"], impacts, roi, out,
                   f"{clip.stem} ({name})  {t0:.0f}-{t1:.0f}s" + ("   red border = impact sound" if a.impacts else ""))
    print(f"sheets -> {work / 'sheets'}")


if __name__ == "__main__":
    main()
