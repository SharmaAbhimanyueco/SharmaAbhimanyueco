#!/usr/bin/env python3
"""Render a vertical Instagram Reel (1080x1920, H.264/AAC, -14 LUFS) from an edit plan (JSON).

  python3 scripts/render.py plans/reel.json            # full quality
  python3 scripts/render.py plans/reel.json --preview  # half-res fast draft

Everything is local and free: ffmpeg (encode, grade, libass text), OpenCV (body-tracking crop,
optical-flow slow motion, zoom punches, shake, whips), librosa (beat detection), numpy/scipy (SFX).
Plan format: see plans/example_plan.json and README.md.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_fx as afx  # noqa: E402
from common import FrameReader, even, probe  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SR = afx.SR
ACCENT = (255, 215, 0)

GRADES = {
    "none": "",
    "punchy": "eq=contrast=1.10:saturation=1.20:gamma=0.97,unsharp=5:5:0.55,vignette=angle=PI/5",
    "moody": ("eq=contrast=1.16:brightness=-0.025:saturation=0.85,"
              "colorbalance=rs=-0.04:bs=0.07:rh=0.05:bh=-0.04,unsharp=5:5:0.6,vignette=angle=PI/4.5,"
              "noise=alls=5:allf=t"),
    "gritty_bw": "hue=s=0,eq=contrast=1.35:brightness=-0.02,unsharp=5:5:0.8,vignette=angle=PI/4,noise=alls=9:allf=t",
    "night": ("eq=contrast=1.08:saturation=1.12:gamma=0.98,colorbalance=rs=0.03:gs=-0.05:bs=0.03:rm=0.02:gm=-0.06:bm=0.02,"
              "unsharp=5:5:0.55,vignette=angle=PI/5"),
    "clean": "unsharp=3:3:0.25,vignette=angle=PI/6",
    "cinema": ("curves=all='0/0.02 0.25/0.21 0.5/0.5 0.75/0.79 1/0.98',"
               "colorbalance=rs=-0.03:gs=-0.01:bs=0.04:rh=0.04:gh=0.01:bh=-0.03,eq=saturation=1.06,"
               "vignette=angle=PI/5,noise=alls=4:allf=t"),
    "film": ("curves=all='0/0.03 0.3/0.26 0.7/0.74 1/0.97',eq=saturation=0.82:contrast=1.04,"
             "colorbalance=rs=-0.02:bs=0.03:rh=0.04:gh=0.015:bh=-0.03,vignette=angle=PI/5.5,noise=alls=5:allf=t"),
    "warm": "eq=contrast=1.08:saturation=1.10,colorbalance=rm=0.05:bm=-0.05,unsharp=5:5:0.5,vignette=angle=PI/5",
}

# name: font, size, text colour, outline colour, outline, shadow, alignment(numpad), marginV, border style
STYLES = {
    "hook": ("Anton", 128, (255, 255, 255), (0, 0, 0), 7, 3, 8, 380, 1),
    "label": ("Anton", 88, (255, 255, 255), (0, 0, 0), 6, 2, 2, 560, 1),
    "big": ("Anton", 190, (255, 255, 255), (0, 0, 0), 9, 4, 5, 0, 1),
    "counter": ("Anton", 150, ACCENT, (0, 0, 0), 8, 3, 9, 340, 1),
    "sub": ("Inter ExtraBold", 54, (255, 255, 255), (0, 0, 0), 4, 0, 2, 470, 1),
    "box": ("Inter ExtraBold", 66, (12, 12, 12), (255, 255, 255), 18, 0, 8, 420, 3),
    "hook2": ("Anton", 96, (255, 255, 255), (0, 0, 0), 6, 3, 8, 520, 1),
    "pov": ("Inter ExtraBold", 70, (255, 255, 255), (0, 0, 0), 3, 2, 8, 0, 1),
    "tag_small": ("Bebas Neue", 66, (235, 235, 235), (0, 0, 0), 0, 2, 2, 560, 1),
    "tag": ("Anton", 90, (255, 255, 255), (0, 0, 0), 6, 2, 7, 330, 1),
}
# Instagram UI covers these areas (1080x1920): keep text out of them
SAFE_BOXES = [(0, 0, 1080, 220), (0, 1500, 1080, 1920), (940, 900, 1080, 1500)]


def log(*a):
    print(*a, flush=True)


# ------------------------------------------------------------------ helpers
def ease(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def speed_fn(spec):
    if spec is None:
        spec = 1.0
    if isinstance(spec, (int, float)):
        keys = [(0.0, float(spec)), (1.0, float(spec))]
    else:
        keys = sorted((float(u), float(s)) for u, s in spec)
    if keys[0][0] > 0:
        keys.insert(0, (0.0, keys[0][1]))
    if keys[-1][0] < 1:
        keys.append((1.0, keys[-1][1]))
    us, ss = np.array([k[0] for k in keys]), np.array([k[1] for k in keys])
    return lambda u: np.interp(u, us, ss)


def load_audio(path, start=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{max(0, start):.3f}", "-i", str(path)]
    if dur:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def music_analysis(path):
    import librosa
    y, sr = librosa.load(str(path), sr=22050, mono=True)
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="time")
    rms = librosa.feature.rms(y=y, hop_length=512)[0]
    tt = librosa.times_like(rms, sr=sr, hop_length=512)
    w = 43
    sm = np.convolve(rms, np.ones(w) / w, "same")
    jump = np.zeros_like(sm)
    jump[w:] = sm[w:] - sm[:-w]
    jump[tt < 3] = 0
    drop = float(tt[int(np.argmax(jump))]) if len(jump) else 0.0
    if len(beats):
        drop = float(beats[np.argmin(np.abs(beats - drop))])
    return float(np.atleast_1d(tempo)[0]), np.asarray(beats, float), drop


class Track:
    """Smoothed body-centre track of one clip (from analyze.py), queried at source times."""

    def __init__(self, analysis):
        self.ok = False
        self.reps = []
        if not analysis:
            return
        self.reps = sorted(r for s in analysis.get("segments", []) for r in s.get("reps", []))
        tr = analysis["track"]
        t = np.array(tr["t"], float)
        bb = np.array(tr["bbox"], float)
        valid = bb[:, 0] >= 0
        if valid.sum() < 2:
            return
        sig = analysis.get("pose_fps", 10) * 0.35

        def smooth(v):
            v = np.interp(t, t[valid], v[valid])
            return gaussian_filter1d(v, sig)

        self.t = t
        self.cx = smooth((bb[:, 0] + bb[:, 2]) / 2)
        self.cy = smooth((bb[:, 1] + bb[:, 3]) / 2)
        self.bw = smooth(bb[:, 2] - bb[:, 0])
        self.bh = smooth(bb[:, 3] - bb[:, 1])
        self.ok = True

    def at(self, ts):
        if not self.ok:
            n = len(np.atleast_1d(ts))
            return np.full(n, .5), np.full(n, .5), np.full(n, .4), np.full(n, .6)
        return (np.interp(ts, self.t, self.cx), np.interp(ts, self.t, self.cy),
                np.interp(ts, self.t, self.bw), np.interp(ts, self.t, self.bh))


def remove_caption(frame, box):
    """Inpaint thin white caption text (Snapchat) inside box = [x, y, w, h]: only the bright,
    low-saturation stroke pixels are replaced, so whatever is behind the text survives."""
    x, y, w, h = box
    roi = frame[y:y + h, x:x + w]
    hsv = cv2.cvtColor(roi, cv2.COLOR_RGB2HSV)
    m = ((hsv[..., 2] > 150) & (hsv[..., 1] < 80)).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=2)
    if not m.any():
        return frame
    pad = 6
    x0, y0 = max(0, x - pad), max(0, y - pad)
    x1, y1 = min(frame.shape[1], x + w + pad), min(frame.shape[0], y + h + pad)
    big = frame[y0:y1, x0:x1].copy()
    mm = np.zeros(big.shape[:2], np.uint8)
    mm[y - y0:y - y0 + h, x - x0:x - x0 + w] = m
    fixed = cv2.inpaint(big, mm, 4, cv2.INPAINT_TELEA)
    out = frame.copy()
    out[y0:y1, x0:x1] = fixed
    return out


class FlowInterp:
    """Optical-flow in-between frames (OpenCV DIS) for smooth slow motion."""

    def __init__(self):
        self.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        self.grid = None

    def __call__(self, a, b, alpha):
        h, w = a.shape[:2]
        s = 0.5
        ga = cv2.cvtColor(cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
        gb = cv2.cvtColor(cv2.resize(b, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
        fab = cv2.resize(self.dis.calc(ga, gb, None), (w, h)) / s
        fba = cv2.resize(self.dis.calc(gb, ga, None), (w, h)) / s
        if self.grid is None or self.grid[0].shape != (h, w):
            gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
            self.grid = (gx, gy)
        gx, gy = self.grid
        alpha = float(alpha)
        f32 = np.float32
        wa = cv2.remap(a, (gx - alpha * fab[..., 0]).astype(f32), (gy - alpha * fab[..., 1]).astype(f32),
                       cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        wb = cv2.remap(b, (gx - (1 - alpha) * fba[..., 0]).astype(f32), (gy - (1 - alpha) * fba[..., 1]).astype(f32),
                       cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return cv2.addWeighted(wa, 1 - alpha, wb, alpha, 0)


# ------------------------------------------------------------------ text (ASS / libass)
def bgr_hex(rgb):
    r, g, b = rgb
    return f"&H{b:02X}{g:02X}{r:02X}&"


def ass_time(t):
    t = max(0.0, t)
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def ass_text(text, style, anim):
    prim = bgr_hex(STYLES[style][2])
    txt = text.replace("\n", "\\N")
    if "→" in txt:
        txt = txt.replace("→", f"{{\\fnDejaVu Sans\\b1}}→{{\\fn{STYLES[style][0]}\\b0}}")
    parts = txt.split("*")
    txt = "".join(f"{{\\1c{bgr_hex(ACCENT)}}}{p}{{\\1c{prim}}}" if i % 2 else p for i, p in enumerate(parts))
    parts = txt.split("~")
    txt = "".join(f"{{\\s1\\alpha&H40&}}{p}{{\\s0\\alpha&H00&}}" if i % 2 else p for i, p in enumerate(parts))
    if anim == "words":
        words = txt.split(" ")
        txt = " ".join(f"{{\\alpha&HFF&\\t({k * 110},{k * 110 + 1},\\alpha&H00&)}}{w}" for k, w in enumerate(words))
        return "{\\fad(0,120)}" + txt
    if anim == "pop":
        return "{\\fscx135\\fscy135\\t(0,140,\\fscx100\\fscy100)\\fad(0,120)}" + txt
    if anim == "fade":
        return "{\\fad(150,150)}" + txt
    return txt


def write_ass(events, path):
    head = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0",
            "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
            "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding"]
    for name, (font, size, col, ocol, ow, sh, al, mv, bs) in STYLES.items():
        c = lambda rgb, a=0: f"&H{a:02X}{rgb[2]:02X}{rgb[1]:02X}{rgb[0]:02X}"  # noqa: E731
        mr = 90 if name == "counter" else 80
        head.append(f"Style: {name},{font},{size},{c(col)},{c(col)},{c(ocol)},{c((0, 0, 0), 0x70)},0,0,0,0,"
                    f"100,100,1,0,{bs},{ow},{sh},{al},80,{mr},{mv},1")
    head += ["", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for e in sorted(events, key=lambda e: e["t0"]):
        pos = f"{{\\pos({e['pos'][0]},{e['pos'][1]})}}" if e.get("pos") else ""
        head.append(f"Dialogue: 0,{ass_time(e['t0'])},{ass_time(e['t1'])},{e['style']},,0,0,0,,"
                    f"{pos}{ass_text(e['text'], e['style'], e.get('anim', 'pop'))}")
    Path(path).write_text("\n".join(head) + "\n")


# ------------------------------------------------------------------ main render
class Renderer:
    def __init__(self, plan, plan_path, preview=False):
        self.plan = plan
        self.base = Path(plan.get("base_dir", plan_path.parent.parent))
        self.preview = preview
        self.k = 0.5 if preview else 1.0
        self.W, self.H = even(1080 * self.k), even(1920 * self.k)
        self.fps = float(plan.get("fps", 30))
        self.flow = FlowInterp()
        self.clarity = float(plan.get("clarity", 0.0))
        self.bloom = float(plan.get("bloom", 0.0))
        self._clahe = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8))
        self.infos, self.tracks = {}, {}
        # burned-in captions to remove: {"raw/c1.mp4": [x, y, w, h]} in source pixels
        self.captions = plan.get("captions", {})
        self.events, self.sfx, self.counter_marks = [], [], []
        self.name = plan.get("name", plan_path.stem)
        self.out_dir = self.base / "output"
        self.work = self.base / "work" / ("_render_" + self.name)
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.work.mkdir(parents=True, exist_ok=True)

    def path(self, p):
        p = Path(p)
        return p if p.is_absolute() else self.base / p

    def clip_info(self, clip):
        if clip not in self.infos:
            self.infos[clip] = probe(self.path(clip))
            a = self.base / "work" / Path(clip).stem / "analysis.json"
            self.tracks[clip] = Track(json.loads(a.read_text()) if a.exists() else None)
            if not a.exists():
                log(f"   (no analysis for {clip}: centre crop; run analyze.py for body tracking)")
        return self.infos[clip], self.tracks[clip]

    # ---- timeline
    def build_beats(self, est_total):
        m = self.plan.get("music") or {}
        self.music = None
        if m.get("path"):
            p = self.path(m["path"])
            tempo, beats, drop = music_analysis(p)
            start = float(m.get("start", 0.0))
            if "drop_at" in m:  # put the song's drop at this output time
                start = (float(m["song_drop"]) if "song_drop" in m else drop) - float(m["drop_at"])
            if len(beats) and m.get("snap_start", True):
                start = float(beats[np.argmin(np.abs(beats - start))])
            start = max(0.0, start)
            log(f"music: {p.name} tempo~{tempo:.1f} BPM, detected drop at {drop:.2f}s, using song from {start:.2f}s")
            self.music = ("file", p, start)
            beats = beats[beats >= start - 1e-3] - start
            bpm = tempo
        else:
            bpm = float(m.get("bpm", self.plan.get("bpm", 140)))
            beats = np.arange(0, est_total + 30, 60 / bpm) + float(m.get("offset", 0.0))
            if m.get("synth"):
                self.music = ("synth", bpm, int(m.get("intro_bars", 1)))
        if len(beats) < 2:
            beats = np.arange(0, est_total + 30, 0.5)
        # extend the grid past the song end with the last interval
        step = float(np.median(np.diff(beats[-8:])))
        extra = np.arange(beats[-1] + step, beats[-1] + step * 200, step)
        self.beats = np.concatenate([beats, extra])
        self.bpm = bpm

    def layout(self):
        segs = self.plan["segments"]
        t = 0.0
        for s in segs:
            if "beats" in s:
                b0 = int(np.argmin(np.abs(self.beats - t)))
                t1 = float(self.beats[b0 + int(s["beats"])])
            else:
                t1 = t + float(s["dur"])
                if self.plan.get("snap_to_beat", True):
                    t1 = float(self.beats[np.argmin(np.abs(self.beats - t1))])
                    if t1 <= t + 0.2:
                        t1 = t + float(s["dur"])
            s["_t0"], s["_t1"] = t, t1
            t = t1
        self.total = t

    # ---- framing
    def frame_geometry(self, seg, info, track, src_t):
        Wd, Hd = seg["_dec"]
        ar = Wd / Hd
        tgt = 9 / 16
        cx, cy, bw, bh = track.at(src_t)
        if "frame_x" in seg:
            cx = np.full_like(cx, float(seg["frame_x"]))
        if "frame_y" in seg:
            cy = np.full_like(cy, float(seg["frame_y"]))
        mode = seg.get("crop", "auto")
        if mode == "auto":
            need = float(np.max(bw)) * Wd * 1.25
            mode = "track" if (ar <= tgt * 1.05 or need <= Hd * tgt) else "fit"
        return mode, cx * Wd, cy * Hd, bw * Wd, bh * Hd

    def zoom_curve(self, seg, n, t_out, rep_out, auto_z=1.0):
        u = np.arange(n) / max(1, n - 1)
        z = seg.get("zoom", 1.0)
        if z == "auto":
            z = auto_z
        if isinstance(z, (list, tuple)):
            z = z[0] + (z[1] - z[0]) * ease(u)
        else:
            z = np.full(n, float(z))
        rel = t_out - seg["_t0"]
        if seg.get("punch"):
            z = z * (1 + float(seg["punch"]) * np.exp(-rel / 0.09))
        pulses = []
        if seg.get("beat_pulse"):
            pulses += [(b, float(seg["beat_pulse"])) for b in self.beats if seg["_t0"] < b < seg["_t1"]]
        if seg.get("rep_pulse"):
            pulses += [(r, float(seg["rep_pulse"])) for r in rep_out]
        for tb, p in pulses:
            d = t_out - tb
            z = z * (1 + p * np.where(d >= 0, np.exp(-d / 0.09), 0))
        shake = np.zeros((n, 2))
        shakes = list(seg.get("shake", []))
        if seg.get("rep_shake"):
            shakes += [r - seg["_t0"] for r in rep_out]
        for ts in shakes:
            d = rel - (0.0 if ts == "start" else float(ts))
            amp = np.where(d >= 0, 22 * self.k * np.exp(-d / 0.08), 0)
            shake[:, 0] += amp * np.sin(2 * np.pi * 23 * d)
            shake[:, 1] += amp * np.cos(2 * np.pi * 17 * d)
            z = z * (1 + np.where(d >= 0, 0.04 * np.exp(-d / 0.15), 0))
        return np.maximum(z, 1.0), shake

    def compose(self, frame, mode, cx, cy, bw, bh, z, shake):
        Hd, Wd = frame.shape[:2]
        W, H = self.W, self.H
        if mode == "track":
            ch = Hd / z
            cw = ch * 9 / 16
            if cw > Wd:
                cw = Wd / z
                ch = cw * 16 / 9
            x0 = float(np.clip(cx - cw / 2, 0, Wd - cw))
            y0 = float(np.clip(cy - ch / 2, 0, Hd - ch))
            s = H / ch
            M = np.float32([[s, 0, -x0 * s + shake[0]], [0, s, -y0 * s + shake[1]]])
            return cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        # fit: whole action visible, blurred zoomed copy fills the background
        small = cv2.resize(frame, (max(8, Wd // 10), max(8, Hd // 10)), interpolation=cv2.INTER_AREA)
        sc = max(W / small.shape[1], H / small.shape[0])
        bg = cv2.resize(small, (int(np.ceil(small.shape[1] * sc)), int(np.ceil(small.shape[0] * sc))),
                        interpolation=cv2.INTER_LINEAR)
        oy, ox = (bg.shape[0] - H) // 2, (bg.shape[1] - W) // 2
        bg = cv2.GaussianBlur(bg[oy:oy + H, ox:ox + W], (0, 0), 18 * self.k)
        bg = (bg.astype(np.float32) * 0.5).astype(np.uint8)
        fw = Wd / z
        fh = fw * Hd / Wd
        x0 = float(np.clip(cx - fw / 2, 0, Wd - fw))
        y0 = float(np.clip(cy - fh / 2, 0, Hd - fh))
        s = W / fw
        ty = H * 0.47 - fh * s / 2
        M = np.float32([[s, 0, -x0 * s + shake[0]], [0, s, -y0 * s + ty + shake[1]]])
        flags = cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC
        return cv2.warpAffine(frame, M, (W, H), dst=bg, flags=flags, borderMode=cv2.BORDER_TRANSPARENT)

    def enhance(self, img, bloom=0.0):
        """Clarity for muscle definition: CLAHE local contrast + mid-frequency (structure) boost on
        luminance only, plus a soft bloom around bright highlights (floodlights). No reshaping."""
        lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
        L = lab[..., 0]
        a = self.clarity
        L = cv2.addWeighted(L, 1 - 0.55 * a, self._clahe.apply(L), 0.55 * a, 0)
        blur = cv2.GaussianBlur(L, (0, 0), 9 * self.k)
        L = cv2.addWeighted(L, 1 + 0.45 * a, blur, -0.45 * a, 0)
        lab[..., 0] = L
        out = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        if bloom > 0:
            hi = cv2.threshold(cv2.cvtColor(out, cv2.COLOR_RGB2GRAY), 225, 255, cv2.THRESH_TOZERO)[1]
            glow = cv2.GaussianBlur(hi, (0, 0), 25 * self.k).astype(np.float32) * bloom
            out = np.clip(out.astype(np.float32) + glow[..., None] * np.array([1.0, 0.95, 0.85]), 0, 255).astype(np.uint8)
        return out

    @staticmethod
    def whip(img, amount, direction):
        if amount <= 0:
            return img
        w = img.shape[1]
        L = int(4 + amount * 0.09 * w) | 1
        k = np.zeros((1, L), np.float32)
        k[0, :] = 1.0 / L
        img = cv2.filter2D(img, -1, k)
        return np.roll(img, int(direction * amount * 0.35 * w), axis=1)

    def render_segment(self, seg, f0, f1, write):
        clip = seg["clip"]
        info, track = self.clip_info(clip)
        n = f1 - f0
        D = n / self.fps
        t_out = (f0 + np.arange(n)) / self.fps
        sp = speed_fn(seg.get("speed"))
        ug = np.linspace(0, 1, 2001)
        sg = sp(ug)
        cum = np.concatenate([[0], np.cumsum((sg[1:] + sg[:-1]) / 2 * np.diff(ug))])
        scale = 1.0
        if "out" in seg:
            scale = (float(seg["out"]) - float(seg["in"])) / (D * cum[-1])
        src = float(seg["in"]) + np.interp(np.arange(n) / n, ug, D * cum * scale)
        eff = sp(np.arange(n) / n) * scale
        if src[-1] > info["duration"] - 0.05:
            log(f"   ! {clip}: plan runs past clip end ({src[-1]:.2f}s > {info['duration']:.2f}s); clamping")
            src = np.minimum(src, info["duration"] - 0.05)
        # decode size: enough pixels for the crop, never upscaled at decode
        Hs, Ws = info["height"], info["width"]
        dh = min(Hs, int(2304 * self.k))
        dw = even(Ws * dh / Hs)
        dh = even(dh)
        seg["_dec"] = (dw, dh)
        sfps = info["fps"] if 1 <= info["fps"] <= 240 else 30
        start = max(0.0, src[0] - 0.1)
        reader = FrameReader(self.path(clip), dw, dh, start=start, duration=src[-1] - start + 0.4, fps=sfps)
        buf, nxt, last = {}, 0, None
        cap = self.captions.get(clip)
        cap_box = None
        if cap:
            sx = dw / Ws
            cap_box = [int(round(v * sx)) for v in cap]

        def get(i):
            nonlocal nxt, last
            while nxt <= i:
                f = reader.read()
                if f is None:
                    break
                if cap_box is not None:
                    f = remove_caption(f, cap_box)
                buf[nxt] = f
                last = nxt
                nxt += 1
            for key in [k for k in buf if k < i - 1]:
                del buf[key]
            return buf.get(i, buf[last] if last is not None else None)

        # rep / timer overlays mapped from source time to output time
        def to_out(ts):
            return np.interp(np.atleast_1d(ts), src, t_out)

        tol = 2.0 / sfps + float(eff.max()) / self.fps  # a rep landing exactly on the cut still counts
        reps = [r for r in seg.get("reps", track.reps) if src[0] - tol <= r <= src[-1] + tol]
        rep_out = list(to_out(reps)) if reps else []
        if "counter" in seg and rep_out:
            c = seg["counter"] if isinstance(seg["counter"], dict) else {}
            for tr in rep_out:  # numbered globally in counter_events(), so the count carries across cuts
                self.counter_marks.append((float(tr), c))
                if c.get("tick", True):
                    self.sfx.append((float(tr), "tick", 0.5))
        if seg.get("hit_sfx") and reps:
            g = float(seg["hit_sfx"]) if not isinstance(seg["hit_sfx"], bool) else 0.8
            for r, tr in zip(reps, rep_out):
                k = int(np.clip(round((tr - seg["_t0"]) * self.fps), 0, n - 1))
                slow = eff[k] < 0.7
                self.sfx.append((float(tr), "boom" if slow else "punch", g * (1.0 if slow else 0.85)))
        if seg.get("timer"):
            tm = seg["timer"]
            a, b = float(tm["from"]), float(tm["to"])
            oa, ob = to_out([a, b])
            for tt in np.arange(oa, ob, 0.1):
                val = np.interp(tt, t_out, src) - a
                self.events.append(dict(t0=tt, t1=min(tt + 0.1, ob) if tt + 0.1 < ob else seg["_t1"],
                                        style=tm.get("style", "counter"), anim="none",
                                        text=f"{tm.get('prefix', '')}{max(0, val):.1f}{tm.get('suffix', 's')}"))
        for tx in seg.get("text", []):
            t0 = seg["_t0"] + float(tx.get("at", 0))
            t1 = t0 + float(tx["dur"]) if "dur" in tx else seg["_t1"]
            self.events.append(dict(t0=t0, t1=t1, style=tx.get("style", "label"), text=tx["text"],
                                    anim=tx.get("anim", "pop"), pos=tx.get("pos")))
        # sound design at the cut
        if seg.get("whoosh"):
            self.sfx.append((seg["_t0"], "whoosh", float(seg["whoosh"]) if not isinstance(seg["whoosh"], bool) else 0.7))
        if seg.get("impact"):
            self.sfx.append((seg["_t0"], "impact", float(seg["impact"]) if not isinstance(seg["impact"], bool) else 0.9))
        if seg.get("riser"):
            self.sfx.append((seg["_t0"], "riser", float(seg["riser"])))
        for fx in seg.get("sfx", []):
            self.sfx.append((seg["_t0"] + float(fx.get("at", 0)), fx["kind"], float(fx.get("gain", 0.6))))

        mode, cxs, cys, bws, bhs = self.frame_geometry(seg, info, track, src)
        dw_, dh_ = seg["_dec"]
        if mode == "fit":  # zoom so the body spans ~75% of the width
            auto_z = float(np.clip(0.75 * dw_ / (np.max(bws) + 1e-6), 1.0, 1.8))
        else:  # zoom so the body spans ~75% of the height
            auto_z = float(np.clip(0.75 * dh_ / (np.max(bhs) + 1e-6), 1.0, 1.6))
        z, shake = self.zoom_curve(seg, n, t_out, rep_out, auto_z)
        log(f"   {seg['_t0']:6.2f}-{seg['_t1']:6.2f}s  {Path(clip).name} src {src[0]:.2f}-{src[-1]:.2f}s  "
            f"speed {eff.min():.2f}-{eff.max():.2f}x  {mode}  zoom {z.min():.2f}-{z.max():.2f}")
        interp = seg.get("interp", self.plan.get("interp", "flow"))
        nwhip = int(round(0.13 * self.fps))
        lut = None
        if seg.get("gamma"):  # <1 lifts shadows (backlit clips), >1 darkens
            lut = np.clip(((np.arange(256) / 255.0) ** float(seg["gamma"])) * 255, 0, 255).astype(np.uint8)
        for k in range(n):
            fi = (src[k] - start) * sfps
            i0 = int(np.floor(fi))
            a = fi - i0
            fa = get(i0)
            if fa is None:
                break
            if interp == "flow" and eff[k] < float(self.plan.get("flow_below", 0.8)) and 0.12 < a < 0.88:
                fb = get(i0 + 1)
                img = self.flow(fa, fb, a) if fb is not None else fa
            elif interp == "blend" and 0.12 < a < 0.88:
                fb = get(i0 + 1)
                img = cv2.addWeighted(fa, 1 - a, fb, a, 0) if fb is not None else fa
            else:
                img = get(int(round(fi))) if a >= 0.5 else fa
            out = self.compose(img, mode, cxs[k], cys[k], bws[k], bhs[k], z[k], shake[k])
            if lut is not None:
                out = cv2.LUT(out, lut)
            if self.clarity > 0:
                out = self.enhance(out, float(seg.get("bloom", self.bloom)))
            if seg.get("bw"):
                g = cv2.cvtColor(out, cv2.COLOR_RGB2GRAY)
                out = cv2.merge([g, g, g])
            if seg.get("flash") and k < 3:
                al = [0.8, 0.45, 0.15][k]
                out = cv2.addWeighted(out, 1 - al, np.full_like(out, 255), al, 0)
            if seg.get("glitch") and k < 4:
                dx = int([24, 14, 8, 3][k] * self.k)
                out = out.copy()
                out[..., 0] = np.roll(out[..., 0], dx, axis=1)
                out[..., 2] = np.roll(out[..., 2], -dx, axis=1)
            if seg.get("whip_in") and k < nwhip:
                out = self.whip(out, (1 - k / nwhip) ** 2, -1)
            if seg.get("whip_out") and k >= n - nwhip:
                out = self.whip(out, ((k - (n - nwhip) + 1) / nwhip) ** 2, 1)
            if seg.get("fade_out") and k >= n - int(float(seg["fade_out"]) * self.fps):
                al = (k - (n - int(float(seg["fade_out"]) * self.fps))) / max(1, int(float(seg["fade_out"]) * self.fps))
                out = (out.astype(np.float32) * (1 - al)).astype(np.uint8)
            nfi = int(float(seg.get("fade_in", 0)) * self.fps)
            if nfi and k < nfi:  # rise out of black
                out = (out.astype(np.float32) * ((k + 1) / (nfi + 1))).astype(np.uint8)
            if k < int(seg.get("black_frames", 0)):  # blackout hit on the beat
                out = np.zeros_like(out)
            lb = int(self.plan.get("letterbox", 0) * self.k)
            if lb:  # cinematic bars (mostly where Instagram's own UI sits)
                out = out.copy()
                out[:lb] = 0
                out[-lb:] = 0
            write(out)
        reader.close()

    # ---- audio
    def build_audio(self):
        n = int((self.total + 0.05) * SR)
        mix = np.zeros((n, 2), np.float32)
        m = self.plan.get("music") or {}
        vol = float(m.get("volume", 1.0))
        if self.music and self.music[0] == "file":
            a = load_audio(self.music[1], self.music[2], self.total + 0.1)[:n]
            mix[:len(a)] += a * vol
        elif self.music and self.music[0] == "synth":
            a, _, drop = afx.guide_beat(self.music[1], self.total + 0.1, self.music[2])
            mix[:min(n, len(a))] += a[:n] * vol
        sfx = np.zeros_like(mix)
        cache = {}
        for t, kind, gain in self.sfx:
            if kind not in cache:
                cache[kind] = afx.SFX[kind]()
            x = cache[kind]
            if kind == "whoosh":
                i = int((t - 0.7 * len(x) / SR) * SR)
            elif kind == "riser":
                x = afx.riser(max(0.3, gain))
                i, gain = int((t - len(x) / SR) * SR), 0.6
            else:
                i = int(t * SR)
            a0, b0 = max(0, i), min(n, i + len(x))
            if b0 > a0:
                sfx[a0:b0] += x[a0 - i: b0 - i] * gain
        sfx_gain = float(self.plan.get("sfx_volume", 0.55))
        # original clip audio (only for constant-speed segments)
        for s in self.plan["segments"]:
            g = float(s.get("orig_audio", 0))
            if g > 0 and not isinstance(s.get("speed", 1.0), list) and float(s.get("speed", 1.0)) == 1.0:
                if self.infos[s["clip"]]["has_audio"]:
                    a = load_audio(self.path(s["clip"]), float(s["in"]), s["_t1"] - s["_t0"])
                    i = int(s["_t0"] * SR)
                    mix[i:i + len(a)] += a[: max(0, n - i)] * g
        full = mix + sfx * sfx_gain
        fo = float(self.plan.get("audio_fade_out", 0.0))
        if fo > 0:
            k = int(fo * SR)
            full[-k:] *= np.linspace(1, 0, k)[:, None]
        wavfile.write(self.work / "mix.wav", SR, full.astype(np.float32))
        wavfile.write(self.work / "sfx_only.wav", SR, (sfx * sfx_gain).astype(np.float32))

    @staticmethod
    def loudnorm_filter(wav, target="I=-14:TP=-1.5:LRA=11"):
        """Two-pass EBU R128 normalisation (measure, then apply linearly) plus a brick-wall limiter,
        so SFX hits can't push the true peak over 0 dBFS after AAC encoding."""
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af",
                            f"loudnorm={target}:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True)
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
        limiter = "alimiter=limit=0.79:attack=1:release=60:level=false"
        if not m:
            return f"loudnorm={target},{limiter}"
        j = json.loads(m.group(0))
        if "inf" in str(j.get("input_i")):  # silent track (music added later in the app): leave it alone
            return "anull"
        return (f"loudnorm={target}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
                f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:"
                f"offset={j['target_offset']}:linear=true,{limiter}")

    def loudness_target(self):
        """EBU R128 target: -14 LUFS for a finished reel; lower (plan "loudness") for an SFX-only
        track that will sit under a song added in the app."""
        return f"I={float(self.plan.get('loudness', -14)):g}:TP=-1.5:LRA=11"

    def counter_events(self):
        """One continuous rep counter across cuts: each number stays on screen until the next rep."""
        if not self.counter_marks:
            return
        cfg = self.plan.get("counter", {})
        marks = sorted(self.counter_marks, key=lambda m: m[0])
        start = int(cfg.get("start", 1))
        end = float(cfg.get("until", max(s["_t1"] for s in self.plan["segments"] if "counter" in s)))
        for i, (t, c) in enumerate(marks):
            last = i == len(marks) - 1
            style = cfg.get("final_style", "counter") if last else c.get("style", cfg.get("style", "counter"))
            text = f"{cfg.get('prefix', '')}{start + i}{cfg.get('final_suffix' if last else 'suffix', '')}"
            self.events.append(dict(t0=t, t1=marks[i + 1][0] if not last else end, style=style, text=text,
                                    anim="pop", pos=cfg.get("final_pos") if last else cfg.get("pos")))

    # ---- go
    def run(self):
        segs = self.plan["segments"]
        est = sum(float(s.get("dur", 0.5 * s.get("beats", 2))) for s in segs) * 1.5 + 5
        self.build_beats(est)
        self.layout()
        log(f"timeline: {len(segs)} cuts, {self.total:.2f}s at {self.bpm:.1f} BPM "
            f"({'preview' if self.preview else 'final'} {self.W}x{self.H}@{self.fps:g})")
        for s in segs:
            self.clip_info(s["clip"])
        for tx in self.plan.get("texts", []):
            self.events.append(dict(t0=float(tx["t"]), t1=float(tx["t"]) + float(tx.get("dur", 1.5)),
                                    style=tx.get("style", "hook"), text=tx["text"], anim=tx.get("anim", "pop"),
                                    pos=tx.get("pos")))
        # pass 1: video frames -> lossless-ish intermediate (text/grade are added in pass 2)
        tmp = self.work / "video.mp4"
        enc = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.W}x{self.H}",
             "-r", f"{self.fps:g}", "-i", "-", "-c:v", "libx264", "-preset", "veryfast" if self.preview else "medium",
             "-crf", "12", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
        frames = 0

        def write(img):
            nonlocal frames
            enc.stdin.write(np.ascontiguousarray(img).tobytes())
            frames += 1

        for s in segs:
            f0, f1 = int(round(s["_t0"] * self.fps)), int(round(s["_t1"] * self.fps))
            before = frames
            self.render_segment(s, f0, f1, write)
            while frames < f1 and frames > before:  # pad if a clip ran short
                write(np.zeros((self.H, self.W, 3), np.uint8))
        enc.stdin.close()
        enc.wait()
        self.build_audio()
        self.counter_events()
        log(f"rep counter: {len(self.counter_marks)} reps")
        ass = self.work / "text.ass"
        write_ass(self.events, ass)
        grade = GRADES[self.plan.get("grade", "punchy")]
        fonts = ROOT / "fonts"
        vf = ",".join(x for x in [grade, f"subtitles={ass}:fontsdir={fonts}", "format=yuv420p"] if x)
        suffix = "_preview" if self.preview else ""
        final = self.out_dir / f"{self.name}{suffix}.mp4"
        common = ["-c:v", "libx264", "-preset", "veryfast" if self.preview else "slow", "-crf",
                  "23" if self.preview else "17", "-profile:v", "high", "-level", "4.2", "-maxrate", "16M",
                  "-bufsize", "32M", "-g", str(int(self.fps * 2)), "-r", f"{self.fps:g}",
                  "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(self.work / "mix.wav"),
                        "-vf", vf, "-af", self.loudnorm_filter(self.work / "mix.wav", self.loudness_target()),
                        "-map", "0:v", "-map", "1:a",
                        *common, "-shortest", str(final)], check=True)
        log(f"\nreel  -> {final}")
        if self.plan.get("export_no_music", True) and not self.preview:
            nm = self.out_dir / f"{self.name}_no_music.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(final), "-i", str(self.work / "sfx_only.wav"),
                            "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                            "-ar", "48000", "-af", "volume=0.8", "-shortest", "-movflags", "+faststart", str(nm)],
                           check=True)
            log(f"no-music version (add trending audio in the IG app) -> {nm}")
        self.qc(final)

    def qc(self, final):
        """Cover frame, preview sheet and Instagram safe-zone check, for a quick look."""
        cov_t = float(self.plan.get("cover_t", min(0.6, self.total / 2)))
        cover = self.out_dir / f"{self.name}_cover.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{cov_t:.2f}", "-i", str(final), "-frames:v", "1",
                        "-q:v", "2", str(cover)], check=True)
        times = np.linspace(0.05, self.total - 0.05, min(24, max(4, int(self.total / 0.75))))
        tiles = []
        for t in times:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(final), "-frames:v", "1",
                                  "-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                 capture_output=True).stdout
            if len(raw) == 270 * 480 * 3:
                im = np.frombuffer(raw, np.uint8).reshape(480, 270, 3).copy()
                for x0, y0, x1, y1 in SAFE_BOXES:
                    sx = 270 / 1080
                    ov = im.copy()
                    cv2.rectangle(ov, (int(x0 * sx), int(y0 * sx)), (int(x1 * sx), int(y1 * sx)), (255, 0, 0), -1)
                    im = cv2.addWeighted(ov, 0.18, im, 0.82, 0)
                cv2.putText(im, f"{t:.1f}s", (6, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 0), 1, cv2.LINE_AA)
                tiles.append(im)
        cols = 8
        while len(tiles) % cols:
            tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
        sheet = self.work / "preview_sheet.jpg"
        cv2.imwrite(str(sheet), cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
        log(f"cover -> {cover}\npreview sheet (red = Instagram UI zones) -> {sheet}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("--preview", action="store_true", help="half resolution, fast encode")
    a = ap.parse_args()
    p = Path(a.plan).resolve()
    Renderer(json.loads(p.read_text()), p, a.preview).run()


if __name__ == "__main__":
    main()
