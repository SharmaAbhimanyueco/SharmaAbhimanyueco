#!/usr/bin/env python3
"""Animated SVG assets for the GitHub profile README.

SVGs shown through <img> cannot load fonts or run scripts, so all text is turned into
outlines here (HarfBuzz shaping, fontTools glyphs). Each glyph is defined once per file
and placed with <use>. Motion is CSS (plus a little SMIL), and it stops for viewers who
ask for reduced motion.

    pip install uharfbuzz fonttools
    python3 scripts/make_assets.py assets

Fonts: Inter, Inter Display and JetBrains Mono (Ubuntu: fonts-inter, fonts-jetbrains-mono).
Set INTER_DIR and JETBRAINS_DIR if they live somewhere else.
"""
import itertools
import math
import os
import random
import re
import sys

import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets'
INTER = os.environ.get('INTER_DIR', '/usr/share/fonts/opentype/inter/')
JB = os.environ.get('JETBRAINS_DIR', '/usr/share/fonts/truetype/jetbrains-mono/')


# ----------------------------------------------------------------------------- text

def num(v, nd=1):
    s = f'{v:.{nd}f}'
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def join_nums(vals):
    out = ''
    for v in vals:
        t = str(v)
        if out and not t.startswith('-'):
            out += ' '
        out += t
    return out


class RelPen(BasePen):
    """Glyph outline as a compact relative SVG path, in font units."""

    def __init__(self, gs):
        super().__init__(gs)
        self.p, self.c, self.s, self.last = [], (0, 0), (0, 0), ''

    def _emit(self, cmd, vals):
        body = join_nums(vals)
        if cmd == self.last and cmd != 'm':
            self.p.append(body if body.startswith('-') else ' ' + body)
        else:
            self.p.append(cmd + body)
        self.last = cmd

    def _moveTo(self, pt):
        x, y = round(pt[0]), round(pt[1])
        self._emit('m', [x - self.c[0], y - self.c[1]])
        self.c = self.s = (x, y)

    def _lineTo(self, pt):
        x, y = round(pt[0]), round(pt[1])
        dx, dy = x - self.c[0], y - self.c[1]
        if dy == 0:
            self._emit('h', [dx])
        elif dx == 0:
            self._emit('v', [dy])
        else:
            self._emit('l', [dx, dy])
        self.c = (x, y)

    def _curveToOne(self, p1, p2, p3):
        pts = [(round(a), round(b)) for a, b in (p1, p2, p3)]
        cx, cy = self.c
        self._emit('c', [v for x, y in pts for v in (x - cx, y - cy)])
        self.c = pts[-1]

    def _qCurveToOne(self, p1, p2):
        pts = [(round(a), round(b)) for a, b in (p1, p2)]
        cx, cy = self.c
        self._emit('q', [v for x, y in pts for v in (x - cx, y - cy)])
        self.c = pts[-1]

    def _closePath(self):
        self.p.append('z')
        self.last = 'z'
        self.c = self.s

    def _endPath(self):
        self.c = self.s

    def d(self):
        return ''.join(self.p)


class Face:
    def __init__(self, key, path):
        self.key = key
        self.tt = TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.upem = self.tt['head'].unitsPerEm
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
        self.cache = {}

    def shape(self, text, feats=None):
        key = (text, tuple(sorted((feats or {}).items())))
        if key not in self.cache:
            buf = hb.Buffer()
            buf.add_str(text)
            buf.guess_segment_properties()
            hb.shape(self.hb, buf, feats or {})
            self.cache[key] = [(i.codepoint, p.x_advance, p.x_offset, p.y_offset)
                               for i, p in zip(buf.glyph_infos, buf.glyph_positions)]
        return self.cache[key]

    def outline(self, gid):
        pen = RelPen(self.gs)
        self.gs[self.order[gid]].draw(pen)
        return pen.d()


F = {
    'D': Face('D', INTER + 'InterDisplay-SemiBold.otf'),
    'R': Face('R', INTER + 'Inter-Regular.otf'),
    'M': Face('M', INTER + 'Inter-Medium.otf'),
    'S': Face('S', INTER + 'Inter-SemiBold.otf'),
    'J': Face('J', JB + 'JetBrainsMono-Medium.ttf'),
}

# ----------------------------------------------------------------------------- themes

THEMES = {
    'dark': dict(
        name='dark', fg='#e6edf3', fg2='#c9d1d9', muted='#8d96a0', faint='#6e7681',
        ink='#f0f6fc', bgc='#0d1117', line_o=.13, grid_o=.075, card_top=.05, card_bot=.012,
        pill_o=.045, chip='#0d1117', chip_o=.88, hl=.22,
        teal='#2dd4bf', teal_t='#2dd4bf', amber='#fbbf24', amber_t='#fbbf24',
        violet='#a78bfa', violet_t='#b4a0fc', blue='#60a5fa', blue_t='#79b4fb',
        green='#3fb950', green_t='#56d364', coral='#fb7185', sky='#38bdf8',
        name_top='#ffffff', name_bot='#9da7b5', glow_o=.17, heat_o=.42, wave_o=.85, sheen_o=.55,
        neutral_o=.2,
    ),
    'light': dict(
        name='light', fg='#1f2328', fg2='#31373d', muted='#59636e', faint='#818b98',
        ink='#1f2328', bgc='#ffffff', line_o=.15, grid_o=.1, card_top=.008, card_bot=.03,
        pill_o=.03, chip='#ffffff', chip_o=.94, hl=0,
        teal='#0d9488', teal_t='#0f766e', amber='#f59e0b', amber_t='#b45309',
        violet='#8b5cf6', violet_t='#6d28d9', blue='#3b82f6', blue_t='#1d4ed8',
        green='#2da44e', green_t='#1a7f37', coral='#f43f5e', sky='#0ea5e9',
        name_top='#0d1117', name_bot='#475467', glow_o=.12, heat_o=.34, wave_o=.72, sheen_o=.8,
        neutral_o=.16,
    ),
}


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


class Doc:
    def __init__(self, w, h, theme, title):
        self.w, self.h, self.t, self.title = w, h, THEMES[theme], title
        self.glyphs, self.gdefs, self.defs, self.css, self.body = {}, [], [], [], []
        self.uid = 0
        self.pad = 0

    def id(self, prefix):
        self.uid += 1
        return f'{prefix}{self.uid}'

    def add(self, *parts):
        self.body.extend(parts)

    def glyph(self, face, g):
        key = (face.key, g)
        if key not in self.glyphs:
            d = face.outline(g)
            gid = f'{face.key}{g}' if d else None
            if gid:
                self.gdefs.append(f'<path id="{gid}" d="{d}"/>')
            self.glyphs[key] = gid
        return self.glyphs[key]

    def measure(self, text, face, size, track=0.0, feats=None):
        gl = face.shape(text, feats)
        adv = sum(a for _, a, _, _ in gl) + track * face.upem * max(0, len(gl) - 1)
        return adv * size / face.upem

    def text(self, text, face, size, x, y, fill=None, anchor='start', track=0.0, feats=None, attrs=''):
        gl = face.shape(text, feats)
        k = size / face.upem
        tr = track * face.upem
        pen, uses = 0.0, []
        for i, (g, a, xo, yo) in enumerate(gl):
            gid = self.glyph(face, g)
            if gid:
                uses.append((gid, pen + xo, yo))
            pen += a + (tr if i < len(gl) - 1 else 0)
        w = pen * k
        if anchor == 'middle':
            x -= w / 2
        elif anchor == 'end':
            x -= w
        f = f' fill="{fill}"' if fill else ''
        inner = ''.join(
            f'<use href="#{gid}"' + (f' x="{round(px)}"' if round(px) else '')
            + (f' y="{round(py)}"' if round(py) else '') + '/>'
            for gid, px, py in uses)
        return f'<g transform="translate({num(x, 2)} {num(y, 2)}) scale({k:.6g} {-k:.6g})"{f}{attrs}>{inner}</g>', w

    def rich(self, segs, x, y, anchor='start'):
        """segs: (text, face, size, fill[, track])"""
        widths = [self.measure(s[0], s[1], s[2], s[4] if len(s) > 4 else 0) for s in segs]
        total = sum(widths)
        if anchor == 'middle':
            x -= total / 2
        elif anchor == 'end':
            x -= total
        out = []
        for s, w in zip(segs, widths):
            svg, _ = self.text(s[0], s[1], s[2], x, y, s[3], track=s[4] if len(s) > 4 else 0)
            out.append(svg)
            x += w
        return ''.join(out), total

    def render(self):
        css = (''.join(self.css)
               + '.rm-show{display:none}'
               + '@media (prefers-reduced-motion:reduce){*{animation:none!important}'
               + '.rm-hide{display:none}.rm-show{display:inline}}')
        h = self.h + self.pad
        body = ''.join(self.body)
        if self.pad:
            body = f'<g transform="translate(0 {self.pad})">{body}</g>'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{h}" '
                f'viewBox="0 0 {self.w} {h}" role="img" aria-label="{esc(self.title)}">'
                f'<title>{esc(self.title)}</title><style>{css}</style>'
                f'<defs>{"".join(self.gdefs)}{"".join(self.defs)}</defs>{body}</svg>')


# ----------------------------------------------------------------------------- helpers

def hex_d(r, ox=0.0, oy=0.0):
    pts = [(ox + r * math.cos(math.radians(60 * i - 30)), oy + r * math.sin(math.radians(60 * i - 30)))
           for i in range(6)]
    return 'M' + 'L'.join(f'{num(x, 2)} {num(y, 2)}' for x, y in pts) + 'Z'


def cubic(p0, p1, p2, p3, t):
    u = 1 - t
    return (u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1])


def cubic_len(p0, p1, p2, p3, n=200):
    pts = [cubic(p0, p1, p2, p3, i / n) for i in range(n + 1)]
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(n))


def card(d, x, y, w, h, rx=16):
    t = d.t
    gid = d.id('cf')
    d.defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
                  f'<stop offset="0" stop-color="{t["ink"]}" stop-opacity="{t["card_top"]}"/>'
                  f'<stop offset="1" stop-color="{t["ink"]}" stop-opacity="{t["card_bot"]}"/></linearGradient>')
    s = (f'<rect x="{num(x + .75)}" y="{num(y + .75)}" width="{num(w - 1.5)}" height="{num(h - 1.5)}" rx="{rx}" '
         f'fill="url(#{gid})" stroke="{t["ink"]}" stroke-opacity="{t["line_o"]}" stroke-width="1.5"/>')
    if t['hl']:
        hid = d.id('ch')
        d.defs.append(f'<linearGradient id="{hid}" x1="0" y1="0" x2="1" y2="0">'
                      f'<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                      f'<stop offset=".5" stop-color="#fff" stop-opacity="{t["hl"]}"/>'
                      f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
        s += f'<rect x="{num(x + rx)}" y="{num(y + .2)}" width="{num(w - 2 * rx)}" height="1.4" fill="url(#{hid})"/>'
    return s


def glow(d, cx, cy, r, color, op):
    gid = d.id('gw')
    d.defs.append(f'<radialGradient id="{gid}"><stop offset="0" stop-color="{color}" stop-opacity="{op}"/>'
                  f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')
    return f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}" fill="url(#{gid})"/>'


def section_label(d, idx, label, y, w):
    t = d.t
    s1, w1 = d.text(idx, F['J'], 12.5, 0, y, t['teal_t'], track=.06)
    s2, w2 = d.text(label, F['J'], 12.5, w1 + 12, y, t['muted'], track=.16)
    xl = w1 + 12 + w2 + 18
    line = (f'<rect x="{num(xl)}" y="{num(y - 4.6)}" width="{num(w - xl)}" height="1.2" '
            f'fill="{t["ink"]}" fill-opacity="{t["line_o"]}"/>')
    return s1 + s2 + line


def save(name, theme, doc):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f'{name}-{theme}.svg')
    with open(path, 'w') as f:
        f.write(doc.render())
    return path


# ----------------------------------------------------------------------------- header

PHRASES = [
    [('slow systems ', 0), ('fast', 1), ('.', 0)],
    [('maps', 1), (' that answer real questions.', 0)],
    [('messy data ', 0), ('tell the truth', 1), ('.', 0)],
    [('AI ', 0), ('cheap', 1), (' enough to leave running.', 0)],
    [('the boring work ', 0), ('run itself', 1), ('.', 0)],
]


def header(theme):
    d = Doc(1000, 290, theme, 'Abhimanyu Sharma. Data, GIS and AI engineer, Pune, India. '
                              'Open to data and AI roles, graduating 2027.')
    t = d.t
    W, H = d.w, d.h
    rnd = random.Random(11)
    cyc = 9  # seconds, map story

    # --- lattice and the two offices -------------------------------------------------
    R = 17.0
    hw, vs = math.sqrt(3) * R, 1.5 * R
    A, B = (922.0, 70.0), (648.0, 92.0)
    mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
    px, py = -(A[1] - B[1]), A[0] - B[0]
    n = math.hypot(px, py)
    px, py = px / n, py / n
    if py < 0:
        px, py = -px, -py
    tgt = (mx + px * 135, my + py * 135)
    x0 = 448.0
    # visible ellipse of the map mask: centre (ex, ey), radii (erx, ery)
    mrx, mry, mrw, mrh = 448.0, 0.0, W - 448.0, float(H)
    ex, ey, erx, ery = mrx + .55 * mrw, mry + .5 * mrh, mrw / 2, mrh / 2
    cells = [(x0 + c * hw + (hw / 2 if r % 2 else 0), r * vs)
             for r in range(-1, int(H / vs) + 2) for c in range(-1, int((W - x0) / hw) + 2)]
    cells = [p for p in cells if ((p[0] - ex) / erx) ** 2 + ((p[1] - ey) / ery) ** 2 < 1.08]
    home = min(cells, key=lambda p: math.dist(p, tgt))

    speed = 235.0
    grid, wa, wb = [], [], []
    for (cx, cy) in cells:
        dA, dB, dh = math.dist((cx, cy), A), math.dist((cx, cy), B), math.dist((cx, cy), home)
        s = math.exp(-abs(dA - dB) / 70) * math.exp(-max(0.0, dh - 8) / 140)
        s *= 0.78 + 0.44 * rnd.random()
        fo = t['heat_o'] * min(1.0, s)
        attr = f' fill-opacity="{fo:.2f}"' if fo > .03 else ''
        grid.append(f'<use href="#hx" x="{num(cx)}" y="{num(cy)}"{attr}/>')
        for dist_, lst in ((dA, wa), (dB, wb)):
            peak = max(.1, 1 - dist_ / 470) * t['wave_o']
            if peak > .1 * t['wave_o']:
                lst.append(f'<use href="#hx" x="{num(cx)}" y="{num(cy)}" fill-opacity="{peak * .3:.2f}" '
                           f'stroke-opacity="{min(1, peak * 1.15):.2f}" style="animation-delay:{dist_ / speed:.2f}s"/>')

    d.defs.append(f'<path id="hx" d="{hex_d(R - 1.9)}"/>')
    d.defs.append(f'<path id="hh" d="{hex_d(R - 1.0)}"/>')
    d.defs.append('<radialGradient id="mg" cx=".55" cy=".5" r=".5">'
                  '<stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#fff" stop-opacity=".95"/>'
                  '<stop offset=".8" stop-color="#fff" stop-opacity=".42"/>'
                  '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')
    d.defs.append(f'<mask id="mm" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
                  f'<rect x="{num(mrx)}" y="{num(mry)}" width="{num(mrw)}" height="{num(mrh)}" fill="url(#mg)"/></mask>')

    d.add('<g mask="url(#mm)">', glow(d, home[0] - 10, home[1] - 40, 240, t['teal'], t['glow_o']),
          f'<g fill="{t["teal"]}" fill-opacity="0" stroke="{t["ink"]}" stroke-opacity="{t["grid_o"]}" '
          f'stroke-width="1">' + ''.join(grid) + '</g>',
          f'<g class="wv" fill="{t["amber"]}" stroke="{t["amber"]}" stroke-width="1.7">' + ''.join(wa) + '</g>',
          f'<g class="wv" fill="{t["violet"]}" stroke="{t["violet"]}" stroke-width="1.7">' + ''.join(wb) + '</g>',
          '</g>')
    d.css.append(f'.wv use{{opacity:0;animation:wv {cyc}s linear infinite backwards}}'
                 '@keyframes wv{0%{opacity:0}1.2%{opacity:1}5%,100%{opacity:0}}')

    # --- routes: office -> home ---------------------------------------------------------
    ra = (A, (A[0] - 6, A[1] + 78), (home[0] + 86, home[1] - 46), home)
    rb = (B, (B[0] + 26, B[1] + 92), (home[0] - 88, home[1] - 24), home)
    for i, (pts, col) in enumerate(((ra, t['amber']), (rb, t['violet']))):
        L = cubic_len(*pts)
        dpath = (f'M{num(pts[0][0])} {num(pts[0][1])}C{num(pts[1][0])} {num(pts[1][1])} '
                 f'{num(pts[2][0])} {num(pts[2][1])} {num(pts[3][0])} {num(pts[3][1])}')
        Ls = num(L)
        d.add(f'<path d="{dpath}" fill="none" stroke="{col}" stroke-width="5" stroke-opacity=".16" '
              f'stroke-linecap="round" class="rt{i}"/>',
              f'<path d="{dpath}" fill="none" stroke="{col}" stroke-width="2.2" stroke-linecap="round" '
              f'class="rt{i}"/>')
        d.css.append(f'.rt{i}{{stroke-dasharray:{Ls} {Ls};animation:rt{i} {cyc}s cubic-bezier(.6,0,.3,1) infinite}}'
                     f'@keyframes rt{i}{{0%,9%{{stroke-dashoffset:{Ls};opacity:1}}'
                     f'23%,86%{{stroke-dashoffset:0;opacity:1}}92%{{stroke-dashoffset:0;opacity:0}}'
                     f'100%{{stroke-dashoffset:{Ls};opacity:0}}}}')
        c = 8
        d.add(f'<g class="vis"><path d="{dpath}" fill="none" stroke="#fff" stroke-width="3.4" '
              f'stroke-linecap="round" class="cm{i}"/></g>')
        d.css.append(f'.cm{i}{{stroke-dasharray:{c} {num(L + 40)};stroke-dashoffset:{c};'
                     f'animation:cm{i} 3s linear infinite;animation-delay:{-0.45 * i}s}}'
                     f'@keyframes cm{i}{{0%{{stroke-dashoffset:{c}}}72%{{stroke-dashoffset:-{Ls}}}'
                     f'72.2%,100%{{stroke-dashoffset:{c}}}}}')
        # travel-time chip beside the route
        mxp, myp = cubic(*pts, 0.36)
        myp -= 6
        label = ('24 min', '25 min')[i]
        tw = d.measure(label, F['J'], 11.5, .02)
        cw, ch = tw + 30, 22
        cx = mxp + (46 if i == 0 else -46)
        x, y = cx - cw / 2, myp - ch / 2
        txt, _ = d.text(label, F['J'], 11.5, x + 21, myp + 4, t['fg2'], track=.02)
        d.add(f'<g class="chip"><rect x="{num(x)}" y="{num(y)}" width="{num(cw)}" height="{ch}" rx="11" '
              f'fill="{t["chip"]}" fill-opacity="{t["chip_o"]}" stroke="{t["ink"]}" '
              f'stroke-opacity="{t["line_o"] + .05}"/><circle cx="{num(x + 12)}" cy="{num(myp)}" r="3.3" '
              f'fill="{col}"/>{txt}</g>')
    d.css.append(f'.vis{{animation:vis {cyc}s linear infinite}}'
                 '@keyframes vis{0%,22%{opacity:0}27%,85%{opacity:1}90%,100%{opacity:0}}'
                 f'.chip{{animation:chip {cyc}s ease-out infinite}}'
                 '@keyframes chip{0%,22%{opacity:0;transform:translateY(4px)}28%,86%{opacity:1;'
                 'transform:translateY(0)}91%,100%{opacity:0;transform:translateY(0)}}')

    # --- pins ------------------------------------------------------------------------------
    for P, col in ((A, t['amber']), (B, t['violet'])):
        d.add(glow(d, P[0], P[1], 26, col, .45 if t['name'] == 'dark' else .3),
              f'<rect x="{num(P[0] - 7)}" y="{num(P[1] - 7)}" width="14" height="14" rx="4" fill="{col}" '
              f'stroke="{t["bgc"]}" stroke-width="2.4"/>')
    hx, hy = home
    d.add(f'<g transform="translate({num(hx)} {num(hy)})">'
          f'<g class="vis"><use href="#hh" class="ring" fill="none" stroke="{t["teal"]}" stroke-width="1.6"/>'
          f'<use href="#hh" class="ring r2" fill="none" stroke="{t["teal"]}" stroke-width="1.6"/></g>'
          f'<g class="home"><use href="#hh" fill="{t["teal"]}" fill-opacity=".3" stroke="{t["teal"]}" '
          f'stroke-width="2.4"/><circle r="3.6" fill="{t["fg"]}"/></g></g>')
    d.css.append('.ring{transform-origin:0 0;opacity:0;animation:ring 2.25s ease-out infinite}'
                 '.r2{animation-delay:1.125s}'
                 '@keyframes ring{0%{transform:scale(1);opacity:.75}100%{transform:scale(2.5);opacity:0}}'
                 f'.home{{transform-origin:0 0;animation:home {cyc}s cubic-bezier(.3,1.4,.5,1) infinite}}'
                 '@keyframes home{0%,20%{transform:scale(.4);opacity:0}25%,88%{transform:scale(1);opacity:1}'
                 '93%,100%{transform:scale(1);opacity:0}}')

    # --- left column -----------------------------------------------------------------------
    lx = 2.0
    d.add(f'<path d="{hex_d(6.2, lx + 6.5, 60.2)}" fill="none" stroke="{t["teal"]}" stroke-width="1.8"/>')
    s, _ = d.text('DATA, GIS & AI ENGINEER  ·  PUNE, INDIA', F['J'], 12.5, lx + 22, 64.6, t['muted'], track=.16)
    d.add(s)

    d.defs.append(f'<linearGradient id="ng" gradientUnits="userSpaceOnUse" x1="0" y1="1560" x2="0" y2="-80">'
                  f'<stop offset="0" stop-color="{t["name_top"]}"/>'
                  f'<stop offset="1" stop-color="{t["name_bot"]}"/></linearGradient>')
    name, nw = d.text('Abhimanyu Sharma', F['D'], 60, lx - 2, 136, 'url(#ng)', track=-.024)
    d.add(name)
    mask_name, _ = d.text('Abhimanyu Sharma', F['D'], 60, lx - 2, 136, '#fff', track=-.024)
    d.defs.append(f'<mask id="nm" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">{mask_name}</mask>')
    d.defs.append(f'<linearGradient id="shg" x1="0" y1="0" x2="1" y2="0">'
                  f'<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                  f'<stop offset=".5" stop-color="#fff" stop-opacity="{t["sheen_o"]}"/>'
                  f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    d.add('<g mask="url(#nm)"><path class="sh" d="M-120 70L-50 70L-100 150L-170 150Z" fill="url(#shg)"/></g>')
    d.css.append(f'.sh{{animation:sh {cyc}s cubic-bezier(.5,0,.5,1) infinite}}'
                 f'@keyframes sh{{0%,68%{{transform:translateX(0)}}84%,100%{{transform:translateX({num(nw + 220)}px)}}}}')

    ry = 188.0
    pre, pw = d.text('I make', F['R'], 23, lx, ry, t['muted'])
    d.add(pre)
    rx0 = lx + pw + d.measure(' ', F['R'], 23)
    step = 46
    items = []
    for i, ph in enumerate(PHRASES + [PHRASES[0]]):
        segs = [(txt, F['M'], 23, t['teal_t'] if acc else t['fg']) for txt, acc in ph]
        s, _ = d.rich(segs, rx0, ry + i * step)
        items.append(s)
    d.defs.append('<linearGradient id="rmg" x1="0" y1="0" x2="0" y2="1">'
                  '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".2" stop-color="#fff"/>'
                  '<stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
                  '</linearGradient>')
    d.defs.append(f'<mask id="rmk" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
                  f'<rect x="{num(rx0 - 4)}" y="{num(ry - 31)}" width="600" height="45" fill="url(#rmg)"/></mask>')
    d.add(f'<g mask="url(#rmk)"><g class="rot">{"".join(items)}</g></g>')
    kf = []
    nph = len(PHRASES)
    for i in range(nph):
        a, b = 100 * i / nph, 100 * (i + 1) / nph - 4
        kf.append(f'{num(a)}%,{num(b)}%{{transform:translateY(-{i * step}px)}}')
    kf.append(f'100%{{transform:translateY(-{nph * step}px)}}')
    d.css.append(f'.rot{{animation:rot {nph * 3}s cubic-bezier(.75,0,.25,1) infinite}}'
                 f'@keyframes rot{{{"".join(kf)}}}')

    sy = 216.0
    status = 'Open to data and AI roles  ·  graduating 2027'
    tw = d.measure(status, F['M'], 14)
    d.add(f'<rect x="{num(lx + .6)}" y="{sy}" width="{num(tw + 50)}" height="34" rx="17" fill="{t["ink"]}" '
          f'fill-opacity="{t["pill_o"]}" stroke="{t["ink"]}" stroke-opacity="{t["line_o"]}" stroke-width="1.2"/>',
          f'<g transform="translate({num(lx + 19)} {num(sy + 17)})"><circle r="9" class="pulse" '
          f'fill="{t["green"]}"/><circle r="4.2" fill="{t["green"]}"/></g>')
    s, _ = d.text(status, F['M'], 14, lx + 35, sy + 22, t['fg2'])
    d.add(s)
    d.css.append('.pulse{transform-origin:0 0;opacity:0;animation:pulse 2.4s ease-out infinite}'
                 '@keyframes pulse{0%{transform:scale(.45);opacity:.6}75%,100%{transform:scale(1.35);opacity:0}}')
    return d


# ----------------------------------------------------------------------------- impact

def impact(theme):
    d = Doc(1000, 238, theme, 'Impact. Needle: running cost down 98 percent, from 1.5 lakh rupees to 2,500 '
                              'rupees a month, and AI responses from 20 to 40 seconds down to under 1 second. '
                              'Flatitude: 2,612 areas ranked in 1.5 seconds. Mohali: built-up land up 88.5 percent '
                              'in ten years.')
    t = d.t
    d.add(section_label(d, '01', 'IMPACT', 16, 1000))
    gap, ty, th = 14.0, 38.0, 198.0
    tw = (1000 - 3 * gap) / 4
    tiles = [
        dict(prov='NEEDLE · RUNNING COST', big='−98%', cap='₹1.5 lakh → ₹2,500 a month', acc='teal', viz='collapse',
             ratio=.017),
        dict(prov='NEEDLE · RESPONSE TIME', big='<1 s', cap='down from 20–40 s per call', acc='teal',
             viz='collapse', ratio=.03),
        dict(prov='FLATITUDE · H3 GRID', big='2,612', cap='areas ranked in 1.5 s', acc='violet',
             viz='hexes'),
        dict(prov='MOHALI · LANDSAT 8', big='+88.5%', cap='built-up land in ten years', acc='green',
             viz='bars'),
    ]
    for i, tl in enumerate(tiles):
        x = i * (tw + gap)
        acc, acc_t = t[tl['acc']], t[tl['acc'] + '_t']
        d.add(card(d, x, ty, tw, th, rx=14))
        d.add(f'<circle cx="{num(x + 24)}" cy="{num(ty + 28.5)}" r="3" fill="{acc}"/>')
        s, _ = d.text(tl['prov'], F['J'], 11, x + 34, ty + 32.5, t['muted'], track=.12)
        d.add(s)
        s, _ = d.text(tl['big'], F['D'], 44, x + 19, ty + 90, t['fg'], track=-.02)
        d.add(s)
        s, cw = d.text(tl['cap'], F['R'], 13.5, x + 21, ty + 116, t['muted'])
        assert cw < tw - 36, (tl['cap'], cw)
        d.add(s)
        vy = ty + 150
        if tl['viz'] == 'collapse':
            bw = tw - 42
            d.add(f'<rect x="{num(x + 21)}" y="{num(vy)}" width="{num(bw)}" height="8" rx="4" fill="{t["ink"]}" '
                  f'fill-opacity=".07"/>')
            cls = f'cb{i}'
            d.add(f'<g transform="translate({num(x + 21)} {num(vy)})"><rect class="{cls}" width="{num(bw)}" '
                  f'height="8" rx="4"/></g>')
            r = tl['ratio']
            d.css.append(f'.{cls}{{transform-origin:0 0;fill:{acc};transform:scaleX({r});'
                         f'animation:{cls} 8s cubic-bezier(.7,0,.2,1) infinite}}'
                         f'@keyframes {cls}{{0%{{transform:scaleX(1);fill:{t["amber"]};opacity:0}}'
                         f'5%,16%{{transform:scaleX(1);fill:{t["amber"]};opacity:1}}'
                         f'34%,90%{{transform:scaleX({r});fill:{acc};opacity:1}}'
                         f'96%,100%{{transform:scaleX({r});fill:{acc};opacity:0}}}}')
            lo, hi = (('₹2,500', '₹1.5 lakh') if i == 0 else ('<1 s', '20–40 s'))
            s1, _ = d.text(lo, F['M'], 11.5, x + 21, vy + 28, acc_t)
            s2, _ = d.text(hi, F['R'], 11.5, x + 21 + bw, vy + 28, t['faint'], anchor='end')
            d.add(s1, s2)
        elif tl['viz'] == 'hexes':
            r = 7.6
            n = 15
            step = math.sqrt(3) * r + 1.2
            rnd = random.Random(3)
            d.defs.append(f'<path id="th" d="{hex_d(r)}"/>')
            for k in range(n):
                cx = x + 21 + r * .87 + k * step
                fo = .18 + .5 * rnd.random()
                d.add(f'<use href="#th" x="{num(cx)}" y="{num(vy + 6)}" fill="{acc}" fill-opacity="{fo:.2f}"/>')
                d.add(f'<use href="#th" x="{num(cx)}" y="{num(vy + 6)}" fill="{acc}" class="hs" '
                      f'style="animation-delay:{k * .07:.2f}s"/>')
            d.css.append('.hs{opacity:0;animation:hs 4s ease-out infinite backwards}'
                         '@keyframes hs{0%{opacity:0}5%{opacity:1}22%,100%{opacity:0}}')
            s, _ = d.text('32 MS WHEN CACHED', F['J'], 10, x + 21, vy + 28, t['faint'], track=.04)
            d.add(s)
        else:  # bars, built-up area by year
            vals = [(2015, 7843.5), (2020, 10033.0), (2025, 14785.8)]
            bw, bg, maxh = 42.0, 14.0, 30.0
            for k, (yr, v) in enumerate(vals):
                h = maxh * v / vals[-1][1]
                bx = x + 21 + k * (bw + bg)
                cls = f'gb{k}'
                d.add(f'<g transform="translate({num(bx)} {num(vy + 16)})"><rect class="{cls}" y="{num(-h)}" '
                      f'width="{bw}" height="{num(h)}" rx="3" fill="{acc}" fill-opacity="{.45 + .25 * k:.2f}"/></g>')
                s, _ = d.text(str(yr), F['J'], 10, bx + bw / 2, vy + 30, t['faint'], anchor='middle')
                d.add(s)
                d.css.append(f'.{cls}{{transform-origin:0 0;animation:gb 8s cubic-bezier(.3,0,.2,1) infinite;'
                             f'animation-delay:{k * .25}s;animation-fill-mode:backwards}}')
            d.css.append('@keyframes gb{0%{transform:scaleY(0)}12%,92%{transform:scaleY(1)}100%{transform:scaleY(1)}}')
    return d


# ----------------------------------------------------------------------------- experience

def experience(theme):
    d = Doc(1000, 292, theme, 'Experience. Navigate HR, software engineering intern in AI and full-stack, June to '
                              'November 2026: took Needle, an LLM recruitment platform, from prototype to production; '
                              'hybrid search ranks the whole pool so the LLM only re-ranks a short list. '
                              'Central Pollution Control Board, MLOps and full-stack intern, June to August 2025.')
    t = d.t
    d.add(section_label(d, '02', 'EXPERIENCE', 16, 1000))
    tx = 34.0
    entries = [
        dict(y=66, org='Navigate HR', role='Software engineering intern, AI and full-stack  ·  remote',
             when='JUN – NOV 2026',
             desc=['Took Needle, an LLM recruitment platform, from a Streamlit prototype to production.',
                   'The cost and speed came from design: cheap hybrid search ranks the whole pool, so the LLM '
                   'only re-ranks a short list.'],
             chips=['2 weeks to production', '3-month live pilot', 'Every release checked on an eval set',
                    '50+ bug tickets closed'],
             now=True),
        dict(y=222, org='Central Pollution Control Board', role='MLOps and full-stack intern', when='JUN – AUG 2025',
             desc=['Built a meeting-booking system on SQL and FastAPI, shipped with Docker, Kubernetes, CI/CD and '
                   'MLflow.'], chips=[], now=False),
    ]
    # timeline
    y1, y2 = entries[0]['y'] - 6, entries[1]['y'] - 6
    d.add(f'<rect x="7.4" y="{y1 + 12}" width="1.4" height="{y2 - y1 - 24}" fill="{t["ink"]}" '
          f'fill-opacity="{t["line_o"]}"/>')
    d.defs.append(f'<linearGradient id="sig" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["teal"]}" '
                  f'stop-opacity="0"/><stop offset="1" stop-color="{t["teal"]}"/></linearGradient>')
    d.add(f'<g transform="translate(6.6 {y1 + 12})"><rect class="sig" width="3" height="34" rx="1.5" '
          f'fill="url(#sig)"/></g>')
    span = y2 - y1 - 24 - 34
    d.css.append(f'.sig{{opacity:0;animation:sig 3.2s cubic-bezier(.5,0,.5,1) infinite}}'
                 f'@keyframes sig{{0%{{transform:translateY(0);opacity:0}}15%{{opacity:1}}80%{{opacity:1}}'
                 f'100%{{transform:translateY({num(span)}px);opacity:0}}}}')
    for e in entries:
        y = e['y']
        if e['now']:
            d.add(f'<g transform="translate(8 {y - 6})"><circle r="11" class="pulse" fill="{t["teal"]}"/>'
                  f'<circle r="5.5" fill="{t["teal"]}"/></g>')
        else:
            d.add(f'<circle cx="8" cy="{y - 6}" r="5" fill="{t["bgc"]}" stroke="{t["muted"]}" stroke-width="1.6"/>')
        s, _ = d.text(e['org'], F['S'], 18, tx, y, t['fg'], track=-.01)
        d.add(s)
        s, _ = d.text(e['when'], F['J'], 11.5, 1000, y - 1, t['muted'], anchor='end', track=.1)
        d.add(s)
        s, _ = d.text(e['role'], F['R'], 14.5, tx, y + 23, t['muted'])
        d.add(s)
        for k, ln in enumerate(e['desc']):
            s, w = d.text(ln, F['R'], 14.5, tx, y + 49 + k * 21, t['fg2'])
            assert w < 1000 - tx, (ln, w)
            d.add(s)
        cy = y + 64 + (len(e['desc']) - 1) * 21
        cx = tx
        for c in e['chips']:
            cw = d.measure(c, F['M'], 12.5) + 24
            d.add(f'<rect x="{num(cx)}" y="{cy}" width="{num(cw)}" height="26" rx="13" fill="{t["ink"]}" '
                  f'fill-opacity="{t["pill_o"]}" stroke="{t["ink"]}" stroke-opacity="{t["line_o"]}" '
                  f'stroke-width="1.2"/>')
            s, _ = d.text(c, F['M'], 12.5, cx + 12, cy + 17.5, t['fg2'])
            d.add(s)
            cx += cw + 8
    d.css.append('.pulse{transform-origin:0 0;opacity:0;animation:pulse 2.4s ease-out infinite}'
                 '@keyframes pulse{0%{transform:scale(.45);opacity:.6}75%,100%{transform:scale(1.35);opacity:0}}')
    return d


# ----------------------------------------------------------------------------- labels

def label_svg(theme, idx, text, title):
    d = Doc(1000, 26, theme, title)
    d.add(section_label(d, idx, text, 17, 1000))
    return d


# ----------------------------------------------------------------------------- cards

def project_card(theme, tag, acc, title, lines, stats, hint, visual, alt):
    d = Doc(520, 300, theme, alt)
    t = d.t
    color, color_t = t[acc], t[acc + '_t']
    d.add(card(d, 0, 0, 520, 300, rx=16))
    d.add(glow(d, 410, 120, 120, color, t['glow_o'] * .9))
    s, _ = d.text(tag, F['J'], 11, 26, 38, color_t, track=.14)
    d.add(s)
    s, _ = d.text(hint, F['J'], 11, 494, 38, t['muted'], anchor='end', track=.06)
    d.add(s)
    s, _ = d.text(title, F['D'], 26, 26, 76, t['fg'], track=-.015)
    d.add(s)
    question, answers = lines[0], lines[1:]
    s, w = d.text(question, F['M'], 15, 26, 107, t['fg'])
    assert w < 292, (question, w)
    d.add(s)
    for k, ln in enumerate(answers):
        s, w = d.text(ln, F['R'], 14.5, 26, 131 + k * 21, t['muted'])
        assert w < 292, (ln, w)
        d.add(s)
    d.add(f'<rect x="26" y="206" width="468" height="1.2" fill="{t["ink"]}" fill-opacity="{t["line_o"] * .7}"/>')
    colw = 468 / len(stats)
    for k, (v, lab) in enumerate(stats):
        s, _ = d.text(v, F['D'], 23, 26 + k * colw, 246, t['fg'], track=-.01)
        d.add(s)
        s, _ = d.text(lab, F['J'], 10.5, 27 + k * colw, 268, t['muted'], track=.1)
        d.add(s)
    visual(d, color)
    return d


def vis_flatitude(d, color):
    t = d.t
    R = 12.5
    hw, vs = math.sqrt(3) * R, 1.5 * R
    ox, oy = 340.0, 80.0
    cols, rows = 7, 6
    best = (3, 3)
    cells = [(r, c, ox + c * hw + (hw / 2 if r % 2 else 0), oy + r * vs) for r in range(rows) for c in range(cols)]
    pos = {(r, c): (x, y) for r, c, x, y in cells}
    bx, by = pos[best]
    rnd = random.Random(5)
    d.defs.append(f'<path id="fh" d="{hex_d(R - 1.6)}"/>')
    d.defs.append(f'<path id="fr" d="{hex_d(R + .9)}"/>')
    out = []
    for r, c, cx, cy in cells:
        dd = math.dist((cx, cy), (bx, by))
        sc = min(1.0, math.exp(-dd / 40) * (0.75 + 0.45 * rnd.random()))
        fo = 1.0 if (r, c) == best else .06 + .78 * sc ** 1.3
        out.append(f'<use href="#fh" x="{num(cx)}" y="{num(cy)}" fill="{color}" fill-opacity="{fo:.2f}" '
                   f'stroke="{t["ink"]}" stroke-opacity="{t["grid_o"]}"/>')
        out.append(f'<use href="#fh" x="{num(cx)}" y="{num(cy)}" fill="{t["fg"]}" class="fs" '
                   f'style="animation-delay:{(cx - ox) / 260:.2f}s"/>')
    d.add(''.join(out))
    d.css.append('.fs{opacity:0;animation:fs 8s linear infinite backwards}'
                 '@keyframes fs{0%{opacity:0}2%{opacity:.4}9%,100%{opacity:0}}')
    # two offices; their commutes draw in once the best cell is found
    offices = [((ox - 2, oy - 22), t['amber'], (ox + 30, by - 8)),
               ((ox + 7.55 * hw, oy + .9 * vs), t['teal'], (bx + 46, by - 30))]
    for k, ((ax, ay), col, ctrl) in enumerate(offices):
        dp = f'M{num(ax)} {num(ay)}Q{num(ctrl[0])} {num(ctrl[1])} {num(bx)} {num(by)}'
        L = cubic_len((ax, ay), (ax + 2 / 3 * (ctrl[0] - ax), ay + 2 / 3 * (ctrl[1] - ay)),
                      (bx + 2 / 3 * (ctrl[0] - bx), by + 2 / 3 * (ctrl[1] - by)), (bx, by))
        Ls = num(L)
        d.add(f'<path d="{dp}" fill="none" stroke="{t["bgc"]}" stroke-width="5" stroke-linecap="round" '
              f'stroke-opacity=".7" class="cl"/>'
              f'<path d="{dp}" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" class="cl"/>')
        d.css.append(f'.cl{{stroke-dasharray:{Ls} {Ls}}}' if k == 0 else '')
        d.add(f'<rect x="{num(ax - 6)}" y="{num(ay - 6)}" width="12" height="12" rx="3.5" fill="{col}" '
              f'stroke="{t["bgc"]}" stroke-width="2.2"/>')
    d.css.append('.cl{stroke-dasharray:160 160;animation:cl 8s cubic-bezier(.6,0,.3,1) infinite}'
                 '@keyframes cl{0%,50%{stroke-dashoffset:160;opacity:1}62%,90%{stroke-dashoffset:0;opacity:1}'
                 '95%,100%{stroke-dashoffset:0;opacity:0}}')
    # selection ring hops through candidates and settles on the best cell
    cand = [(1, 1), (4, 5), (2, 4), best]
    pts = [pos[k] for k in cand]
    stops = [(16, 22), (27, 33), (38, 44), (49, 90)]
    kf = [f'0%{{transform:translate({num(pts[0][0])}px,{num(pts[0][1])}px)}}']
    for (a, b), p_ in zip(stops, pts):
        kf.append(f'{a}%,{b}%{{transform:translate({num(p_[0])}px,{num(p_[1])}px)}}')
    kf.append(f'100%{{transform:translate({num(pts[-1][0])}px,{num(pts[-1][1])}px)}}')
    d.add(f'<g class="sel"><use href="#fr" fill="none" stroke="{t["fg"]}" stroke-width="2.4"/></g>')
    d.css.append(f'.sel{{transform:translate({num(bx)}px,{num(by)}px);'
                 f'animation:sel 8s cubic-bezier(.6,0,.3,1) infinite,selo 8s linear infinite}}'
                 f'@keyframes sel{{{"".join(kf)}}}'
                 '@keyframes selo{0%,12%{opacity:0}16%,92%{opacity:1}97%,100%{opacity:0}}')
    lab = '#1'
    cw = d.measure(lab, F['J'], 11, .02) + 16
    x, y = bx + 14, by + 7
    s, _ = d.text(lab, F['J'], 11, x + 8, y + 15, t['bgc'], track=.02)
    d.add(f'<g class="rk"><rect x="{num(x)}" y="{num(y)}" width="{num(cw)}" height="21" rx="6" '
          f'fill="{t["fg"]}"/>{s}</g>')
    d.css.append('.rk{animation:rk 8s ease-out infinite}'
                 '@keyframes rk{0%,50%{opacity:0;transform:translateY(5px)}55%,90%{opacity:1;transform:translateY(0)}'
                 '95%,100%{opacity:0}}')


def vis_gujarat(d, color):
    t = d.t
    rnd = random.Random(21)
    hubs = [(352.0, 112.0), (420.0, 84.0), (466.0, 140.0), (392.0, 168.0)]
    pts = []
    for hx, hy in hubs:
        for _ in range(7):
            a = rnd.uniform(0, 2 * math.pi)
            rr = rnd.uniform(12, 34)
            pts.append((hx + rr * math.cos(a), hy + rr * math.sin(a) * .8, (hx, hy)))
    out = []
    for k, (hx, hy) in enumerate(hubs):
        gid = d.id('kd')
        d.defs.append(f'<radialGradient id="{gid}"><stop offset="0" stop-color="{color}" stop-opacity=".55"/>'
                      f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')
        out.append(f'<g transform="translate({num(hx)} {num(hy)})"><circle r="40" fill="url(#{gid})" class="kde" '
                   f'style="animation-delay:{-k * .9:.1f}s"/></g>')
    for x, y, (hx, hy) in pts:
        out.append(f'<path d="M{num(x)} {num(y)}L{num(hx)} {num(hy)}" class="fl"/>')
    for x, y, _ in pts:
        out.append(f'<circle cx="{num(x)}" cy="{num(y)}" r="{rnd.uniform(1.5, 3.1):.1f}" fill="{t["fg2"]}" '
                   f'fill-opacity=".75"/>')
    for hx, hy in hubs:
        out.append(f'<rect x="{num(hx - 6)}" y="{num(hy - 6)}" width="12" height="12" rx="2.5" fill="{color}" '
                   f'stroke="{t["bgc"]}" stroke-width="2.2" transform="rotate(45 {num(hx)} {num(hy)})"/>')
    d.add(''.join(out))
    d.css.append(f'.fl{{fill:none;stroke:{color};stroke-opacity:.7;stroke-width:1.2;stroke-dasharray:2.5 4;'
                 'animation:fl 1.2s linear infinite}@keyframes fl{to{stroke-dashoffset:-13}}'
                 '.kde{transform-origin:0 0;animation:kde 3.6s ease-in-out infinite}'
                 '@keyframes kde{0%,100%{transform:scale(.85);opacity:.7}50%{transform:scale(1.12);opacity:1}}')
    # live air-quality badge
    lab = 'AIR QUALITY FEED'
    bw = d.measure(lab, F['J'], 9.5, .08) + 30
    bx, by = 494 - bw, 54.0
    s, _ = d.text(lab, F['J'], 9.5, bx + 21, by + 13.6, t['fg2'], track=.08)
    d.add(f'<rect x="{num(bx)}" y="{by}" width="{num(bw)}" height="20" rx="10" fill="{t["chip"]}" '
          f'fill-opacity="{t["chip_o"]}" stroke="{t["ink"]}" stroke-opacity="{t["line_o"]}"/>',
          f'<g transform="translate({num(bx + 11)} {by + 10})"><circle r="6" class="pulse" fill="{t["coral"]}"/>'
          f'<circle r="3" fill="{t["coral"]}"/></g>', s)
    d.css.append('.pulse{transform-origin:0 0;opacity:0;animation:pulse 2.4s ease-out infinite}'
                 '@keyframes pulse{0%{transform:scale(.45);opacity:.6}75%,100%{transform:scale(1.4);opacity:0}}')


def vis_mohali(d, color):
    t = d.t
    cols, rows, cs, gp = 16, 12, 8.8, 1.5
    ox, oy = 330.0, 64.0
    rnd = random.Random(8)
    centres = [(5.0, 4.0, 1.0), (11.5, 7.5, .8), (3.0, 9.5, .6)]
    cells = []
    for r in range(rows):
        for c in range(cols):
            pot = max(w * math.exp(-math.dist((c, r), (cx, cy)) / 2.6) for cx, cy, w in centres)
            pot *= .75 + .5 * rnd.random()
            cells.append((pot, r, c))
    order = sorted(cells, reverse=True)
    n = len(cells)
    n15 = round(n * .155)
    n20 = round(n15 * 10033.0 / 7843.5)
    n25 = round(n15 * 14785.8 / 7843.5)
    era = {}
    for k, (_, r, c) in enumerate(order):
        era[(r, c)] = 0 if k < n15 else 1 if k < n20 else 2 if k < n25 else 3
    river = {(r, c) for r in range(rows) for c in range(cols) if abs(c - (r * .9 + 8.5)) < .6}
    base, grow = [], []
    for r in range(rows):
        for c in range(cols):
            x, y = ox + c * (cs + gp), oy + r * (cs + gp)
            e = era[(r, c)]
            if (r, c) in river and e == 3:
                base.append(f'<rect x="{num(x)}" y="{num(y)}" width="{cs}" height="{cs}" rx="1.6" fill="{t["sky"]}" '
                            f'fill-opacity=".45"/>')
                continue
            base.append(f'<rect x="{num(x)}" y="{num(y)}" width="{cs}" height="{cs}" rx="1.6" fill="{color}" '
                        f'fill-opacity="{.16 + .26 * rnd.random():.2f}"/>')
            if e == 0:
                base.append(f'<rect x="{num(x)}" y="{num(y)}" width="{cs}" height="{cs}" rx="1.6" '
                            f'fill="{t["coral"]}"/>')
            elif e in (1, 2):
                delay = rnd.uniform(0, .5)
                grow.append(f'<rect x="{num(x)}" y="{num(y)}" width="{cs}" height="{cs}" rx="1.6" '
                            f'fill="{t["coral"]}" class="g{e}" style="animation-delay:{delay:.2f}s"/>')
    d.add(''.join(base) + ''.join(grow))
    d.css.append('.g1,.g2{animation-duration:9s;animation-iteration-count:infinite;animation-fill-mode:backwards;'
                 'animation-timing-function:ease-out}.g1{animation-name:g1}.g2{animation-name:g2}'
                 '@keyframes g1{0%,30%{opacity:0}36%,90%{opacity:1}96%,100%{opacity:0}}'
                 '@keyframes g2{0%,62%{opacity:0}68%,90%{opacity:1}96%,100%{opacity:0}}')
    # year readout
    gx = ox + cols * (cs + gp) - gp
    yrs = [('2015', 'y0'), ('2020', 'y1'), ('2025', 'y2')]
    for yr, cls in yrs:
        s, _ = d.text(yr, F['J'], 11, gx, oy - 9, t['fg2'], anchor='end', track=.06)
        d.add(f'<g class="{cls}">{s}</g>')
    s, _ = d.text('BUILT-UP', F['J'], 9.5, ox + 12, oy - 9.5, t['muted'], track=.1)
    d.add(f'<rect x="{num(ox)}" y="{num(oy - 17)}" width="8" height="8" rx="1.6" fill="{t["coral"]}"/>', s)
    d.css.append('.y0,.y1{opacity:0}.y0{animation:y0 9s steps(1) infinite}.y1{animation:y1 9s steps(1) infinite}'
                 '.y2{animation:y2 9s steps(1) infinite}'
                 '@keyframes y0{0%{opacity:1}33%,100%{opacity:0}}'
                 '@keyframes y1{0%{opacity:0}33%{opacity:1}65%,100%{opacity:0}}'
                 '@keyframes y2{0%{opacity:0}65%{opacity:1}100%{opacity:1}}')


def vis_cloud(d, color):
    t = d.t
    base_y, maxh, maxv = 182.0, 100.0, 360.0
    colw, gapw = 36.0, 24.0
    ox = 494 - 3 * colw - 2 * gapw
    data = [('AWS', 232.87, None, None), ('AZURE', 358.39, None, None), ('GCP', 221.71, 122.18, 343.90)]
    d.defs.append(f'<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" '
                  f'patternTransform="rotate(45)"><rect width="6" height="6" fill="{t["ink"]}" '
                  f'fill-opacity=".05"/><rect width="2.2" height="6" fill="{t["ink"]}" fill-opacity=".35"/></pattern>')
    for k, (lab, v, extra, reported) in enumerate(data):
        x = ox + k * (colw + gapw)
        h = maxh * v / maxv
        fill = color if lab == 'AWS' else t['ink']
        fo = '1' if lab == 'AWS' else str(t['neutral_o'])
        d.add(f'<g transform="translate({num(x)} {base_y})"><rect class="cb c{k}" y="{num(-h)}" width="{colw}" '
              f'height="{num(h)}" rx="4" fill="{fill}" fill-opacity="{fo}"/></g>')
        s, _ = d.text(lab, F['J'], 10, x + colw / 2, base_y + 15, t['muted'], anchor='middle', track=.08)
        d.add(s)
        total = reported or v
        if extra:
            he = maxh * extra / maxv
            d.add(f'<g transform="translate({num(x)} {num(base_y - h)})"><rect class="ext" y="{num(-he)}" '
                  f'width="{colw}" height="{num(he)}" rx="4" fill="url(#hatch)" stroke="{t["ink"]}" '
                  f'stroke-opacity=".3" stroke-dasharray="3 2.5"/></g>')
            s1, _ = d.text(f'${v:,.2f}', F['J'], 10, x + colw / 2, base_y - h - 7, t['fg2'], anchor='middle')
            s2, _ = d.text(f'${total:,.2f}', F['J'], 10, x + colw / 2, base_y - h - maxh * extra / maxv - 7,
                           t['fg2'], anchor='middle')
            d.add(f'<g class="va">{s1}</g><g class="vb">{s2}</g>')
            s3, _ = d.text('+ MQTT BROKER', F['J'], 8.5, x + colw / 2, base_y - h - maxh * extra / maxv - 20,
                           t['muted'], anchor='middle', track=.06)
            d.add(f'<g class="vb">{s3}</g>')
        else:
            s, _ = d.text(f'${v:,.2f}', F['J'], 10, x + colw / 2, base_y - h - 7,
                          t['blue_t'] if lab == 'AWS' else t['fg2'], anchor='middle')
            d.add(s)
    d.add(f'<rect x="{num(ox - 6)}" y="{base_y}" width="{num(3 * colw + 2 * gapw + 12)}" height="1.2" '
          f'fill="{t["ink"]}" fill-opacity=".25"/>')
    # AWS pick tag
    s, _ = d.text('PICK', F['J'], 8.5, ox + colw / 2, base_y - maxh * 232.87 / maxv - 22, t['blue_t'],
                  anchor='middle', track=.12)
    d.add(f'<g class="pk">{s}</g>')
    d.css.append('.cb{transform-origin:0 0;animation:cb 9s cubic-bezier(.3,0,.2,1) infinite backwards}'
                 '.c1{animation-delay:.15s}.c2{animation-delay:.3s}'
                 '@keyframes cb{0%{transform:scaleY(0)}14%,93%{transform:scaleY(1);opacity:1}'
                 '98%,100%{transform:scaleY(1);opacity:0}}'
                 '.ext{transform-origin:0 0;animation:ext 9s cubic-bezier(.3,0,.2,1) infinite}'
                 '@keyframes ext{0%,30%{transform:scaleY(0)}42%,93%{transform:scaleY(1);opacity:1}'
                 '98%,100%{opacity:0}}'
                 '.va{opacity:0;animation:va 9s linear infinite}.vb{animation:vb 9s linear infinite}'
                 '@keyframes va{0%,10%{opacity:0}16%,32%{opacity:1}36%,100%{opacity:0}}'
                 '@keyframes vb{0%,38%{opacity:0}44%,93%{opacity:1}98%,100%{opacity:0}}'
                 '.pk{animation:pk 9s linear infinite}'
                 '@keyframes pk{0%,52%{opacity:0}58%,93%{opacity:1}98%,100%{opacity:0}}')


# ----------------------------------------------------------------------------- tools

def tool_card(theme, title, lines, foot, hint, visual, alt, acc):
    d = Doc(330, 196, theme, alt)
    t = d.t
    d.add(card(d, 0, 0, 330, 196, rx=14))
    d.add(glow(d, 80, 56, 86, t[acc], t['glow_o'] * .8))
    s, _ = d.text(hint, F['J'], 10.5, 308, 31, t['muted'], anchor='end', track=.06)
    d.add(s)
    d.add('<g transform="translate(22 18) scale(1.18)">')
    visual(d, t[acc])
    d.add('</g>')
    s, _ = d.text(title, F['S'], 16.5, 22, 118, t['fg'], track=-.01)
    d.add(s)
    for k, ln in enumerate(lines):
        s, w = d.text(ln, F['R'], 13, 22, 140 + k * 18.5, t['muted'])
        assert w < 290, (ln, w)
        d.add(s)
    s, _ = d.text(foot, F['J'], 9.5, 22, 182, t['faint'], track=.1)
    d.add(s)
    return d


def vis_video(d, color):
    t = d.t
    x, y, w, h = 0.0, 4.0, 92.0, 52.0
    d.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{t["ink"]}" fill-opacity=".05" '
          f'stroke="{t["ink"]}" stroke-opacity=".28" stroke-width="1.2"/>')
    rows = [(x + 10, y + 11, 44, 5, t['fg2']), (x + 10, y + 22, 58, 3.4, t['muted']),
            (x + 10, y + 29, 50, 3.4, t['muted']), (x + 10, y + 36, 36, 3.4, t['muted'])]
    for k, (rx, ry_, rw, rh, col) in enumerate(rows):
        d.add(f'<g transform="translate({num(rx)} {num(ry_)})"><rect class="vl" width="{rw}" height="{rh}" '
              f'rx="{rh / 2}" fill="{col}" style="animation-delay:{k * .55:.2f}s"/></g>')
    d.add(f'<rect x="{x + 6}" y="{y + h - 7}" width="{w - 12}" height="2.4" rx="1.2" fill="{t["ink"]}" '
          f'fill-opacity=".14"/>')
    d.add(f'<g transform="translate({x + 6} {y + h - 7})"><rect class="pg" width="{w - 12}" height="2.4" rx="1.2" '
          f'fill="{color}"/></g>')
    bx = x + w + 14
    for k in range(9):
        hh = [10, 18, 28, 16, 24, 12, 26, 14, 8][k]
        d.add(f'<g transform="translate({num(bx + k * 6.2)} {y + h / 2})"><rect class="wf" x="-1.5" y="{-hh / 2}" '
              f'width="3" height="{hh}" rx="1.5" fill="{color}" style="animation-delay:{-k * .13:.2f}s;'
              f'animation-duration:{.7 + (k % 3) * .16:.2f}s"/></g>')
    d.css.append('.vl{transform-origin:0 0;animation:vl 5.5s cubic-bezier(.3,0,.2,1) infinite backwards}'
                 '@keyframes vl{0%{transform:scaleX(0)}8%,90%{transform:scaleX(1);opacity:1}96%,100%{opacity:0}}'
                 '.pg{transform-origin:0 0;animation:pg 5.5s linear infinite}'
                 '@keyframes pg{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}'
                 '.wf{transform-origin:0 0;animation:wf .8s ease-in-out infinite alternate}'
                 '@keyframes wf{0%{transform:scaleY(.3)}100%{transform:scaleY(1)}}')


def vis_reel(d, color):
    t = d.t
    px, py, pw, ph = 0.0, 0.0, 44.0, 64.0
    d.add(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="8" fill="{t["ink"]}" fill-opacity=".05" '
          f'stroke="{t["ink"]}" stroke-opacity=".28" stroke-width="1.2"/>')
    cx, by = px + pw / 2, py + 11
    d.add(f'<rect x="{num(cx - 16)}" y="{num(by - 1.1)}" width="32" height="2.2" rx="1.1" fill="{t["fg2"]}"/>')
    rep = 60 / 138 * 4  # one rep every four beats at 138 BPM
    ks = '.45 0 .55 1;0 0 1 1;.45 0 .55 1'
    kt = '0;.42;.58;1'

    def anim(attr, vals):
        return (f'<animate attributeName="{attr}" values="{vals}" keyTimes="{kt}" dur="{rep:.3f}s" '
                f'repeatCount="indefinite" calcMode="spline" keySplines="{ks}"/>')
    up = -12.0
    sy = by + 22
    arms, joints = [], []
    for sg in (-1, 1):
        hx = cx + sg * 11
        e_dn, e_up = (cx + sg * 9, by + 11), (cx + sg * 14.5, by + 16)
        down = f'{num(hx)},{num(by)} {num(e_dn[0])},{num(e_dn[1])} {num(cx + sg * 6.5)},{num(sy)}'
        upp = f'{num(hx)},{num(by)} {num(e_up[0])},{num(e_up[1])} {num(cx + sg * 6.5)},{num(sy + up)}'
        arms.append(f'<polyline points="{down}" fill="none" stroke="{color}" stroke-width="1.8" '
                    f'stroke-linejoin="round" stroke-linecap="round">{anim("points", f"{down};{upp};{upp};{down}")}'
                    f'</polyline>')
        joints.append(f'<circle cx="{num(e_dn[0])}" cy="{num(e_dn[1])}" r="1.7" fill="{t["fg"]}">'
                      f'{anim("cx", f"{num(e_dn[0])};{num(e_up[0])};{num(e_up[0])};{num(e_dn[0])}")}'
                      f'{anim("cy", f"{num(e_dn[1])};{num(e_up[1])};{num(e_up[1])};{num(e_dn[1])}")}</circle>')
        joints.append(f'<circle cx="{num(hx)}" cy="{num(by)}" r="1.7" fill="{t["fg"]}"/>')
    body = (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 {up};0 {up};0 0" '
            f'keyTimes="{kt}" dur="{rep:.3f}s" repeatCount="indefinite" calcMode="spline" keySplines="{ks}"/>'
            f'<circle cx="{num(cx)}" cy="{num(sy - 7.3)}" r="4.3" fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<path d="M{num(cx - 6.5)} {num(sy)}H{num(cx + 6.5)}M{num(cx)} {num(sy)}V{num(sy + 16)}'
            f'M{num(cx - 4.3)} {num(sy + 16)}H{num(cx + 4.3)}M{num(cx - 4.3)} {num(sy + 16)}L{num(cx - 5.2)} '
            f'{num(sy + 28)}M{num(cx + 4.3)} {num(sy + 16)}L{num(cx + 5.2)} {num(sy + 28)}" fill="none" '
            f'stroke="{color}" stroke-width="1.8" stroke-linecap="round"/>'
            + ''.join(f'<circle cx="{num(a)}" cy="{num(b)}" r="1.7" fill="{t["fg"]}"/>' for a, b in
                      ((cx - 6.5, sy), (cx + 6.5, sy), (cx - 4.3, sy + 16), (cx + 4.3, sy + 16),
                       (cx - 5.2, sy + 28), (cx + 5.2, sy + 28)))
            + '</g>')
    clip = d.id('pc')
    d.defs.append(f'<clipPath id="{clip}"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="8"/></clipPath>')
    d.add(f'<g clip-path="url(#{clip})" class="rm-hide">{"".join(arms)}{body}{"".join(joints)}</g>')
    body_static = re.sub(r'<animateTransform[^>]*/>', '', body)
    arms_static = ''.join(re.sub(r'<animate[^>]*/>', '', a) for a in arms)
    joints_static = ''.join(re.sub(r'<animate[^>]*/>', '', j) for j in joints)
    d.add(f'<g class="rm-show">{arms_static}{body_static}{joints_static}</g>')
    beat = 60 / 138
    bx = px + pw + 16
    for k in range(5):
        hh = [14, 24, 32, 20, 12][k]
        d.add(f'<g transform="translate({num(bx + k * 8)} {py + ph / 2 + 6})"><rect class="bt" x="-2" '
              f'y="{-hh / 2}" width="4" height="{hh}" rx="2" fill="{t["fg2"]}" fill-opacity=".8" '
              f'style="animation-delay:{-k * beat / 5:.3f}s"/></g>')
    period = rep * 3
    for k in range(3):
        s, _ = d.text(f'REP {k + 1}', F['J'], 9.5, bx - 2, py + 8, t['fg2'], track=.08)
        delay = 0 if k == 0 else -(period - k * rep)
        d.add(f'<g class="rp" style="animation-delay:{delay:.3f}s">{s}</g>')
    d.css.append(f'.bt{{transform-origin:0 0;animation:bt {beat:.4f}s cubic-bezier(.2,0,.4,1) infinite}}'
                 '@keyframes bt{0%{transform:scaleY(1)}100%{transform:scaleY(.35)}}'
                 f'.rp{{opacity:0;animation:rp {period:.3f}s steps(1) infinite}}'
                 '@keyframes rp{0%{opacity:1}33.3%,100%{opacity:0}}')


def vis_skill(d, color):
    t = d.t

    def page(x, y, lines, cls=''):
        s = (f'<rect x="{x}" y="{y}" width="40" height="52" rx="5" fill="{t["ink"]}" fill-opacity=".05" '
             f'stroke="{t["ink"]}" stroke-opacity=".28" stroke-width="1.2"/>')
        for k, (lx, lw, col) in enumerate(lines):
            s += (f'<g transform="translate({x + lx} {y + 10 + k * 7})"><rect class="{cls}" width="{lw}" height="3" '
                  f'rx="1.5" fill="{col}" style="animation-delay:{k * .18:.2f}s"/></g>')
        return s
    before = [(6, 20, t['muted']), (9, 26, t['muted']), (5, 18, t['muted']), (11, 22, t['muted']),
              (6, 25, t['muted']), (8, 16, t['muted'])]
    after = [(7, 18, color), (7, 26, t['fg2']), (7, 24, t['fg2']), (7, 26, t['fg2']), (7, 22, t['fg2']),
             (7, 14, t['fg2'])]
    d.add(page(0, 4, before), page(70, 4, after, 'pl'))
    d.add(f'<path d="M48 30H62M58 26L62 30L58 34" fill="none" stroke="{t["muted"]}" stroke-width="1.5" '
          f'stroke-linecap="round" stroke-linejoin="round"/>')
    d.add(f'<g transform="translate(130 18)"><circle class="okc" r="10.5" fill="{color}"/>'
          f'<path class="ok" d="M-4.8 0.5L-1.4 3.9L4.8 -3.3" fill="none" stroke="{t["bgc"]}" stroke-width="2.3" '
          f'stroke-linecap="round" stroke-linejoin="round"/></g>')
    s1, _ = d.text('0 WORDS', F['J'], 9, 118, 44, t['muted'], track=.08)
    s2, _ = d.text('CHANGED', F['J'], 9, 118, 55, t['muted'], track=.08)
    d.add(f'<g class="okt">{s1}{s2}</g>')
    d.css.append('.pl{transform-origin:0 0;animation:pl 6s cubic-bezier(.3,0,.2,1) infinite backwards}'
                 '@keyframes pl{0%{transform:scaleX(0)}10%,92%{transform:scaleX(1);opacity:1}97%,100%{opacity:0}}'
                 '.okc{transform-origin:0 0;animation:okc 6s cubic-bezier(.3,1.5,.5,1) infinite}'
                 '@keyframes okc{0%,30%{transform:scale(0)}38%,92%{transform:scale(1);opacity:1}'
                 '97%,100%{transform:scale(1);opacity:0}}'
                 '.ok{stroke-dasharray:16;animation:ok 6s ease-out infinite}'
                 '@keyframes ok{0%,36%{stroke-dashoffset:16}44%,92%{stroke-dashoffset:0;opacity:1}'
                 '97%,100%{stroke-dashoffset:0;opacity:0}}'
                 '.okt{animation:okt 6s linear infinite}'
                 '@keyframes okt{0%,40%{opacity:0}46%,92%{opacity:1}97%,100%{opacity:0}}')


# ----------------------------------------------------------------------------- stack

STACK = [
    ('METHODS', 'amber', ['Forecasting (ARIMA, VAR)', 'Optimisation (p-median)', 'Hotspots (KDE, Gi*)',
                          'Clustering (K-means)', 'Classification', 'A/B testing', 'Accuracy assessment',
                          'Cost modelling']),
    ('DATA', 'violet', ['Python', 'pandas', 'NumPy', 'scikit-learn', 'SQL', 'PostgreSQL', 'MongoDB', 'R',
                        'EViews', 'Excel', 'Power BI', 'Tableau']),
    ('GIS', 'green', ['QGIS', 'PyQGIS', 'PostGIS', 'GeoPandas', 'rasterio', 'GRASS', 'OSRM', 'Uber H3',
                      'Landsat', 'Leaflet']),
    ('ENGINEERING', 'blue', ['FastAPI', 'Django', 'React', 'Docker', 'Kubernetes', 'CI/CD', 'MLflow', 'AWS',
                             'Google Cloud', 'Azure']),
    ('AI', 'teal', ['LLM APIs', 'RAG', 'BM25 + vector search', 'Re-ranking', 'Eval sets', 'Agents', 'MCP']),
]


def balanced_breaks(widths, gap, avail):
    """Fewest lines that fit, split so the longest line is as short as possible."""
    n = len(widths)

    def line_w(a, b):
        return sum(widths[a:b]) + gap * (b - a - 1)
    for k in range(1, n + 1):
        best = None
        for cuts in itertools.combinations(range(1, n), k - 1):
            bounds = (0,) + cuts + (n,)
            longest = max(line_w(bounds[i], bounds[i + 1]) for i in range(k))
            if longest <= avail and (best is None or longest < best[0]):
                best = (longest, bounds)
        if best:
            return best[1]
    return tuple(range(n + 1))


def stack(theme):
    t = THEMES[theme]
    rows_out, y = [], 50.0
    d = Doc(1000, 10, theme, 'Stack. Methods: forecasting (ARIMA, VAR), optimisation (p-median), spatial '
                             'statistics, clustering, classification, A/B testing, accuracy assessment, cost '
                             'modelling. Data: Python, pandas, NumPy, scikit-learn, SQL, PostgreSQL, MongoDB, R, '
                             'EViews, Excel, Power BI, Tableau. GIS: QGIS, PyQGIS, PostGIS, GeoPandas, rasterio, '
                             'GRASS, OSRM, Uber H3, Landsat, Leaflet. Engineering: FastAPI, Django, React, Docker, '
                             'Kubernetes, CI/CD, MLflow, AWS, Google Cloud, Azure. AI: LLM APIs, RAG, BM25 and '
                             'vector search, re-ranking, eval sets, agents, MCP.')
    d.add(section_label(d, '05', 'STACK', 16, 1000))
    x0, ph, gapx, gapy = 132.0, 30.0, 6.0, 9.0
    idx = 0
    for label, acc, items in STACK:
        d.add(f'<circle cx="5" cy="{num(y + ph / 2)}" r="3.2" fill="{t[acc]}"/>')
        s, _ = d.text(label, F['J'], 11.5, 16, y + ph / 2 + 4, t['muted'], track=.12)
        d.add(s)
        widths = [d.measure(it, F['M'], 13) + 22 for it in items]
        starts = set(balanced_breaks(widths, gapx, 1000 - x0)[1:-1])
        x = x0
        for k, (it, w) in enumerate(zip(items, widths)):
            if k in starts:
                x = x0
                y += ph + gapy
            d.add(f'<rect class="pl" x="{num(x + .6)}" y="{num(y + .6)}" width="{num(w - 1.2)}" height="{ph - 1.2}" '
                  f'rx="{ph / 2}" fill="{t["ink"]}" fill-opacity="{t["pill_o"]}" stroke="{t["ink"]}" '
                  f'stroke-opacity="{t["line_o"]}" stroke-width="1.2" style="animation-delay:{idx * .09:.2f}s"/>')
            s, _ = d.text(it, F['M'], 13, x + 11, y + 19.5, t['fg2'])
            d.add(s)
            x += w + gapx
            idx += 1
        y += ph + 18
    d.h = int(y - 18 + 4)
    d.css.append(f'.pl{{animation:pl 14s ease-in-out infinite}}'
                 f'@keyframes pl{{0%,6%,100%{{stroke:{t["ink"]};stroke-opacity:{t["line_o"]}}}'
                 f'2%{{stroke:{t["teal"]};stroke-opacity:.9}}}}')
    return d


# ----------------------------------------------------------------------------- build

def padded(doc, pad=26):
    doc.pad = pad
    return doc


def build():
    made = []
    for th in ('dark', 'light'):
        made.append(save('header', th, header(th)))
        made.append(save('impact', th, padded(impact(th))))
        made.append(save('experience', th, padded(experience(th))))
        made.append(save('label-work', th, padded(label_svg(th, '03', 'PROBLEMS I’VE SOLVED', 'Problems I have solved'))))
        made.append(save('label-tools', th, padded(label_svg(th, '04', 'TOOLS I BUILT FOR MYSELF',
                                                      'Tools I built for myself'))))
        made.append(save('card-flatitude', th, project_card(
            th, 'GEOSPATIAL · FULL-STACK', 'violet', 'Flatitude',
            ['Two people, two offices. Where to live?', 'I co-built a ranker that scores every',
             'neighbourhood in Pune and Bengaluru.'],
            [('2,612', 'AREAS RANKED'), ('1.5 s', 'PER QUERY, PUNE'), ('180', 'TESTS')],
            'CODE PRIVATE', vis_flatitude,
            'Flatitude: two people, two offices, where to live? I co-built a ranker that scores every '
            'neighbourhood in Pune and Bengaluru on both commutes. '
            '2,612 areas ranked, 1.5 seconds per query for Pune, 180 tests.')))
        made.append(save('card-gujarat', th, project_card(
            th, 'GIS · OPTIMISATION', 'amber', 'Gujarat fabric-waste GIS',
            ['Where should textile waste go?', 'I estimated 925 t/day from public data,',
             'found hotspots and sited 4 recycling hubs.'],
            [('925 t/day', 'WASTE MAPPED'), ('4', 'HUBS SITED'), ('−97%', 'HAULAGE')],
            'REPO ↗', vis_gujarat,
            'Gujarat fabric-waste GIS: where should textile waste go? I estimated 925 tonnes a day from public '
            'data, found hotspots and sited 4 recycling hubs, cutting haulage by 97 percent.')))
        made.append(save('card-mohali', th, project_card(
            th, 'REMOTE SENSING', 'green', 'Urban growth, Mohali',
            ['How fast is Mohali losing farmland?', 'I built the Landsat analysis, accuracy',
             'checks and live map for two classmates.'],
            [('+88.5%', 'BUILT-UP LAND'), ('3.6M', 'PIXELS'), ('87%', 'ACCURACY')],
            'LIVE MAP ↗', vis_mohali,
            'Urban growth in Mohali: how fast is it losing farmland? I built the Landsat analysis, accuracy '
            'checks and live map for two classmates. Built-up land up 88.5 percent, 87 percent accuracy.')))
        made.append(save('card-cloud', th, project_card(
            th, 'CLOUD · COST MODELLING', 'blue', 'Cloud cost models',
            ['Which cloud is really the cheapest?', 'I priced the same workload like for like',
             'on AWS, Azure and Google Cloud.'],
            [('$232.87', 'IOT, PER MONTH'), ('3', 'CLOUDS'), ('43.8M', 'MESSAGES/MO')],
            'REPO ↗', vis_cloud,
            'Cloud cost models: an IoT pipeline and a MySQL database priced on AWS, Azure and Google Cloud. '
            'AWS wins the IoT case at 232.87 dollars a month once Google needs its own MQTT broker.')))
        made.append(save('tool-video', th, tool_card(
            th, 'Study-video generator', ['JSON lesson in, narrated 1080p video', 'out. Free, offline, 8 lessons made.'],
            'KOKORO TTS · PLAYWRIGHT · FFMPEG', 'REPO ↗', vis_video,
            'Study-video generator: turns a JSON lesson into a narrated 1080p video, offline.', 'teal')))
        made.append(save('tool-reel', th, tool_card(
            th, 'Beat-synced Reel editor', ['Pose tracking finds the reps, then it', 'cuts them to the beat.'],
            'MEDIAPIPE · OPENCV · FFMPEG', 'REPO ↗', vis_reel,
            'Reel editor: pose tracking finds the reps in raw clips and cuts them to the beat.', 'violet')))
        made.append(save('tool-skill', th, tool_card(
            th, 'Word report rebuilder', ['Rebuilds a report to its template, fixes', 'the contents page, proves no text changed.'],
            'PYTHON · LXML · LIBREOFFICE', 'PRIVATE', vis_skill,
            'Word report rebuilder: rebuilds a report to its template, fixes the contents page and proves no text '
            'changed.',
            'green')))
        made.append(save('stack', th, padded(stack(th))))
    for p in made:
        print(f'{os.path.getsize(p) / 1024:6.1f} KB  {p}')


if __name__ == '__main__':
    build()
