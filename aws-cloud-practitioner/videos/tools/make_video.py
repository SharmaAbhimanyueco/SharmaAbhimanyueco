"""Turn a JSON lesson script into a narrated, captioned MP4 study video.

Free and offline: Kokoro TTS (voice) + Chromium/Playwright (slides) + ffmpeg (video).

Usage:
    python3 make_video.py SPEC.json OUT.mp4            # full render
    python3 make_video.py SPEC.json --check OUTDIR     # slides only (no audio), reports overflow

Spec format: see README.md next to this file.
"""
import hashlib
import html
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

W, H, FPS, SR = 1920, 1080, 30, 24000
LEAD, TAIL, XFADE = 0.25, 0.55, 0.35
TTS_MODEL = os.environ.get("KOKORO_MODEL", "/opt/tts/kokoro-v1.0.onnx")
TTS_VOICES = os.environ.get("KOKORO_VOICES", "/opt/tts/voices-v1.0.bin")
CACHE = Path(os.environ.get("VIDEO_CACHE", "/opt/tts/cache"))

# Spoken forms for acronyms (applied to narration only, never to the screen).
PRON = {
    "AWS": "A W S", "EC2": "E C 2", "S3": "S 3", "IaaS": "eye-ass", "PaaS": "pass",
    "SaaS": "sass", "CapEx": "cap-ex", "OpEx": "op-ex", "DNS": "D N S", "VPN": "V P N",
    "CDN": "C D N", "MFA": "M F A", "API": "A P I", "APIs": "A P Is", "VM": "V M",
    "VMs": "V Ms", "OS": "O S", "IT": "I T", "AZ": "A Z", "AZs": "A Zs", "TCO": "T C O",
    "CAF": "caff", "RDS": "R D S", "SQL": "sequel", "NoSQL": "no-sequel", "DDoS": "D-doss",
    "IaC": "I A C", "ML": "M L", "AI": "A I", "IP": "I P", "HTTPS": "H T T P S",
    "BYOL": "B Y O L", "DMS": "D M S", "SCT": "S C T", "VMware": "V M ware",
    "CLF-C02": "C L F C zero two", "TB": "terabytes", "CI/CD": "C I C D",
    "IAM": "I am", "Q&A": "Q and A", "e.g.": "for example", "vs": "versus",
}


def spoken(text):
    t = text
    for k in sorted(PRON, key=len, reverse=True):
        t = re.sub(r"(?<![\w-])" + re.escape(k) + r"(?![\w-])", PRON[k], t)
    return t.replace("**", "")


def md(text):
    """Tiny markup: **bold** -> highlighted, `x` -> code chip."""
    t = html.escape(str(text))
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    return t


# ---------------------------------------------------------------- slides ----
CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1920px;height:1080px;overflow:hidden}
body{font-family:Inter,'Noto Color Emoji',sans-serif;color:#eef2f7;
 background:radial-gradient(1200px 700px at 85% -10%,#1d3a63 0%,transparent 60%),
 radial-gradient(900px 600px at -10% 110%,#3a2a12 0%,transparent 55%),#0d1626}
#top{position:absolute;left:80px;right:80px;top:44px;display:flex;justify-content:space-between;
 font-size:26px;letter-spacing:.14em;text-transform:uppercase;color:#93a4bd;font-weight:600}
#top .k{color:#ffb347}
#bar{position:absolute;left:0;bottom:0;height:10px;background:#ff9900;opacity:.9}
#barbg{position:absolute;left:0;right:0;bottom:0;height:10px;background:#1c2a40}
#content{position:absolute;left:110px;right:110px;top:120px;bottom:70px;display:flex;
 flex-direction:column;justify-content:center}
h1{font-size:76px;line-height:1.08;font-weight:800;letter-spacing:-.01em;margin-bottom:34px}
h1 .em{margin-right:22px}
strong{color:#ffb347;font-weight:800}
code{font-family:'DejaVu Sans Mono',monospace;background:#1e2d45;padding:2px 12px;border-radius:8px;
 font-size:.9em;color:#7ee0d0}
.hid{visibility:hidden}
.dim{opacity:.55}
.new{outline:4px solid #ff9900;box-shadow:0 0 40px rgba(255,153,0,.35)}
.card{background:#16233a;border:2px solid #24385a;border-radius:26px}
/* title */
.title{align-items:flex-start}
.title .big{font-size:150px;margin-bottom:10px}
.title .kick{font-size:34px;color:#ffb347;font-weight:700;letter-spacing:.12em;text-transform:uppercase;margin-bottom:18px}
.title h1{font-size:104px;margin-bottom:26px}
.title .sub{font-size:44px;color:#b9c6d8;max-width:1500px;line-height:1.3}
/* points */
.pts{display:grid;gap:24px}
.pts.cols2{grid-template-columns:1fr 1fr}
.pt{display:flex;align-items:center;gap:30px;padding:24px 34px}
.pt .ic{font-size:66px;flex:none;width:90px;text-align:center}
.pt .lb{font-size:42px;font-weight:800;color:#fff}
.pt .tx{font-size:36px;color:#c4d0e0;line-height:1.3;margin-top:4px}
/* versus */
.vs{display:grid;grid-template-columns:1fr 110px 1fr;align-items:stretch;gap:0}
.vs .side{padding:46px 44px;text-align:center;display:flex;flex-direction:column;align-items:center;justify-content:center}
.vs .side .ic{font-size:130px;margin-bottom:16px}
.vs .side .lb{font-size:54px;font-weight:800;margin-bottom:14px}
.vs .side .tx{font-size:38px;color:#c4d0e0;line-height:1.3}
.vs .mid{display:flex;align-items:center;justify-content:center;font-size:44px;font-weight:900;color:#ff9900}
.take{margin-top:36px;font-size:44px;text-align:center;padding:26px 40px;line-height:1.3}
/* key idea */
.key{text-align:center;align-items:center}
.key .ic{font-size:170px;margin-bottom:24px}
.key .st{font-size:76px;font-weight:800;line-height:1.15;max-width:1600px}
.key .sb{font-size:42px;color:#b9c6d8;margin-top:30px;max-width:1500px;line-height:1.3}
/* table */
table{border-collapse:separate;border-spacing:0 14px;width:100%;font-size:38px}
th{text-align:left;color:#93a4bd;font-size:30px;letter-spacing:.08em;text-transform:uppercase;padding:0 28px}
td{background:#16233a;padding:22px 28px;line-height:1.25;color:#d7e0ec}
td:first-child{border-radius:20px 0 0 20px;font-weight:800;color:#fff}
td:last-child{border-radius:0 20px 20px 0}
tr.new td{background:#22344f;box-shadow:inset 0 0 0 3px #ff9900}
/* mnemonic */
.mn{display:flex;gap:22px;justify-content:center;flex-wrap:wrap}
.mn .l{width:250px;padding:30px 16px;text-align:center}
.mn .l .c{font-size:120px;font-weight:900;color:#ff9900;line-height:1}
.mn .l .w{font-size:32px;margin-top:14px;line-height:1.25;color:#dfe7f2;font-weight:600}
.mnline{text-align:center;font-size:52px;margin-top:40px;font-weight:800}
/* flow */
.fl{display:flex;align-items:center;justify-content:center;gap:16px}
.fl .st{flex:1;padding:34px 22px;text-align:center;min-width:0}
.fl .st .ic{font-size:96px}
.fl .st .lb{font-size:40px;font-weight:800;margin-top:12px}
.fl .st .tx{font-size:30px;color:#c4d0e0;margin-top:10px;line-height:1.3}
.fl .ar{font-size:64px;color:#ff9900;flex:none}
/* quiz */
.qz .tag{font-size:34px;font-weight:800;letter-spacing:.12em;color:#2dd4bf;text-transform:uppercase;margin-bottom:22px}
.qz .q{font-size:62px;font-weight:800;line-height:1.2;margin-bottom:34px}
.qz .ops{display:grid;gap:18px}
.qz .op{font-size:40px;padding:20px 32px}
.qz .op.ok{background:#12402f;border-color:#2dd4bf;color:#fff}
.qz .op.no{opacity:.4}
.qz .ans{font-size:46px;padding:28px 36px;line-height:1.3;margin-top:28px;border-color:#2dd4bf;background:#0f3a33}
.qz .ex{font-size:38px;color:#c4d0e0;margin-top:20px;line-height:1.35}
.qz{padding-right:250px}
.cd{position:absolute;right:80px;top:400px;width:190px;height:190px;border-radius:50%;
 border:12px solid #2dd4bf;display:flex;align-items:center;justify-content:center;font-size:100px;font-weight:900;color:#2dd4bf}
.think{position:absolute;right:45px;top:610px;width:260px;text-align:center;font-size:30px;color:#2dd4bf;font-weight:700}
"""

FIT_JS = """
() => {
  const c = document.getElementById('content');
  let s = 1.0, warn = false;
  const over = () => c.scrollHeight > c.clientHeight + 2 || c.scrollWidth > c.clientWidth + 2;
  while (over() && s > 0.55) { s -= 0.03; c.style.zoom = s; }
  if (over()) warn = true;
  return {zoom: s, warn};
}
"""


def vis(i, show):
    if i >= show:
        return "hid"
    return "new" if i == show - 1 else ""


def render_scene(sc, st):
    t = sc["type"]
    show = st.get("show", 99)
    if t == "title":
        return (f'<div id="content" class="title"><div class="big">{sc.get("icon","")}</div>'
                f'<div class="kick">{md(sc.get("kicker",""))}</div><h1>{md(sc["title"])}</h1>'
                f'<div class="sub">{md(sc.get("subtitle",""))}</div></div>')
    head = (f'<h1><span class="em">{sc.get("icon","")}</span>{md(sc["heading"])}</h1>'
            if sc.get("heading") else "")
    if t in ("points", "recap"):
        items = sc["items"]
        cols = " cols2" if sc.get("cols", 2 if len(items) > 4 else 1) == 2 else ""
        out = []
        for i, it in enumerate(items):
            cls = vis(i, show)
            if show >= len(items) and st.get("final"):
                cls = ""
            out.append(f'<div class="pt card {cls}"><div class="ic">{it.get("icon","")}</div><div>'
                       f'<div class="lb">{md(it.get("label",""))}</div>'
                       + (f'<div class="tx">{md(it["text"])}</div>' if it.get("text") else "")
                       + "</div></div>")
        return f'<div id="content">{head}<div class="pts{cols}">{"".join(out)}</div></div>'
    if t == "versus":
        a, b = sc["left"], sc["right"]

        def side(x, c):
            return (f'<div class="side card {c}"><div class="ic">{x.get("icon","")}</div>'
                    f'<div class="lb">{md(x["label"])}</div><div class="tx">{md(x.get("text",""))}</div></div>')
        take = (f'<div class="take card {"new" if show >= 3 else "hid"}">{md(sc["takeaway"])}</div>'
                if sc.get("takeaway") else "")
        return (f'<div id="content">{head}<div class="vs">{side(a, "new" if show == 1 else "")}'
                f'<div class="mid">{md(sc.get("mid","vs"))}</div>'
                f'{side(b, "hid" if show < 2 else ("new" if show == 2 else ""))}</div>{take}</div>')
    if t == "key":
        sub = f'<div class="sb {"hid" if show < 2 and sc.get("sub_later") else ""}">{md(sc.get("sub",""))}</div>'
        return (f'<div id="content" class="key"><div class="ic">{sc.get("icon","")}</div>'
                f'<div class="st">{md(sc["statement"])}</div>{sub}</div>')
    if t == "table":
        cols = "".join(f"<th>{md(c)}</th>" for c in sc["columns"])
        rows = "".join(f'<tr class="{vis(i, show)}">' + "".join(f"<td>{md(c)}</td>" for c in r) + "</tr>"
                       for i, r in enumerate(sc["rows"]))
        return f'<div id="content">{head}<table><tr>{cols}</tr>{rows}</table></div>'
    if t == "mnemonic":
        ls = "".join(f'<div class="l card {vis(i, show)}"><div class="c">{md(x["letter"])}</div>'
                     f'<div class="w">{md(x["word"])}</div></div>' for i, x in enumerate(sc["letters"]))
        line = (f'<div class="mnline {"" if show > len(sc["letters"]) else "hid"}">{md(sc.get("phrase",""))}</div>')
        return f'<div id="content">{head}<div class="mn">{ls}</div>{line}</div>'
    if t == "flow":
        parts = []
        for i, s in enumerate(sc["steps"]):
            if i:
                parts.append(f'<div class="ar {"hid" if i >= show else ""}">➜</div>')
            parts.append(f'<div class="st card {vis(i, show)}"><div class="ic">{s.get("icon","")}</div>'
                         f'<div class="lb">{md(s["label"])}</div><div class="tx">{md(s.get("text",""))}</div></div>')
        return f'<div id="content">{head}<div class="fl">{"".join(parts)}</div></div>'
    if t == "quiz":
        phase = st["phase"]
        ans = sc.get("answer_index")
        ops = ""
        if sc.get("options"):
            o = []
            for i, x in enumerate(sc["options"]):
                c = ""
                if phase == "reveal" and ans is not None:
                    c = "ok" if (i in ans if isinstance(ans, list) else i == ans) else "no"
                o.append(f'<div class="op card {c}">{md(x)}</div>')
            ops = f'<div class="ops">{"".join(o)}</div>'
        reveal = ""
        if phase == "reveal":
            reveal = (f'<div class="ans card">✅ {md(sc["answer"])}</div>'
                      + (f'<div class="ex">{md(sc["explain"])}</div>' if sc.get("explain") else ""))
        cd = ""
        if phase == "count":
            cd = f'<div class="cd">{st["n"]}</div><div class="think">think · say it</div>'
        tag = sc.get("tag", "🧠 Pause &amp; recall")
        return (f'<div id="content" class="qz"><div class="tag">{tag}</div><div class="q">{md(sc["question"])}</div>'
                f'{ops}{reveal}</div>{cd}')
    raise ValueError(f"unknown scene type {t}")


def page(spec, sc_i, sc, st, progress):
    n = len(spec["scenes"])
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'<div id="top"><span class="k">{md(spec.get("kicker",""))}</span><span>{md(spec.get("title",""))} · {sc_i + 1}/{n}</span></div>'
            f'{render_scene(sc, st)}<div id="barbg"></div><div id="bar" style="width:{progress*100:.2f}%"></div></body></html>')


# ----------------------------------------------------------------- beats ----
def expand(spec):
    """Each beat: scene index, visual state, narration, extra pause, sound cue."""
    beats = []
    for si, sc in enumerate(spec["scenes"]):
        if sc["type"] == "quiz":
            beats.append(dict(si=si, st={"phase": "ask"}, say=sc["say"], sfx="chime"))
            for n in range(int(sc.get("pause", 6)), 0, -1):
                beats.append(dict(si=si, st={"phase": "count", "n": n}, say="", fixed=1.0, sfx="tick"))
            beats.append(dict(si=si, st={"phase": "reveal"}, say=sc["say_answer"], sfx="reveal"))
            continue
        bl = sc.get("beats") or [{"say": sc.get("say", "")}]
        nitems = len(sc.get("items") or sc.get("rows") or sc.get("letters") or sc.get("steps") or [])
        for bi, b in enumerate(bl):
            show = b.get("show", min(bi + 1, nitems) if nitems else 99)
            st = {"show": show, "final": b.get("final", False)}
            beats.append(dict(si=si, st=st, say=b.get("say", ""), pause=float(b.get("pause", 0)),
                              sfx=None))
    return beats


# ------------------------------------------------------------------ audio ----
_k = None


def tts(text, voice, speed):
    CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"{voice}|{speed}|{text}".encode()).hexdigest()
    f = CACHE / f"{key}.npy"
    if f.exists():
        return np.load(f)
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(TTS_MODEL, TTS_VOICES)
    s, sr = _k.create(text, voice=voice, speed=speed, lang="en-us")
    assert sr == SR
    s = s.astype(np.float32)
    np.save(f, s)
    return s


def tone(freqs, dur, vol, decay=6.0):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    w = sum(np.sin(2 * np.pi * f * t) for f in freqs) / len(freqs)
    env = np.exp(-decay * t) * np.minimum(1, t * 200)
    return (w * env * vol).astype(np.float32)


SFX = {
    "chime": lambda: np.concatenate([tone([880, 1320], .18, .16), tone([1175, 1760], .5, .14)]),
    "tick": lambda: tone([1900], .05, .05, 40),
    "reveal": lambda: np.concatenate([tone([660, 990], .14, .14), tone([880, 1320], .14, .14),
                                      tone([1320, 1980], .6, .13)]),
}


def snap(x):
    return round(x * FPS) / FPS


# ------------------------------------------------------------------ build ----
def render_pngs(spec, beats, outdir):
    from playwright.sync_api import sync_playwright
    outdir.mkdir(parents=True, exist_ok=True)
    warns = []
    total = len(beats)
    with sync_playwright() as p:
        exe = os.environ.get("CHROME", "/opt/pw-browsers/chromium")
        b = p.chromium.launch(executable_path=exe if Path(exe).is_file() else None)
        pg = b.new_page(viewport={"width": W, "height": H})
        for i, bt in enumerate(beats):
            sc = spec["scenes"][bt["si"]]
            pg.set_content(page(spec, bt["si"], sc, bt["st"], (i + 1) / total))
            r = pg.evaluate(FIT_JS)
            if r["warn"] or r["zoom"] < 0.8:
                warns.append(f"scene {bt['si'] + 1} ({sc['type']}): zoom {r['zoom']:.2f}"
                             + (" STILL OVERFLOWS" if r["warn"] else ""))
            pg.screenshot(path=str(outdir / f"b{i:04d}.png"))
        b.close()
    return sorted(set(warns))


def ff(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args], check=True)


def clip(prev, cur, dur, out):
    ff("-loop", "1", "-t", f"{dur:.4f}", "-i", str(prev), "-loop", "1", "-t", f"{dur:.4f}", "-i", str(cur),
       "-filter_complex", f"[0][1]xfade=transition=fade:duration={XFADE}:offset=0,fps={FPS},format=yuv420p",
       "-frames:v", str(round(dur * FPS)), "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage",
       "-crf", "20", "-r", str(FPS), str(out))


def srt_time(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def build(spec_path, out_mp4):
    spec = json.loads(Path(spec_path).read_text())
    voice, speed = spec.get("voice", "af_heart"), float(spec.get("speed", 1.0))
    beats = expand(spec)
    work = Path(os.environ.get("VIDEO_WORK", "/opt/tts/work")) / Path(spec_path).stem
    work.mkdir(parents=True, exist_ok=True)
    print(f"{len(beats)} beats; rendering slides…", flush=True)
    warns = render_pngs(spec, beats, work)
    for w in warns:
        print("  layout:", w)

    print("narration…", flush=True)
    audio, subs, t = [], [], 0.0
    for bt in beats:
        voice_seg = tts(spoken(bt["say"]), voice, speed) if bt["say"].strip() else np.zeros(0, np.float32)
        if bt.get("fixed"):
            dur = bt["fixed"]
        else:
            dur = LEAD + len(voice_seg) / SR + TAIL + bt.get("pause", 0)
        dur = max(snap(dur), 1.0)
        seg = np.zeros(int(round(dur * SR)), np.float32)
        if bt.get("sfx"):
            s = SFX[bt["sfx"]]()[: len(seg)]
            seg[: len(s)] += s
        if len(voice_seg):
            st = int(LEAD * SR)
            seg[st: st + len(voice_seg)] += voice_seg[: len(seg) - st]
            # captions: split long narration into sentence chunks, timed by length
            parts = [p for p in re.split(r"(?<=[.!?])\s+", bt["say"].replace("**", "")) if p]
            tot = sum(len(p) for p in parts) or 1
            ct = t + LEAD
            for p in parts:
                d = len(voice_seg) / SR * len(p) / tot
                subs.append((ct, ct + d, p))
                ct += d
        bt["dur"] = dur
        audio.append(seg)
        t += dur
    wav = work / "audio.wav"
    import soundfile as sf
    sf.write(wav, np.clip(np.concatenate(audio), -1, 1), SR)

    print(f"video clips ({t / 60:.1f} min)…", flush=True)
    black = work / "black.png"
    if not black.exists():
        ff("-f", "lavfi", "-i", f"color=c=0x0d1626:s={W}x{H}", "-frames:v", "1", str(black))
    jobs = []
    for i, bt in enumerate(beats):
        prev = black if i == 0 else work / f"b{i - 1:04d}.png"
        jobs.append((prev, work / f"b{i:04d}.png", bt["dur"], work / f"c{i:04d}.mp4"))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda j: clip(*j), jobs))
    (work / "list.txt").write_text("".join(f"file '{j[3]}'\n" for j in jobs))
    srt = work / "subs.srt"
    srt.write_text("".join(f"{i + 1}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n"
                           for i, (a, b, txt) in enumerate(subs)))
    out_mp4 = Path(out_mp4)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    ff("-f", "concat", "-safe", "0", "-i", str(work / "list.txt"), "-i", str(wav), "-i", str(srt),
       "-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
       "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
       "-metadata", f"title={spec.get('title', '')}", "-movflags", "+faststart", "-shortest", str(out_mp4))
    out_mp4.with_suffix(".srt").write_text(srt.read_text())
    print(f"done: {out_mp4} ({t / 60:.1f} min, {out_mp4.stat().st_size / 1e6:.1f} MB)")
    return warns


def check(spec_path, outdir):
    spec = json.loads(Path(spec_path).read_text())
    beats = expand(spec)
    words = sum(len(b["say"].split()) for b in beats)
    est = words / (150 * float(spec.get("speed", 1.0))) + sum(
        b.get("fixed", 0) + b.get("pause", 0) + LEAD + TAIL for b in beats) / 60
    warns = render_pngs(spec, beats, Path(outdir))
    print(f"{len(beats)} beats · {words} narration words · ~{est:.1f} min estimated")
    print("layout warnings:" if warns else "layout OK (no overflow)")
    for w in warns:
        print("  ", w)
    print(f"slides in {outdir} (b0000.png …)")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[2] == "--check":
        check(sys.argv[1], sys.argv[3])
    elif len(sys.argv) == 3:
        build(sys.argv[1], sys.argv[2])
    else:
        sys.exit(__doc__)
