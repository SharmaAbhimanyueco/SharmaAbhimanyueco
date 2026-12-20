#!/usr/bin/env python3
"""Royalty-free sound, generated from scratch with numpy/scipy (nothing to license or credit).

* SFX: whoosh (for cuts/whips), impact (808 boom for the drop), riser (build-up), tick (rep counter)
* guide_beat(): a phonk-style beat (808 cowbell melody, distorted 808 bass, kick/clap/hats) with an
  intro and a drop. It is a placeholder so the edit has a beat to cut to; for reach, add the
  trending sound in the Instagram app instead (see README).

  python3 scripts/audio_fx.py --bpm 140 --seconds 20 --out work/guide_beat.wav   # preview the beat
"""
import argparse

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
_rng = np.random.default_rng(7)


def _t(dur):
    return np.arange(int(dur * SR)) / SR


def _filt(x, kind, f, order=2):
    nyq = SR / 2 - 100
    f = [min(max(v, 20), nyq) for v in np.atleast_1d(f)]
    sos = butter(order, f if len(f) > 1 else f[0], btype=kind, fs=SR, output="sos")
    return sosfilt(sos, x)


def _norm(x, peak=0.9):
    m = np.max(np.abs(x)) + 1e-9
    return x * (peak / m)


def _stereo(x, pan=0.0):
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    return np.stack([x * l * 1.41, x * r * 1.41], 1)


# ---------------------------------------------------------------- SFX
def whoosh(dur=0.5, peak_at=0.7):
    """Swept noise; loudest at peak_at*dur (place that point on the cut)."""
    n = int(dur * SR)
    noise = _rng.standard_normal(n + 1024)
    out = np.zeros(n)
    blocks = 32
    edges = np.linspace(0, n, blocks + 1).astype(int)
    for k in range(blocks):
        a, b = edges[k], edges[k + 1]
        u = (a + b) / 2 / n
        fc = 350 + 5200 * (u / peak_at if u < peak_at else 1 - 0.7 * (u - peak_at) / (1 - peak_at))
        seg = _filt(noise[a: b + 1024], "bandpass", [fc / 1.8, fc * 1.8])[1024:]
        out[a:b] = seg[: b - a]
    u = np.arange(n) / n
    env = np.where(u < peak_at, (u / peak_at) ** 2.2, np.exp(-(u - peak_at) / (1 - peak_at) * 4))
    x = _norm(out * env, 0.8)
    pan = np.interp(u, [0, 1], [-0.6, 0.6])
    return np.stack([x * np.cos((pan + 1) * np.pi / 4) * 1.41, x * np.sin((pan + 1) * np.pi / 4) * 1.41], 1)


def impact(dur=1.2):
    """Deep 808-style boom with a transient click: lands on the drop / first big move."""
    t = _t(dur)
    f = 38 + 120 * np.exp(-t * 16)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    thump = _filt(_rng.standard_normal(len(t)), "lowpass", 300) * np.exp(-t * 22) * 2.5
    click = _filt(_rng.standard_normal(len(t)), "highpass", 2500) * np.exp(-t * 120) * 0.6
    x = np.tanh(2.2 * (body + thump)) + click
    return _stereo(_norm(x, 0.95))


def riser(dur=1.5):
    """Noise + tone rising into the cut; ends exactly at dur."""
    t = _t(dur)
    u = t / dur
    noise = _rng.standard_normal(len(t))
    out = np.zeros(len(t))
    blocks = 30
    edges = np.linspace(0, len(t), blocks + 1).astype(int)
    for k in range(blocks):
        a, b = edges[k], edges[k + 1]
        fc = 300 * (20 ** ((a + b) / 2 / len(t)))
        out[a:b] = _filt(noise[max(0, a - 1024): b], "bandpass", [fc / 1.5, fc * 1.5])[-(b - a):]
    tone = np.sin(2 * np.pi * np.cumsum(180 * (8 ** u)) / SR) * 0.35
    x = (out + tone) * u ** 2.5
    return _stereo(_norm(x, 0.7))


def tick():
    t = _t(0.07)
    x = (np.sin(2 * np.pi * 1900 * t) + 0.5 * np.sin(2 * np.pi * 3800 * t)) * np.exp(-t * 70)
    return _stereo(_norm(x, 0.6))


def unlock():
    """Bright 'level up' arpeggio (C6-E6-G6-C7) for a SKILL UNLOCKED moment."""
    out = np.zeros(int(1.0 * SR))
    for k, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0)):
        t = _t(0.7)
        x = (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 6) * (0.8 + 0.1 * k)
        i = int(k * 0.065 * SR)
        out[i:i + len(x)] += x[: len(out) - i]
    out += _filt(_rng.standard_normal(len(out)), "highpass", 6000) * np.exp(-np.arange(len(out)) / SR * 5) * 0.08
    return _stereo(_norm(out, 0.7))


def punch(dur=0.32):
    """Heavy-bag hit: a low leather thump plus a short slap/snap on top."""
    t = _t(dur)
    f = 62 + 95 * np.exp(-t * 45)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18)
    thud = _filt(_rng.standard_normal(len(t)), "lowpass", 420) * np.exp(-t * 38) * 1.6
    slap = _filt(_rng.standard_normal(len(t)), "bandpass", [900, 4200]) * np.exp(-t * 95) * 0.9
    snap = _filt(_rng.standard_normal(len(t)), "highpass", 5000) * np.exp(-t * 260) * 0.35
    x = np.tanh(1.8 * (body + thud)) + slap + snap
    return _stereo(_norm(x, 0.95))


def boom(dur=1.4):
    """Slow-motion impact: deep sub drop, a soft thud and a long tail, for hits played back slowly."""
    t = _t(dur)
    f = 34 + 70 * np.exp(-t * 9)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.4)
    thud = _filt(_rng.standard_normal(len(t)), "lowpass", 260) * np.exp(-t * 14) * 1.8
    air = _filt(_rng.standard_normal(len(t)), "bandpass", [300, 1600]) * np.exp(-t * 6) * 0.18
    x = np.tanh(2.0 * (sub + thud)) + air
    return _stereo(_norm(x, 0.95))


SFX = {"whoosh": whoosh, "impact": impact, "riser": riser, "tick": tick, "unlock": unlock,
       "punch": punch, "boom": boom}


# ---------------------------------------------------------------- guide beat
def _kick():
    t = _t(0.45)
    f = 45 + 140 * np.exp(-t * 32)
    return np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7))


def _clap():
    t = _t(0.3)
    n = _rng.standard_normal(len(t))
    env = sum(np.where(t >= d, np.exp(-(t - d) * 260), 0) for d in (0, 0.011, 0.022)) + np.exp(-t * 16) * 0.5
    return _filt(n * env, "bandpass", [900, 4200]) * 1.6


def _hat(open_=False):
    t = _t(0.35 if open_ else 0.09)
    return _filt(_rng.standard_normal(len(t)), "highpass", 7500, 4) * np.exp(-t * (14 if open_ else 75)) * 0.55


def _cowbell(semi, dur):
    t = _t(dur)
    k = 2 ** (semi / 12)
    sq = np.sign(np.sin(2 * np.pi * 540 * k * t)) + np.sign(np.sin(2 * np.pi * 800 * k * t))
    env = 0.65 * np.exp(-t * 38) + 0.35 * np.exp(-t * 7)
    return _filt(sq * env, "bandpass", [450 * k, 2600 * k]) * 0.55


def _bass808(freq, dur):
    t = _t(dur)
    f = freq * (1 + 0.6 * np.exp(-t * 30))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, np.exp(-(t - 0.05) * 1.6))
    x *= np.clip((dur - t) / 0.03, 0, 1)
    return _filt(np.tanh(3.5 * x), "lowpass", 1800) * 0.75


def guide_beat(bpm=140, seconds=20, intro_bars=1, root_hz=46.25):
    """Phonk-style loop. Returns (stereo float32 audio, beat_times, drop_time)."""
    step = 60 / bpm / 4
    bar = 16 * step
    bars = int(np.ceil(seconds / bar)) + 1
    n = int((bars * bar + 1.5) * SR)
    drums, bass, bell = np.zeros(n), np.zeros(n), np.zeros(n)

    def put(buf, x, t):
        i = int(t * SR)
        if i < n:
            m = min(len(x), n - i)
            buf[i:i + m] += x[:m]

    mel_a = [0, None, 0, None, 3, None, 0, None, 7, None, 5, None, 3, None, 2, None]
    mel_b = [0, None, 0, None, 3, None, 5, None, 7, None, 8, None, 7, None, 5, 3]
    roots = [0, 0, -2, -4]
    K, H, OH = _kick(), _hat(), _hat(True)
    C = _clap()
    for b in range(bars):
        t0 = b * bar
        mel = mel_a if b % 2 == 0 else mel_b
        for s, semi in enumerate(mel):
            if semi is not None:
                put(bell, _cowbell(semi, step * 1.8), t0 + s * step)
        if b < intro_bars:
            for s in range(0, 16, 4):
                put(drums, H * 0.6, t0 + s * step)
            continue
        kicks = sorted([0, 8] + ([6, 14] if b % 2 else [10]))
        for k_i, s in enumerate(kicks):
            put(drums, K, t0 + s * step)
            nxt = kicks[k_i + 1] if k_i + 1 < len(kicks) else 16
            put(bass, _bass808(root_hz * 2 ** (roots[b % 4] / 12), (nxt - s) * step), t0 + s * step)
        for s in (4, 12):
            put(drums, C, t0 + s * step)
        roll = b % 4 == 3
        for s in range(16):
            if s % 2 == 0 or (roll and s >= 12):
                put(drums, H * (0.9 if s % 4 == 2 else 0.6), t0 + s * step)
        if b % 2:
            put(drums, OH * 0.5, t0 + 14 * step)
    drop = intro_bars * bar
    # muffle the intro bell, then open it up on the drop
    di = int(drop * SR)
    bell[:di] = _filt(bell[:di], "lowpass", 900)
    left = drums * 0.9 + bass + bell
    right = drums * 0.9 + bass + np.concatenate([np.zeros(int(0.012 * SR)), bell])[:n]
    mix = np.stack([left, right], 1)
    mix = _filt(mix.T, "highpass", 28).T
    mix = np.tanh(1.3 * mix)
    mix = _norm(mix, 0.89)[: int(seconds * SR)]
    beats = np.arange(0, seconds + 1e-6, 60 / bpm)
    return mix.astype(np.float32), beats, drop


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bpm", type=float, default=140)
    ap.add_argument("--seconds", type=float, default=20)
    ap.add_argument("--intro-bars", type=int, default=1)
    ap.add_argument("--out", default="work/guide_beat.wav")
    a = ap.parse_args()
    audio, beats, drop = guide_beat(a.bpm, a.seconds, a.intro_bars)
    wavfile.write(a.out, SR, audio)
    print(f"wrote {a.out}: {a.seconds}s @ {a.bpm} BPM, drop at {drop:.2f}s")
