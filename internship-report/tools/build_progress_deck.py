#!/usr/bin/env python3
"""Build Progress Presentation 1 on the college's template.

Usage:
    python3 build_progress_deck.py <template.pptx> <out.pptx>

<template.pptx> is the department's Progress_Presentation_1.pptx (CHRIST (Deemed to be
University), Pune Lavasa Campus). The script keeps its masters, layouts, logos, bands and embedded
fonts. It fills in the template's title and agenda slides and adds the content slides on the
template's TITLE_ONLY layout, with a closing slide on its TITLE layout.

Design. The slides follow the rule the navigatehr.in redesign followed: no grids of cards and no
icons, but split layouts, type, rules and real material. That means screenshots of the live
websites from ../content/screenshots/, the cost chart, a timeline drawn to scale, and big
numbers set in the template's Archivo Narrow.

Animation. Every content slide builds click by click. Each click fades in the next part of the
argument, and bars and timeline segments wipe in from the left. Section openings use a wipe
transition and the other slides fade. The PDF and the slide images show each slide's final
state; the animations play in PowerPoint.

Speaker notes. Each slide's notes give its time and the running total, one key point, what to
say when it opens, a CLICK cue for every click that matches the animation, and a line that leads
into the next slide. The script stops if a slide's cues and its clicks differ in number.

The slides follow the template's agenda and cover the five criteria of the Progress
Presentation 1 rubric; progress-presentation-1/README.md maps each criterion to its slides.
Every fact is in the built report: its chapters, the company's letters (the 28 July 2026 letter
gives the Gemini API and the saving of more than 95% per search) and the progress reports in
content/progress_reports.json. Nothing else is added.

Needs python-pptx (pip install python-pptx).
"""
import copy
import io
import itertools
import os
import re
import sys
from contextlib import contextmanager
from datetime import date

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_MARK
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE, MSO_SHAPE_TYPE, PP_PLACEHOLDER
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.parts.image import Image as ImageInfo
from pptx.util import Emu, Inches, Pt

# ---------------------------------------------------------------- template look
FONT = 'Open Sans'          # the template's content font (embedded in the template)
DISPLAY = 'Archivo Narrow'  # the template's condensed face, embedded with its bold: big numbers
NAVY = '0C5394'             # the template's bands
GOLD = 'D2AE6C'             # the template's gold line and "EXCELLENCE AND SERVICE"
GOLD_TEXT = '8A6A2A'        # the same gold, darkened to 5:1 on white for small text
INK = '1F2A37'
MUTED = '55606E'
TINT = 'EEF3F9'             # light navy
TRACK = 'E2E8F0'            # empty part of a bar
RULE = 'C9D6E5'
WHITE = 'FFFFFF'
NOTE_GREY = '6B7280'

X0, X1 = 0.59, 12.74        # left text edge of the template's titles, mirrored on the right
W = X1 - X0
Y0 = 1.55                   # top of the content area; the footer band starts at 6.98 in

ALIGN = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}
ANCHOR = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, '..', 'content', 'screenshots')
TEMPLATE, OUT = (sys.argv[1:3] + [None, None])[:2]


# ---------------------------------------------------------------- text helpers
def rgb(hex_):
    return RGBColor.from_string(hex_)


MONTHS = 'January|February|March|April|May|June|July|August|September|October|November|December'
NBSP = ' '


def tidy(t):
    """No-break spaces where a line break would split a unit: '16 November', 'Mr. Ashish',
    '₹1.5 lakh', 'Week 4', 'PHP 8.4', 'OAuth 2.0'."""
    t = re.sub(rf'\b(\d{{1,2}}) ({MONTHS})\b', rf'\1{NBSP}\2', t)
    t = re.sub(r'\b(Mr\.|Prof\.|Dr\.) ', rf'\1{NBSP}', t)
    t = re.sub(r'(₹[\d.,]+) (lakh|crore)', rf'\1{NBSP}\2', t)
    return re.sub(r'\b(Weeks?|PHP|OAuth|SDG) (\d)', rf'\1{NBSP}\2', t)


def parse_runs(s):
    """'a **b** c' -> [('a ', {}), ('b', {'bold': True}), (' c', {})]"""
    return [(t, {'bold': True} if i % 2 else {}) for i, t in enumerate(s.split('**')) if t]


def style_run(r, size, color, bold=False, italic=False, font=FONT, spacing=None):
    f = r.font
    f.name, f.size, f.bold, f.italic = font, Pt(size), bold, italic
    f.color.rgb = rgb(color)
    if spacing:
        r._r.get_or_add_rPr().set('spc', str(int(spacing * 100)))


def set_bullet(p, color, indent):
    """Hanging bullet from the paragraph properties, never a typed character."""
    pPr = p._p.get_or_add_pPr()
    pPr.set('marL', str(int(Inches(indent))))
    pPr.set('indent', str(-int(Inches(indent))))
    clr = etree.SubElement(pPr, qn('a:buClr'))
    etree.SubElement(clr, qn('a:srgbClr'), val=color)
    etree.SubElement(pPr, qn('a:buSzPct'), val='100000')
    etree.SubElement(pPr, qn('a:buFont'), typeface='Arial')
    etree.SubElement(pPr, qn('a:buChar'), char='•')


def fill_frame(tf, paras, size=13, color=INK, bold=False, italic=False, align='l', after=0,
               before=0, line=None, bullet=None, indent=0.2, spacing=None, font=FONT, hang=None):
    """paras: a string, or a list of paragraphs. A paragraph is a string ('**bold**' allowed),
    a list of (text, run options) pairs, or a dict with 'runs' and paragraph options.
    hang: a hanging indent in inches; a tab in the text then lines up with it."""
    if isinstance(paras, str):
        paras = [paras]
    first = True
    for para in paras:
        o = dict(size=size, color=color, bold=bold, italic=italic, align=align, after=after,
                 before=before, line=line, bullet=bullet, indent=indent, spacing=spacing, font=font,
                 hang=hang, marL=None)
        runs = para
        if isinstance(para, dict):
            o.update({k: v for k, v in para.items() if k != 'runs'})
            runs = para['runs']
        if isinstance(runs, str):
            runs = parse_runs(runs)
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = ALIGN[o['align']]
        if o['line']:
            p.line_spacing = o['line']
        if o['before']:
            p.space_before = Pt(o['before'])
        if o['after']:
            p.space_after = Pt(o['after'])
        for t, ro in runs:
            r = p.add_run()
            r.text = tidy(t)
            style_run(r, ro.get('size', o['size']), ro.get('color', o['color']),
                      ro.get('bold', o['bold']), ro.get('italic', o['italic']),
                      ro.get('font', o['font']), ro.get('spacing', o['spacing']))
        if o['bullet']:
            set_bullet(p, o['bullet'] if isinstance(o['bullet'], str) else NAVY, o['indent'])
        elif o['hang'] or o['marL']:
            pPr = p._p.get_or_add_pPr()
            pPr.set('marL', str(int(Inches(o['hang'] or o['marL']))))
            pPr.set('indent', str(-int(Inches(o['hang'])) if o['hang'] else 0))


def text(target, x, y, w, h, paras, anchor='t', name=None, inset=0.0, **fmt):
    """A text box on a slide or in a group (anything with .shapes)."""
    box = target.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(inset)
    tf.vertical_anchor = ANCHOR[anchor]
    fill_frame(tf, paras, **fmt)
    return box


def kicker(target, x, y, w, label, color=GOLD_TEXT, size=10.5, align='l', h=0.28):
    """Small spaced capitals that label a block."""
    return text(target, x, y, w, h, label.upper(), size=size, bold=True, color=color,
                spacing=1.2, align=align, name=f'Label: {label}')


def numbered(target, x, y, w, h, n, body, size=14, num_size=24, num_color=NAVY, color=INK,
             hang=0.5, anchor='t', name=None):
    """A big numeral in Archivo Narrow with the text hanging beside it, in one text box."""
    runs = [(str(n), {'font': DISPLAY, 'size': num_size, 'bold': True, 'color': num_color}),
            ('\t', {})] + parse_runs(body)
    return text(target, x, y, w, h, [{'runs': runs, 'hang': hang}], size=size, color=color,
                anchor=anchor, name=name or f'Item {n}')


# ---------------------------------------------------------------- shape helpers
def plain(shape):
    """Drop the theme style reference so only the explicit fill and line apply."""
    st = shape._element.find(qn('p:style'))
    if st is not None:
        shape._element.remove(st)
    return shape


def box(target, x, y, w, h, fill=TINT, line=None, line_w=1.0, name=None):
    s = plain(target.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)))
    if name:
        s.name = name
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(line_w)
    else:
        s.line.fill.background()
    return s


def label_box(target, x, y, w, h, fill, label, color, size=12, bold=True, align='l', line=None,
              name=None, inset=0.12):
    """A filled rectangle with its own text."""
    s = box(target, x, y, w, h, fill=fill, line=line, name=name or f'Box: {label}')
    tf = s.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(inset)
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    fill_frame(tf, label if isinstance(label, list) else [[(label, {})]], size=size, color=color,
               bold=bold, align=align)
    return s


def line(target, x1, y1, x2, y2, color=RULE, width=0.75, head=False, name=None):
    c = plain(target.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                          Inches(x2), Inches(y2)))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(width)
    if head:
        etree.SubElement(c.line._get_or_add_ln(), qn('a:tailEnd'), type='triangle', w='med', len='med')
    if name:
        c.name = name
    return c


def arrow(target, x1, y1, x2, y2, color=NAVY, width=1.75):
    return line(target, x1, y1, x2, y2, color=color, width=width, head=True, name='Arrow')


def group(slide, name):
    g = slide.shapes.add_group_shape()
    g.name = name
    return g


def screenshot(target, file, x, y, w, crop=(0, 0, 0, 0), name=None, descr=None):
    """A website screenshot with a hairline frame. crop is (left, top, right, bottom) as
    fractions; the height follows from the cropped picture's shape. Returns (picture, height)."""
    path = os.path.join(SHOTS, file)
    px_w, px_h = ImageInfo.from_file(path).size
    l, t, r, b = crop
    h = w * px_h * (1 - t - b) / (px_w * (1 - l - r))
    pic = target.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    pic.crop_left, pic.crop_top, pic.crop_right, pic.crop_bottom = l, t, r, b
    pic.line.color.rgb = rgb(RULE)
    pic.line.width = Pt(0.75)
    pic.name = name or f'Screenshot: {file}'
    if descr:
        pic._element.nvPicPr.cNvPr.set('descr', descr)
    return pic, h


# ---------------------------------------------------------------- animation
EFFECTS = {             # name: (PowerPoint preset id, preset subtype)
    'fade': (10, 0),    # Fade
    'wipe': (22, 8),    # Wipe, from left
    'rise': (42, 0),    # Float In (fade while rising a little)
}


class Reveal:
    """Collects a slide's click sequence while its shapes are added.

        r = Reveal(slide)
        with r.click():            # these shapes appear on the next click
            ...
        with r.then(delay=200):    # ...and these right after them, on the same click
            ...

    Shapes added outside any block are on the slide from the start. stagger (ms) brings each new
    top-level shape of a block in that much after the one before, so a group of shapes counts as
    one."""

    def __init__(self, slide):
        self.slide = slide
        self.clicks = []    # each click is a list of beats; a beat is [(spid, effect, dur, delay)]

    def _ids(self):
        return [sh.shape_id for sh in self.slide.shapes]

    @contextmanager
    def _collect(self, effect, dur, stagger, delay, sink):
        before = set(self._ids())
        yield
        new = [i for i in self._ids() if i not in before]
        if not new:
            raise ValueError('an animation block added no shapes')
        sink([(spid, effect, dur, delay + k * stagger) for k, spid in enumerate(new)])

    def click(self, effect='fade', dur=500, stagger=0, delay=0):
        return self._collect(effect, dur, stagger, delay, lambda beat: self.clicks.append([beat]))

    def then(self, effect='fade', dur=500, stagger=0, delay=0):
        return self._collect(effect, dur, stagger, delay, lambda beat: self.clicks[-1].append(beat))


def _effect(ids, spid, effect, dur, delay, node):
    preset, subtype = EFFECTS[effect]
    tgt = f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
    xml = [f'<p:par><p:cTn id="{next(ids)}" presetID="{preset}" presetClass="entr" '
           f'presetSubtype="{subtype}" fill="hold" grpId="0" nodeType="{node}">'
           f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>',
           f'<p:set><p:cBhvr><p:cTn id="{next(ids)}" dur="1" fill="hold"><p:stCondLst>'
           f'<p:cond delay="0"/></p:stCondLst></p:cTn>{tgt}<p:attrNameLst>'
           '<p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
           '<p:to><p:strVal val="visible"/></p:to></p:set>']
    filt = 'wipe(left)' if effect == 'wipe' else 'fade'
    xml.append(f'<p:animEffect transition="in" filter="{filt}"><p:cBhvr>'
               f'<p:cTn id="{next(ids)}" dur="{dur}"/>{tgt}</p:cBhvr></p:animEffect>')
    if effect == 'rise':
        for attr, start in (('ppt_x', '#ppt_x'), ('ppt_y', '#ppt_y+.04')):
            end = '#' + attr
            xml.append(f'<p:anim calcmode="lin" valueType="num"><p:cBhvr>'
                       f'<p:cTn id="{next(ids)}" dur="{dur}" fill="hold"/>{tgt}<p:attrNameLst>'
                       f'<p:attrName>{attr}</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst>'
                       f'<p:tav tm="0"><p:val><p:strVal val="{start}"/></p:val></p:tav>'
                       f'<p:tav tm="100000"><p:val><p:strVal val="{end}"/></p:val></p:tav>'
                       '</p:tavLst></p:anim>')
    xml.append('</p:childTnLst></p:cTn></p:par>')
    return ''.join(xml)


NSDECL = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
          'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')


def timing_xml(slide, clicks):
    """<p:timing> for a list of clicks, as PowerPoint writes it: one main sequence; per click a
    par that waits for the click, holding one par per beat (the first beat starts on the click,
    each later one when the one before it ends); per shape an entrance effect, the first of a
    beat 'on click' or 'after previous' and the others 'with previous'."""
    ids = itertools.count(1)
    root, seq = next(ids), next(ids)
    body = []
    animated = []
    for beats in clicks:
        click_par = next(ids)
        start, inner = 0, []
        for b, beat in enumerate(beats):
            beat_par = next(ids)
            effects = []
            for e, (spid, effect, dur, delay) in enumerate(beat):
                if spid in animated:
                    raise ValueError(f'shape {spid} is animated twice')
                animated.append(spid)
                node = ('clickEffect' if b == 0 else 'afterEffect') if e == 0 else 'withEffect'
                effects.append(_effect(ids, spid, effect, dur, delay, node))
            inner.append(f'<p:par><p:cTn id="{beat_par}" fill="hold"><p:stCondLst>'
                         f'<p:cond delay="{start}"/></p:stCondLst><p:childTnLst>'
                         f'{"".join(effects)}</p:childTnLst></p:cTn></p:par>')
            start += max(delay + dur for _, _, dur, delay in beat)
        body.append(f'<p:par><p:cTn id="{click_par}" fill="hold"><p:stCondLst>'
                    '<p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>'
                    f'{"".join(inner)}</p:childTnLst></p:cTn></p:par>')
    # build list: text-bearing shapes and charts; pictures, lines and groups have no entry
    tree = slide.shapes._spTree
    blds = []
    for spid in animated:
        el = tree.xpath(f'./*[./*[1]/p:cNvPr[@id="{spid}"]]')
        if len(el) != 1:
            raise ValueError(f'animated shape {spid} is not on the slide')
        el = el[0]
        if el.tag == qn('p:sp'):
            blds.append(f'<p:bldP spid="{spid}" grpId="0" animBg="1"/>')
        elif el.tag == qn('p:graphicFrame') and el.xpath('.//c:chart'):
            blds.append(f'<p:bldGraphic spid="{spid}" grpId="0"><p:bldAsOne/></p:bldGraphic>')
    xml = (f'<p:timing {NSDECL}><p:tnLst><p:par><p:cTn id="{root}" dur="indefinite" '
           f'restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek">'
           f'<p:cTn id="{seq}" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{"".join(body)}'
           '</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl>'
           '<p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" '
           'delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
           '</p:childTnLst></p:cTn></p:par></p:tnLst>'
           + (f'<p:bldLst>{"".join(blds)}</p:bldLst>' if blds else '') + '</p:timing>')
    return etree.fromstring(xml)


TRANSITIONS = {
    'fade': '<p:transition {ns} spd="med"><p:fade/></p:transition>',
    'wipe': '<p:transition {ns} spd="slow"><p:wipe dir="r"/></p:transition>',   # from the left
}


def set_transition_and_timing(slide, transition, clicks):
    sld = slide._element
    for tag in ('p:transition', 'p:timing'):
        for old in sld.findall(qn(tag)):
            sld.remove(old)
    anchor = sld.find(qn('p:clrMapOvr'))
    if anchor is None:
        anchor = sld.find(qn('p:cSld'))
    tr = etree.fromstring(TRANSITIONS[transition].format(ns=NSDECL))
    anchor.addnext(tr)
    if clicks:
        tr.addnext(timing_xml(slide, clicks))


# ---------------------------------------------------------------- speaker notes
def _note_para(body, runs, bullet=False, before=0, after=0):
    p = etree.SubElement(body, qn('a:p'))
    pPr = etree.SubElement(p, qn('a:pPr'), marL=str(int(Inches(0.25 if bullet else 0))),
                           indent=str(-int(Inches(0.2)) if bullet else 0))
    if before:
        etree.SubElement(etree.SubElement(pPr, qn('a:spcBef')), qn('a:spcPts'), val=str(before * 100))
    if after:
        etree.SubElement(etree.SubElement(pPr, qn('a:spcAft')), qn('a:spcPts'), val=str(after * 100))
    if bullet:
        etree.SubElement(etree.SubElement(pPr, qn('a:buClr')), qn('a:srgbClr'), val=NAVY)
        etree.SubElement(pPr, qn('a:buFont'), typeface='Arial')
        etree.SubElement(pPr, qn('a:buChar'), char='•')
    else:
        etree.SubElement(pPr, qn('a:buNone'))
    for t, o in runs:
        r = etree.SubElement(p, qn('a:r'))
        rPr = etree.SubElement(r, qn('a:rPr'), lang='en-IN', sz=str(int(o.get('size', 13) * 100)),
                               b='1' if o.get('bold') else '0', i='1' if o.get('italic') else '0',
                               dirty='0')
        etree.SubElement(etree.SubElement(rPr, qn('a:solidFill')), qn('a:srgbClr'),
                         val=o.get('color', INK))
        etree.SubElement(r, qn('a:t')).text = t


def mmss(sec):
    return f'{sec // 60}:{sec % 60:02d}'


def write_notes(slide, n, clicks, notes=None):
    """Formatted notes: a timing line, the key point, what to say as the slide opens, one CLICK
    cue per click with short bullets, and the lead-in to the next slide. notes is the deck's
    notes table, NOTES by default (build_final_deck.py passes its own)."""
    notes = NOTES if notes is None else notes
    spec = notes[n]
    if len(spec.get('clicks', [])) != len(clicks):
        raise SystemExit(f'slide {n}: {len(clicks)} clicks but {len(spec.get("clicks", []))} '
                         'CLICK cues in its notes')
    page = slide.notes_slide
    # on the printed notes page, a higher slide picture leaves the notes more room
    for ph in page.placeholders:
        kind = ph.placeholder_format.type
        if kind == PP_PLACEHOLDER.SLIDE_IMAGE:
            ph.left, ph.top, ph.width, ph.height = Inches(0.75), Inches(0.4), Inches(6), Inches(3.375)
        elif kind == PP_PLACEHOLDER.BODY:
            ph.left, ph.top, ph.width, ph.height = Inches(0.6), Inches(3.95), Inches(6.3), Inches(5.5)
    body = page.notes_text_frame._txBody
    for p in body.findall(qn('a:p')):
        body.remove(p)
    total = len(notes)
    done = sum(notes[k]['sec'] for k in notes if k <= n)
    grey = {'size': 11, 'color': NOTE_GREY}
    head = [(f'SLIDE {n} OF {total}', dict(grey, bold=True)),
            (f'   ·   about {mmss(spec["sec"])} on this slide   ·   finish by {mmss(done)}', grey)]
    if clicks:
        head.append((f'   ·   {len(clicks)} click{"s" if len(clicks) > 1 else ""}', grey))
    _note_para(body, head, after=4)
    _note_para(body, [('Key point   ', {'bold': True, 'size': 12, 'color': GOLD_TEXT}),
                      (spec['point'], {'bold': True})], after=6)
    if spec.get('open'):
        _note_para(body, [('AS THE SLIDE OPENS', {'bold': True, 'size': 11, 'color': NAVY})], before=6)
        for t in spec['open']:
            _note_para(body, parse_runs(t), bullet=True, after=1)
    for k, (cue, lines) in enumerate(spec.get('clicks', []), 1):
        _note_para(body, [(f'CLICK {k}', {'bold': True, 'size': 12, 'color': NAVY}),
                          (f'   {cue}', {'bold': True, 'size': 12})], before=6)
        for t in lines:
            _note_para(body, parse_runs(t), bullet=True, after=1)
    if spec.get('careful'):
        _note_para(body, [('Careful   ', {'bold': True, 'size': 12, 'color': 'B42318'}),
                          (spec['careful'], {'size': 13})], before=6)
    if spec.get('next'):
        _note_para(body, [('Into the next slide   ', {'bold': True, 'size': 12, 'color': NAVY}),
                          (spec['next'], {'italic': True})], before=6)


# ---------------------------------------------------------------- slide helpers
def slide_number_source(prs):
    for sh in prs.slides[1].placeholders:
        if sh.placeholder_format.type == PP_PLACEHOLDER.SLIDE_NUMBER:
            return sh._element
    raise SystemExit('the template agenda slide has no slide number')


def next_id(slide):
    return max(int(i) for i in slide.shapes._spTree.xpath('.//p:cNvPr/@id')) + 1


def finish(slide, n, sldnum=None, reveal=None, transition='fade'):
    """Slide number (copied from the template's agenda slide, so it keeps its field), notes,
    transition and click animations."""
    if sldnum is not None:
        el = copy.deepcopy(sldnum)
        el.xpath('./p:nvSpPr/p:cNvPr')[0].set('id', str(next_id(slide)))
        slide.shapes._spTree.append(el)
    clicks = reveal.clicks if reveal else []
    write_notes(slide, n, clicks)
    set_transition_and_timing(slide, transition, clicks)


def content_slide(prs, title, section, label):
    """A TITLE_ONLY slide: the title in the template's position and size, and a section label
    on the right that ties the slide to the agenda."""
    layout = [l for l in prs.slide_layouts if l.name == 'TITLE_ONLY'][0]
    s = prs.slides.add_slide(layout)
    t = s.shapes.title
    # same place as the template's agenda title; narrower so it never meets the label
    t.left, t.top, t.width, t.height = Emu(415600), Emu(491767), Inches(8.6), Emu(763500)
    r = t.text_frame.paragraphs[0].add_run()
    r.text = title
    r.font.size = Pt(24)
    text(s, 9.1, 0.72, X1 - 9.1, 0.36, [[(f'{section:02d}   ', {'color': GOLD}), (label.upper(), {})]],
         size=10.5, color=NAVY, bold=True, align='r', anchor='m', spacing=1.0, name='Section label')
    return s, Reveal(s)


# ---------------------------------------------------------------- the slides
def fill_title_slide(slide):
    title = [sh for sh in slide.placeholders if sh.placeholder_format.type == PP_PLACEHOLDER.CENTER_TITLE][0]
    p1, p2 = title.text_frame.paragraphs
    p1.runs[0].text = 'Software Engineering Intern – AI & Full-Stack Development'
    p2.runs[0].text = 'Navigate Human Resources Consultants, Ahmedabad  |  21 weeks'
    sub = [sh for sh in slide.placeholders if sh.placeholder_format.idx == 1][0]
    ps = sub.text_frame.paragraphs
    ps[0].runs[0].text = 'Abhimanyu Sharma (24112309), 5 BSc EA'
    # "Under the Guidance of" <br> [guide] <br> School of Sciences, ...
    p = ps[2]._p
    guide = copy.deepcopy(p.findall(qn('a:r'))[0])
    guide.find(qn('a:t')).text = 'Prof. Milan Chakraborty'
    guide.find(qn('a:rPr')).set('b', '1')
    p.findall(qn('a:br'))[0].addnext(guide)
    finish(slide, 1)


AGENDA = [
    ('About the Company',
     'Navigate HR, Ahmedabad: executive search and HR consulting'),
    ('Overview on the Internship: Start & End Date, Roles, Expectations, Work Mode',
     '13 July – 16 November 2026, remote; what was expected and delivered; 21 weeks of progress'),
    ('Assigned Project 1: Needle, an AI-enabled recruitment platform',
     'The problem, how it finds candidates, and how its cost fell without losing quality'),
    ('Assigned Project 2: navigatehr.in, Navigate Wisdom and loanswithppfs.com',
     'The live sites, and the problems that only the live server showed'),
    ('Feedback and Future Plans',
     "The industry mentor's feedback and the next steps"),
    ('Learning Outcomes - Experiences and Challenges',
     'Classroom to workplace; challenges, opportunities and learnings; contribution and growth'),
]


def fill_agenda(slide):
    body = [sh for sh in slide.placeholders if sh.placeholder_format.idx == 1][0]
    txBody = body.text_frame._txBody
    paras = txBody.findall(qn('a:p'))
    proto = copy.deepcopy(paras[1])          # a bullet item of the template
    for p in paras:
        txBody.remove(p)
    for i, (item, sub) in enumerate(AGENDA):
        p = copy.deepcopy(proto)
        p.find(qn('a:pPr')).find(qn('a:spcBef'))[0].set('val', '0' if i == 0 else '1900')
        p.find(qn('a:r')).find(qn('a:t')).text = item
        txBody.append(p)
        q = copy.deepcopy(proto)
        qPr = q.find(qn('a:pPr'))
        qPr.set('indent', '0')
        qPr.find(qn('a:spcBef'))[0].set('val', '300')
        for tag in ('a:buSzPts', 'a:buChar'):
            qPr.remove(qPr.find(qn(tag)))
        etree.SubElement(qPr, qn('a:buNone'))
        r = q.find(qn('a:r'))
        r.find(qn('a:t')).text = tidy(sub)
        rPr = r.find(qn('a:rPr'))
        rPr.set('sz', '1300')
        etree.SubElement(etree.SubElement(rPr, qn('a:solidFill')), qn('a:srgbClr'), val=MUTED)
        q.find(qn('a:endParaRPr')).set('sz', '1300')
        txBody.append(q)
    finish(slide, 2)


def s_company(prs, sn):
    s, r = content_slide(prs, 'Navigate HR: Executive Search, Ahmedabad', 1, 'About the Company')
    lw = 5.8
    text(s, X0, Y0, lw, 1.3, 'An Ahmedabad HR consultancy focused on executive search, people '
         'operations and intelligent HR solutions for high-growth organisations.', size=17)
    reasons = ['Few suitable people exist for senior and specialised roles.',
               'The best candidates are often not looking for a change.',
               'A wrong hire is costly, so quality matters more than volume.']
    with r.click(stagger=450):
        kicker(s, X0, 2.74, lw, 'Why executive search is hard')
        for i, t in enumerate(reasons):
            numbered(s, X0, 3.08 + i * 0.72, lw, 0.64, i + 1, t, size=15, anchor='m')
    with r.click():
        g = group(s, 'Takeaway')
        line(g, X0, 5.4, X0 + lw, 5.4)
        text(g, X0, 5.52, lw, 1.1, 'Technology helps when consultants can review more '
             'information in less time, while the final judgement stays with them.', size=16,
             italic=True, color=NAVY)
    # right: the company's own website, and who is who
    x = 6.95
    rw = X1 - x
    _, ph = screenshot(s, 'deck_navigatehr_ai_solutions.jpg', x, Y0, rw, crop=(0, 0, 0, 0.075),
                       descr='The AI Solutions section of navigatehr.in, the website of Navigate HR')
    text(s, x, Y0 + ph + 0.05, rw, 0.3, "navigatehr.in, the company's website, which I redesigned "
         'and built (slide 10)', size=10.5, color=MUTED)
    facts = [('Mentor', 'Mr. Ashish Sharma, Managing Director; I reported to him directly'),
             ('Platform', 'Needle, an internal AI-enabled recruitment platform (confidential)'),
             ('Websites', 'navigatehr.in with its Navigate Wisdom blog; loanswithppfs.com for '
                          'Loans with PPFS')]
    for i, (k, v) in enumerate(facts):
        y = 5.0 + i * 0.56
        line(s, x, y, X1, y)
        kicker(s, x, y + 0.14, 1.2, k)
        text(s, x + 1.25, y + 0.04, rw - 1.25, 0.5, v, size=12, anchor='m')
    finish(s, 3, sn, r, 'wipe')


def s_overview(prs, sn):
    s, r = content_slide(prs, 'Overview: Dates, Role and Work Mode', 2, 'Overview on the Internship')
    kicker(s, X0, Y0, 6, 'Start and end date')
    text(s, X0, 1.8, 9, 0.7, '13 July – 16 November 2026', size=36, bold=True, color=NAVY, font=DISPLAY)
    # a bar drawn to scale, from the start of the website work to the end of the internship
    d0, d1 = date(2026, 6, 22), date(2026, 11, 16)

    def at(d):
        return X0 + (d - d0).days * W / (d1 - d0).days

    by, bh = 2.72, 0.38
    box(s, X0, by, W, bh, fill=TRACK, name='Bar: 22 June to 16 November')

    def tick(when, desc, d, right=False):
        g = group(s, f'Date: {when}')
        x = at(d)
        line(g, x, by + bh, x, by + bh + 0.16, color=NAVY, width=1)
        tw = 2.3
        text(g, x - tw if right else x, by + bh + 0.2, tw, 0.65,
             [{'runs': when, 'font': DISPLAY, 'size': 16, 'bold': True, 'color': NAVY},
              {'runs': desc, 'size': 11, 'color': MUTED}], align='r' if right else 'l')

    with r.click(effect='wipe', dur=500):
        label_box(s, at(d0), by, at(date(2026, 7, 13)) - at(d0), bh, RULE, 'Website work', INK, size=11)
    with r.then():
        tick('22 June', 'website work begins', d0)
    with r.then(effect='wipe', dur=600):
        label_box(s, at(date(2026, 7, 13)), by, at(date(2026, 8, 17)) - at(date(2026, 7, 13)), bh,
                  NAVY, 'Initial term', WHITE, size=11.5)
    with r.then(stagger=150):
        tick('13 July', 'internship begins', date(2026, 7, 13))
        tick('16 August', 'initial term ends', date(2026, 8, 16))
    with r.click(effect='wipe', dur=900):
        label_box(s, at(date(2026, 8, 17)), by, X1 - at(date(2026, 8, 17)), bh, GOLD,
                  'Extended by the company for three months', NAVY, size=11.5)
    with r.then():
        tick('16 November', 'internship ends', d1, right=True)
    cols = [
        ('Role', 'Software Engineering Intern',
         'AI & Full-Stack Development, reporting directly to the Managing Director, '
         'Mr. Ashish Sharma, my industry mentor'),
        ('Work mode', 'Remote, from home',
         'At least 45 hours a week during the extension, alongside classes, and available in '
         'working hours for calls, reviews and client requirements'),
        ('Work allotted', 'Three projects',
         [{'runs': '**Needle:** end-to-end ownership, and its live pilot', 'bullet': NAVY},
          {'runs': '**navigatehr.in** and its Navigate Wisdom blog', 'bullet': NAVY},
          {'runs': '**loanswithppfs.com** for Loans with PPFS', 'bullet': NAVY}]),
    ]
    cw, gap = 3.65, 0.6
    with r.click(stagger=500):
        for i, (label, value, detail) in enumerate(cols):
            x = X0 + i * (cw + gap)
            g = group(s, f'Column: {label}')
            if i:
                line(g, x - gap / 2, 4.3, x - gap / 2, 6.55)
            kicker(g, x, 4.3, cw, label)
            text(g, x, 4.6, cw, 0.42, value, size=18, bold=True, color=NAVY)
            text(g, x, 5.12, cw, 1.5, detail, size=13, after=4, indent=0.2)
    finish(s, 4, sn, r, 'wipe')


def s_role(prs, sn):
    s, r = content_slide(prs, 'What Was Expected, and What I Delivered', 2, 'Overview on the Internship')
    lw, rx = 5.25, 6.6
    rw = X1 - rx
    kicker(s, X0, Y0, lw, 'What the role expected', color=MUTED)
    kicker(s, rx, Y0, rw, 'What I delivered')
    rows = [
        ('Test every change before release',
         'Every change checked against a **fixed reference set**, and made reversible'),
        ("Bring Needle's running cost to an everyday level",
         'AI cost down from about ₹1.5 lakh to **about ₹2,500 a month**'),
        ('Keep design decisions documented',
         'A **numbered decision log**, and handover notes at the end'),
        ('Keep both websites up: content, forms, hosting, uptime',
         'navigatehr.in **live on 5 July 2026**; both sites maintained to 16 November'),
        ('At least 45 hours a week, reachable in working hours',
         'Needle from prototype to **real users in two weeks**: live pilot from 24 July'),
        ('Keep company and candidate data confidential',
         '**Login-based access**, so only authorised recruiters reach the platform and its data'),
    ]
    y0, rh = 1.92, 0.7
    for i, (expected, _) in enumerate(rows):
        y = y0 + i * rh
        line(s, X0, y, X1, y)
        text(s, X0, y, lw, rh, expected, size=15, anchor='m')
    line(s, X0, y0 + len(rows) * rh, X1, y0 + len(rows) * rh)

    def delivered(i):
        y = y0 + i * rh
        g = group(s, f'Delivered {i + 1}')
        line(g, X0 + lw + 0.2, y + rh / 2, rx - 0.2, y + rh / 2, color=GOLD, width=1.5)
        text(g, rx, y, rw, rh, rows[i][1], size=15, color=NAVY, anchor='m')

    with r.click(stagger=450):
        for i in range(3):
            delivered(i)
    with r.click(stagger=450):
        for i in range(3, 6):
            delivered(i)
    with r.click():
        text(s, X0, 6.22, W, 0.5, [[('Outcome:  ', {'bold': True, 'color': GOLD_TEXT}),
                                     ("the company recorded the results in its letter of 28 July "
                                      '2026, and extended the internship by three months.', {})]],
             size=15, anchor='m')
    finish(s, 5, sn, r)


def s_timeline(prs, sn):
    s, r = content_slide(prs, 'Progress: 21 Weeks in Six Phases', 2, 'Overview on the Internship')
    wk = W / 21
    ly, lh = 3.95, 0.16
    phases = [
        (1, 3, '22 Jun – 12 Jul', 'Websites',
         ['navigatehr.in redesigned', 'Navigate Wisdom connected', 'loanswithppfs.com built'],
         '5 July: navigatehr.in live'),
        (4, 5, '13 – 26 Jul', 'Needle: build and pilot',
         ['Streamlit résumé matcher', 'Reference set, decision log', 'Two-stage pipeline, production app'],
         '24 July: live pilot begins'),
        (6, 8, '27 Jul – 16 Aug', 'Pilot and interface rework',
         ['Bugs from real use fixed', 'Screens reworked, round by round', 'Newer model tested first'],
         '16 August: initial term ends'),
        (9, 12, '17 Aug – 13 Sep', 'Extension: pilot features',
         ['Features the pilot asked for', 'Cost review from real usage', 'Memory data files begun'],
         '17 August: extension begins'),
        (13, 17, '14 Sep – 18 Oct', 'Cost reduction',
         ['BM25 and vector hybrid retrieval', 'Storage and indexing reworked',
          'Quality checked at every step'],
         '≈ 98% lower AI running cost'),
        (18, 21, '19 Oct – 16 Nov', 'Consolidation',
         ['Pilot close supported', 'Platform stabilised', 'Documentation, handover'],
         '16 November: internship ends'),
    ]
    box(s, X0, ly, W, lh, fill=TRACK, name='Track: 21 weeks')
    starts = [X0 + (a - 1) * wk for a, *_ in phases]
    for i, (a, b, dates, head, items, milestone) in enumerate(phases):
        x, w = starts[i], (b - a + 1) * wk
        gold = i == 4
        up = i % 2 == 0
        nxt = starts[i + 2] if i + 2 < len(starts) else X1 + 0.14
        tw = min(nxt - x - 0.3, 3.8)
        with r.click(effect='wipe', dur=600):
            box(s, x + (0.03 if i else 0), ly, w - (0.03 if i else 0), lh, fill=GOLD if gold else NAVY,
                name=f'Segment: weeks {a}–{b}')
        with r.then(dur=450):
            g = group(s, f'Phase {i + 1}: {head}')
            paras = [{'runs': f'WEEKS {a}–{b}', 'size': 10.5, 'bold': True, 'color': GOLD_TEXT,
                      'spacing': 1.0},
                     {'runs': dates, 'size': 11, 'color': MUTED, 'after': 3},
                     {'runs': head, 'size': 15, 'bold': True, 'color': NAVY, 'after': 3}]
            paras += [{'runs': t, 'size': 12, 'after': 1} for t in items]
            paras.append({'runs': milestone, 'size': 12, 'bold': True, 'before': 5,
                          'color': GOLD_TEXT if gold else NAVY})
            if up:
                line(g, x + 0.04, 1.75, x + 0.04, ly, color=GOLD if gold else RULE, width=1)
                text(g, x + 0.16, 1.5, tw, 2.3, paras, anchor='b')
            else:
                line(g, x + 0.04, ly + lh, x + 0.04, 6.45, color=GOLD if gold else RULE, width=1)
                text(g, x + 0.16, 4.3, tw, 2.4, paras)
    finish(s, 6, sn, r)


def s_needle_problem(prs, sn):
    s, r = content_slide(prs, 'Needle: Problem and Objectives', 3, 'Assigned Project 1')
    lw = 6.1
    kicker(s, X0, Y0, lw, 'Starting point, 13 July 2026')
    text(s, X0, 1.86, lw, 1.0, "Needle is the company's internal platform that helps its "
         'recruiters find suitable candidates for a role more quickly. It began as a Streamlit '
         'prototype of a résumé matcher.', size=14)
    with r.click():
        g = group(s, 'Problem statement')
        kicker(g, X0, 3.0, lw, 'Problem statement')
        text(g, X0, 3.32, lw, 1.65, "Develop Needle so that it supports the firm's recruiters "
             'reliably and responsibly, at a running cost suitable for everyday use, with final '
             'decisions left to people.', size=20, color=NAVY)
    with r.click(stagger=400):
        kicker(s, X0, 5.2, lw, 'Human in the loop', color=MUTED)
        loop = [('AI suggests', 1.25, False), ('Recruiter decides', 1.95, True),
                ('Outcomes fed back', 2.05, False)]
        x = X0
        for i, (word, w, key) in enumerate(loop):
            g = group(s, f'Loop: {word}')
            if i:
                arrow(g, x - 0.42, 5.72, x - 0.1, 5.72, color=MUTED, width=1.5)
            text(g, x, 5.52, w, 0.4, word, size=15, bold=key, color=NAVY if key else INK, anchor='m')
            if key:
                line(g, x, 5.95, x + w - 0.12, 5.95, color=GOLD, width=2.5)
            x += w + 0.5
    with r.then(delay=100):
        text(s, X0, 6.12, lw, 0.5, 'Needle shortens the first reading of profiles; decisions '
             'about candidates stay with people.', size=12, color=MUTED)
    x = 7.15
    rw = X1 - x
    objectives = [
        'Help recruiters handle more work in the same time, rather than replace them',
        "Improve the quality and consistency of the platform's results",
        'Bring the running cost down to a level suitable for everyday use',
        'Move from an early prototype to a secured production version, and support its live pilot',
        'Follow sound testing and documentation practices throughout',
    ]
    with r.click(stagger=300):
        kicker(s, x, Y0, rw, 'Objectives')
        for i, t in enumerate(objectives):
            y = 1.92 + i * 0.95
            g = group(s, f'Objective {i + 1}')
            if i:
                line(g, x, y - 0.08, X1, y - 0.08)
            numbered(g, x, y, rw, 0.8, i + 1, t, size=14, num_color=GOLD_TEXT, anchor='m')
    finish(s, 7, sn, r, 'wipe')


def s_needle_pipeline(prs, sn):
    s, r = content_slide(prs, 'How Needle Finds Candidates', 3, 'Assigned Project 1')
    bw = 2.05
    gap = (W - 5 * bw) / 4
    xs = [X0 + i * (bw + gap) for i in range(5)]
    cy = 3.38                                  # boxes are centred on this line
    steps = [  # name, what it does, height (how much candidate data the step handles), style
        ('Job description', 'The recruiter describes the role', 1.35, 'input'),
        ('Memory data files', 'Compact candidate records, pre-processed once', 2.6, 'pool'),
        ('Hybrid retrieval', 'BM25 keywords + vector search for meaning, over the whole pool', 2.6, 'pool'),
        ('Language model', 'Ranks only the shortlist, through the Gemini API', 1.65, 'pool'),
        ('Recruiter decides', 'The final call stays with people', 1.1, 'person'),
    ]

    def step(i):
        name, what, h, kind = steps[i]
        x, y = xs[i], cy - h / 2
        g = group(s, f'Step {i + 1}: {name}')
        if i:
            arrow(g, x - gap + 0.07, cy, x - 0.07, cy, color=NAVY, width=2)
        fill = {'input': WHITE, 'pool': TINT, 'person': NAVY}[kind]
        box(g, x, y, bw, h, fill=fill, line=NAVY if kind == 'input' else None, line_w=1.25,
            name=f'Box: {name}')
        dark = kind == 'person'
        text(g, x + 0.08, y, bw - 0.16, h,
             [{'runs': name, 'bold': True, 'size': 14, 'color': GOLD if dark else NAVY, 'after': 3},
              {'runs': what, 'size': 12, 'color': WHITE if dark else INK}],
             align='c', anchor='m')

    def bracket(a, b, stage, what):
        g = group(s, f'{stage}')
        x1, x2 = xs[a], xs[b] + bw
        text(g, x1 - 0.2, 1.42, x2 - x1 + 0.4, 0.42,
             [{'runs': stage, 'bold': True, 'color': NAVY, 'spacing': 1.0}, what],
             size=10.5, color=MUTED, align='c')
        line(g, x1, 1.86, x2, 1.86, color=GOLD, width=2.5)

    with r.click():
        step(0)
    with r.click(stagger=350):
        step(1)
        step(2)
        bracket(1, 2, 'STAGE 1', 'Ranks the whole pool cheaply')
    with r.then():
        text(s, X0, 4.74, W, 0.3, 'Box height: how much candidate data each step handles',
             size=10.5, color=MUTED, italic=True, align='c')
    with r.click(stagger=350):
        step(3)
        bracket(3, 3, 'STAGE 2', 'AI on the shortlist only')
    with r.click():
        step(4)
    notes = [
        ('Keywords and meaning', 'BM25, a classical keyword-ranking method, catches exact skills '
                                 'and keywords; vector search captures overall meaning.'),
        ('Process once, reuse', 'Profiles are pre-processed into memory data files and stored '
                                'once, so they are not processed again for every search.'),
        ('Tested before adopted', 'Every change was checked against a fixed reference set of '
                                  'roles and suitable candidates before it was adopted.'),
    ]
    cw, cg = 3.75, 0.45
    with r.click(stagger=400):
        for i, (head, body) in enumerate(notes):
            x = X0 + i * (cw + cg)
            g = group(s, f'Design choice: {head}')
            if i:
                line(g, x - cg / 2, 5.3, x - cg / 2, 6.6)
            text(g, x, 5.25, cw, 1.4, [{'runs': head, 'bold': True, 'size': 14.5, 'color': NAVY,
                                        'after': 4}, body], size=13)
    finish(s, 8, sn, r)


def s_needle_results(prs, sn):
    s, r = content_slide(prs, 'Needle: Lower Cost, Same Quality', 3, 'Assigned Project 1')
    lw = 6.8
    text(s, X0, Y0, lw, 0.35, 'Monthly AI running cost of Needle', size=14, bold=True, color=NAVY)
    text(s, X0, 1.9, lw, 0.3, 'Measured from real usage', size=11.5, color=MUTED)
    cd = CategoryChartData()
    cd.categories = ['Week 4: first approach', 'Week 17: hybrid retrieval']
    cd.add_series('Monthly AI running cost (₹)', (150000, 2500))
    with r.click(effect='wipe', dur=1200):
        gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(X0), Inches(2.25), Inches(lw),
                                Inches(2.5), cd)
    gf.name = 'Chart: monthly AI running cost'
    gf._element.nvGraphicFramePr.cNvPr.set(
        'descr', 'Bar chart: monthly AI running cost fell from about 1.5 lakh rupees in week 4 '
                 'to about 2,500 rupees in week 17.')
    ch = gf.chart
    ch.has_legend = False
    ch.has_title = False
    ch.font.name = FONT
    ch.font.size = Pt(12)
    ch.font.color.rgb = rgb(INK)
    plot = ch.plots[0]
    plot.gap_width = 55
    plot.vary_by_categories = False
    ser = plot.series[0]
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = rgb(NAVY)
    p1 = ser.points[1]
    p1.format.fill.solid()
    p1.format.fill.fore_color.rgb = rgb(GOLD)
    for i, lab in enumerate(['about ₹1.5 lakh', 'about ₹2,500']):
        dl = ser.points[i].data_label
        dl.has_text_frame = True
        dl.text_frame.text = lab
        dl.position = XL_LABEL_POSITION.OUTSIDE_END
        dl.text_frame._txBody.find(qn('a:bodyPr')).set('wrap', 'none')   # one line
        for run in dl.text_frame.paragraphs[0].runs:
            style_run(run, 14, INK, bold=True)
    va = ch.value_axis
    va.minimum_scale, va.maximum_scale = 0, 215000
    va.has_major_gridlines = va.has_minor_gridlines = False
    va.visible = False
    ca = ch.category_axis
    ca.reverse_order = True
    ca.major_tick_mark = XL_TICK_MARK.NONE
    ca.format.line.color.rgb = rgb(RULE)
    ca.tick_labels.font.size = Pt(12)
    ca.tick_labels.font.color.rgb = rgb(INK)

    x = 7.85
    rw = X1 - x
    with r.click(effect='rise', dur=700):
        g = group(s, 'Result: about 98% lower')
        text(g, x, 1.4, rw, 1.15, '≈ 98%', size=66, bold=True, color=NAVY, font=DISPLAY, anchor='b')
        text(g, x, 2.6, rw, 0.95, 'lower monthly AI cost, while still matching against the whole '
             'candidate database', size=14)
    steps = [('Week 4', 'The language model reads every résumé'),
             ('Week 5', 'Two-stage pipeline: the AI ranks only a shortlist'),
             ('Weeks 12–17', 'Memory data files with BM25 and vector search')]
    sw, sg = 1.95, 0.475
    with r.click(stagger=600):
        for i, (when, what) in enumerate(steps):
            sx = X0 + i * (sw + sg)
            g = group(s, f'Cost step: {when}')
            if i:
                arrow(g, sx - sg + 0.08, 5.55, sx - 0.1, 5.55, color=NAVY, width=1.75)
            line(g, sx, 5.1, sx + sw, 5.1, color=NAVY, width=1.5)
            text(g, sx, 5.2, sw, 1.45, [{'runs': when, 'bold': True, 'size': 13, 'color': NAVY,
                                         'after': 3}, what], size=13)
            if i == 1:
                g2 = group(s, 'Result: more than 95% less compute per search')
                line(g2, x, 3.7, X1, 3.7)
                text(g2, x, 3.8, 2.0, 0.95, '> 95%', size=44, bold=True, color=NAVY, font=DISPLAY,
                     anchor='m')
                text(g2, x + 2.05, 3.8, rw - 2.05, 0.95, 'less compute per search in week 5, '
                     "recorded in the company's letter of 28 July 2026", size=12.5, anchor='m')
    with r.click():
        g = group(s, 'Quality guard')
        line(g, x, 5.1, X1, 5.1, color=GOLD, width=1.5)
        text(g, x, 5.2, rw, 1.45, [{'runs': 'Quality guard', 'bold': True, 'size': 13,
                                    'color': GOLD_TEXT, 'after': 3},
                                   'The condition was no loss in the quality of results, so every '
                                   'step was checked against the reference set.'], size=13)
    finish(s, 9, sn, r)


def s_websites(prs, sn):
    s, r = content_slide(prs, 'Websites: Design to Launch', 4, 'Assigned Project 2')
    sw, sg = 3.85, 0.3
    sites = [
        ('a2_1_navigatehr_home.jpg', 'navigatehr.in', 'Corporate website of Navigate HR',
         'Designed in Figma, built in React: an editorial, magazine-style layout in the brand\'s '
         'four colours', 'Live since 5 July 2026'),
        ('a2_2_navigate_wisdom.jpg', 'Navigate Wisdom', 'Editorial blog of Navigate HR',
         "Staff write in WordPress; articles appear in the site's own design, with real comments "
         'and reactions', 'Live by 4 July 2026'),
        ('a2_3_loanswithppfs_home.jpg', 'loanswithppfs.com', 'Website of Loans with PPFS',
         'A loan facilitation business in Gujarat with bank tie-ups; same design and review cycle',
         'Maintained to 16 November 2026'),
    ]
    for i, (shot, name, sub, what, status) in enumerate(sites):
        x = X0 + i * (sw + sg)
        with r.click(effect='rise', dur=600):
            g = group(s, f'Site: {name}')
            _, ph = screenshot(g, shot, x, 1.45, sw, descr=f'Home page of {name}, 4 December 2026')
            text(g, x, 1.45 + ph + 0.12, sw, 1.62,
                 [{'runs': name, 'bold': True, 'size': 15, 'color': NAVY},
                  {'runs': sub, 'size': 11, 'color': MUTED, 'after': 4},
                  {'runs': what, 'size': 12, 'after': 4},
                  {'runs': status, 'size': 12, 'bold': True, 'color': GOLD_TEXT}])
    flow = [('Staff write in WordPress', 'wisdom.navigatehr.in'),
            ('WordPress REST API', 'serves the articles as data'),
            ('React website', 'navigatehr.in/navigate-wisdom'),
            ('Readers', "the site's own design, with comments and reactions")]
    fw = 2.55
    fg = (W - 4 * fw) / 3
    with r.click(stagger=350):
        kicker(s, X0, 5.33, W, 'How the blog works: headless WordPress', color=MUTED)
        for i, (head, sub) in enumerate(flow):
            x = X0 + i * (fw + fg)
            g = group(s, f'Blog flow: {head}')
            if i:
                arrow(g, x - fg + 0.1, 6.02, x - 0.12, 6.02, color=NAVY, width=1.75)
            line(g, x, 5.68, x + fw, 5.68, color=NAVY if i < 3 else GOLD, width=1.5)
            text(g, x, 5.76, fw, 0.9, [{'runs': head, 'bold': True, 'size': 13, 'color': NAVY,
                                        'after': 1}, {'runs': sub, 'size': 11.5, 'color': MUTED}])
    finish(s, 10, sn, r, 'wipe')


def s_debugging(prs, sn):
    s, r = content_slide(prs, 'Websites: What Only the Live Server Showed', 4, 'Assigned Project 2')
    text(s, X0, 1.45, 8.6, 0.45, 'Each of these appeared only on the live server, and each was '
         'traced to its cause.', size=14)
    cols = [(X0 + 0.5, 2.4, 'Symptom'), (3.65, 3.4, 'Cause'), (7.25, 1.95, 'Outcome')]
    for x, w, label in cols:
        kicker(s, x, 2.08, w, label, color=MUTED)
    rows = [
        ('Enquiry form failed',
         "A validation pattern (regular expression) did not compile on the server's newer PHP 8.4",
         'Fixed'),
        ('Form seemed to hang', "The server's mail function took about 20 seconds to respond",
         'Fixed'),
        ('Genuine enquiries rejected as spam',
         'Browser autofill filled the hidden anti-spam (honeypot) field', 'Fixed; form confirmed '
         'working end to end'),
        ('Later: blog editor and image picker stopped working',
         "A Content Security Policy header in the main site's .htaccess also applied to the "
         'WordPress admin area', 'Fix specified: limit the policy to the public site'),
    ]
    y0, rh = 2.4, 0.9
    for i in range(len(rows) + 1):
        line(s, X0, y0 + i * rh, 9.15, y0 + i * rh)
    for i, (symptom, cause, outcome) in enumerate(rows):
        y = y0 + i * rh
        with r.click():
            g = group(s, f'Problem {i + 1}')
            text(g, X0, y, 0.45, rh, str(i + 1), size=24, bold=True, color=GOLD_TEXT, font=DISPLAY,
                 anchor='m')
            text(g, cols[0][0], y, cols[0][1], rh, symptom, size=13.5, bold=True, anchor='m')
        with r.then(delay=250):
            text(s, cols[1][0], y, cols[1][1], rh, cause, size=12.5, anchor='m')
        with r.then(delay=250):
            text(s, cols[2][0], y, cols[2][1], rh, outcome, size=12.5, bold=True, color=NAVY, anchor='m')
    with r.click():
        text(s, X0, 6.12, 8.6, 0.58, [[('Lesson:  ', {'bold': True, 'color': GOLD_TEXT}),
                                       ('problems came from unexpected places, a server setting or '
                                        'a browser feature; solving them took patience and a '
                                        'methodical approach.', {})]], size=13, anchor='m')
    # the form itself, as it is on the live site
    x = 9.5
    _, ph = screenshot(s, 'deck_navigatehr_enquiry_form.jpg', x, 1.5, X1 - x,
                       crop=(0.445, 0.088, 0.127, 0.146),
                       descr='The enquiry form on navigatehr.in, 4 December 2026')
    text(s, x, 1.5 + ph + 0.06, X1 - x, 0.5, 'The enquiry form on navigatehr.in, '
         '4 December 2026', size=10.5, color=MUTED)
    finish(s, 11, sn, r)


def s_feedback(prs, sn):
    s, r = content_slide(prs, 'Feedback and Future Plans', 5, 'Feedback and Future Plans')
    lw = 6.2
    kicker(s, X0, Y0, lw, 'From the industry mentor')
    text(s, X0, 1.82, lw, 0.3, 'Mr. Ashish Sharma, Managing Director', size=12, color=MUTED)
    feedback = [
        ('Reviewed every website section himself',
         'and asked for redesigns until each matched his vision for the brand'),
        ('Judged Needle on real hiring work',
         'through a three-month live pilot from 24 July 2026'),
        ('Put the results in writing',
         "the company's letter of 28 July 2026 recorded the two-stage pipeline, the saving of "
         'more than 95% per search and the production launch'),
        ('Set the bar for the cost work',
         'no loss in the quality of results; and he extended the internship by three months'),
    ]

    def item(i):
        head, body = feedback[i]
        y = 2.28 + i * 1.1
        g = group(s, f'Feedback {i + 1}')
        line(g, X0, y, X0 + lw, y)
        text(g, X0, y + 0.1, lw, 0.95, [{'runs': head, 'bold': True, 'size': 15, 'color': NAVY,
                                         'after': 2}, body], size=13)

    with r.click(stagger=450):
        item(0)
        item(1)
    with r.click(stagger=450):
        item(2)
        item(3)
    x = 7.3
    rw = X1 - x
    plans = [
        # "e-mail" is kept away from a line end, where the hyphen would break it
        ('Needle', 'Complete the pilot evaluation, then build what it requested, such as e-mail '
                   'integration'),
        ('Responsible AI', "Periodic bias and fairness reviews of Needle's suggestions"),
        ('Data protection', 'Consent, retention and deletion practices under the DPDP Act, 2023'),
        ('Websites', 'Better performance, accessibility and search visibility'),
        ('My direction', 'A career in machine learning engineering, data analysis and software '
                         'engineering'),
    ]
    with r.click(stagger=300):
        g = group(s, 'Future plans: heading')
        kicker(g, x, Y0, rw, 'What comes next')
        text(g, x, 1.82, rw, 0.3, "Subject to the company's priorities", size=12, color=MUTED)
        for i, (k, v) in enumerate(plans):
            y = 2.28 + i * 0.87
            g = group(s, f'Plan: {k}')
            line(g, x, y, X1, y)
            kicker(g, x, y + 0.13, 1.7, k)
            text(g, x + 1.75, y + 0.06, rw - 1.75, 0.76, v, size=13)
    finish(s, 12, sn, r, 'wipe')


def s_classroom(prs, sn):
    s, r = content_slide(prs, 'Classroom to Workplace', 6, 'Learning Outcomes')
    kicker(s, X0, 1.45, W, 'The link that mattered most')
    text(s, X0, 1.74, W, 0.55, 'Usage-priced AI is a variable cost, so the architecture decides '
         'the running cost.', size=20, color=NAVY)
    cols = [(X0, 3.4, 'What I studied'), (4.2, 4.4, 'Where I used it at Navigate HR'),
            (8.85, X1 - 8.85, 'What it taught me')]
    for x, w, label in cols:
        kicker(s, x, 2.58, w, label, color=MUTED)
    rows = [
        ('Fixed, variable, marginal and average cost',
         "Bringing Needle's AI cost from about ₹1.5 lakh to about ₹2,500 a month",
         'A feature that works technically must also make economic sense'),
        ('Measurement and descriptive statistics',
         'Measuring cost and results from real use, not estimates',
         'Measured figures replace assumptions'),
        ('Controlled comparison and experimental design',
         'Testing changes against a fixed reference set; the live pilot',
         'Holding inputs constant isolates the effect of a change'),
        ('Model evaluation', 'Deciding whether a newer AI model version should be adopted',
         'Quality has to be demonstrated, not assumed'),
        ('Programming, data handling and databases', 'Building features on real-world data',
         'Production code needs error handling, logging and reproducibility'),
        ('Ethics and data protection', 'Handling confidential and personal data from résumés',
         'Responsible AI is a design requirement, not an afterthought'),
    ]
    y0, rh = 2.9, 0.62
    line(s, X0, y0, X1, y0)

    def row(i):
        y = y0 + i * rh
        g = group(s, f'Row {i + 1}: {rows[i][0]}')
        for (x, w, _), t, fmt in zip(cols, rows[i], ({'bold': True, 'color': NAVY, 'size': 13},
                                                     {}, {'italic': True})):
            text(g, x, y, w - 0.2, rh, t, size=fmt.get('size', 12.5), bold=fmt.get('bold', False),
                 italic=fmt.get('italic', False), color=fmt.get('color', INK), anchor='m')
        line(g, X0, y + rh, X1, y + rh)

    for a in (0, 2, 4):
        with r.click(stagger=400):
            row(a)
            row(a + 1)
    finish(s, 13, sn, r, 'wipe')


def s_learnings(prs, sn):
    s, r = content_slide(prs, 'Challenges, Opportunities and Learnings', 6, 'Learning Outcomes')
    cw, cg = 3.75, 0.45
    cols = [
        ('Challenges', 'Three live systems at once: a change in one could not break another', [
            'At least 45 hours a week from home, alongside classes',
            'Requirements arriving as calls, messages and voice notes',
            "Late-night redesign rounds until the mentor's vision was met",
            'Back-end work with nothing visible to show',
            'Confidentiality limits on what could be shared']),
        ('Opportunities', 'End-to-end ownership of an AI platform in a live pilot', [
            'Two public websites, from design to launch',
            'Working directly with the Managing Director',
            'Hands-on AI product development, full-stack engineering and client work',
            'An internship extended by three months']),
        ('Learnings', 'Ownership: test before release, watch after it, fix quickly', [
            'Reliability and communication matter as much as technical skill',
            'Document decisions so the reasoning is not lost',
            'Debug methodically: problems came from a server setting or a browser feature',
            'Present AI as helping recruiters do more, not replacing them']),
    ]
    for i, (label, lead, items) in enumerate(cols):
        x = X0 + i * (cw + cg)
        with r.click():
            g = group(s, f'Column: {label}')
            if i:
                line(g, x - cg / 2, Y0, x - cg / 2, 6.6)
            kicker(g, x, Y0, cw, label)
            text(g, x, 1.88, cw, 1.2, lead, size=17, bold=True, color=NAVY)
            line(g, x, 3.15, x + 0.6, 3.15, color=GOLD, width=2)
            text(g, x, 3.32, cw, 3.3, items, size=13, after=9, bullet=NAVY, indent=0.2)
    finish(s, 14, sn, r)


def s_contribution(prs, sn):
    s, r = content_slide(prs, 'My Contribution to the Objectives', 6, 'Learning Outcomes')
    text(s, X0, 1.45, 7.5, 0.4, 'Measured against the objectives on slide 7, and the websites',
         size=13, color=MUTED, anchor='m')
    cols = [(X0, 2.45, 'Objective'), (3.25, 4.6, 'What I contributed'), (7.95, 3.6, 'Result'),
            (11.59, X1 - 11.59, 'Status')]
    for x, w, label in cols:
        kicker(s, x, 1.94, w, label, color=MUTED)
    rows = [
        ('Everyday running cost', 'Memory data files, BM25 and vector hybrid retrieval, and '
         'reworked storage and indexing', 'About ₹1.5 lakh to about ₹2,500 a month', 'Delivered'),
        ('Quality and consistency', 'Built a fixed reference set; reworked logic that did not give '
         'optimal results; tested the newer model version first', 'More consistent results',
         'Delivered'),
        ('Prototype to production', 'Production web app on MongoDB with login-based access',
         'Live since 24 July 2026', 'Delivered'),
        ('Testing and documentation', 'Reversible changes, a numbered decision log and handover '
         'notes', 'Design reasoning kept for the company', 'Delivered'),
        ('Websites (allotted project)', 'Designed, built and launched navigatehr.in and Navigate '
         'Wisdom; developed loanswithppfs.com', 'Live; maintained until 16 November 2026',
         'Delivered'),
        ('More work in the same time', 'Took Needle from a Streamlit prototype to a production web '
         'app used in a live pilot', 'In pilot since 24 July 2026; its effect on hiring is still '
         'to be evaluated', 'In pilot'),
    ]
    y0, rh = 2.24, 0.74
    line(s, X0, y0, X1, y0)

    def row(i):
        y = y0 + i * rh
        obj, did, res, status = rows[i]
        g = group(s, f'Objective: {obj}')
        text(g, cols[0][0], y, cols[0][1] - 0.15, rh, obj, size=13, bold=True, color=NAVY, anchor='m')
        text(g, cols[1][0], y, cols[1][1] - 0.2, rh, did, size=12, anchor='m')
        text(g, cols[2][0], y, cols[2][1] - 0.2, rh, res, size=12, anchor='m')
        pilot = status == 'In pilot'
        label_box(g, cols[3][0], y + (rh - 0.34) / 2, cols[3][1], 0.34, GOLD if pilot else NAVY, status,
                  NAVY if pilot else WHITE, size=11, align='c')
        line(g, X0, y + rh, X1, y + rh)

    with r.click(stagger=350):
        for i in range(3):
            row(i)
    with r.click(stagger=350):
        for i in range(3, 5):
            row(i)
    with r.click():
        row(5)
    with r.then(delay=200):
        text(s, 8.05, 1.38, X1 - 8.05, 0.55,
             [[('5', {'font': DISPLAY, 'size': 30, 'bold': True, 'color': NAVY}),
               (' delivered     ', {}),
               ('1', {'font': DISPLAY, 'size': 30, 'bold': True, 'color': GOLD_TEXT}),
               (' in pilot', {})]], size=13, align='r', anchor='m', name='Tally')
    finish(s, 15, sn, r)


def s_reflection(prs, sn):
    s, r = content_slide(prs, 'Critical Reflection and Growth', 6, 'Learning Outcomes')
    lw = 6.45
    kicker(s, X0, Y0, lw, 'What did not go to plan, and what I did')
    items = [
        ('The first design was too costly',
         'Sending résumés to the language model for every search would have cost about ₹1.5 lakh '
         'a month. Measuring cost from real usage in week 4 showed this early.'),
        ('Some logic had to be reworked',
         'Logic tried at first did not produce optimal results; it was reworked over several '
         'rounds, each checked against the reference set.'),
        ('Bugs appeared only in real use',
         'Several surfaced after the pilot began, so I made changes reversible and rolled back '
         'those that affected live records.'),
        ('A vision that was hard to put into words',
         "The mentor's idea of Needle's interface was hard to describe, so I built short rounds "
         'of working screens that he could react to.'),
    ]

    def item(i):
        head, body = items[i]
        y = 1.9 + i * 1.18
        g = group(s, f'Setback {i + 1}')
        if i:
            line(g, X0, y - 0.06, X0 + lw, y - 0.06)
        text(g, X0, y, lw, 1.1, [{'runs': head, 'bold': True, 'size': 14.5, 'color': NAVY,
                                  'after': 2}, body], size=12.5)

    with r.click(stagger=450):
        item(0)
        item(1)
    with r.click(stagger=450):
        item(2)
        item(3)
    x = 7.6
    rw = X1 - x
    with r.click():
        g = group(s, 'Still open')
        kicker(g, x, Y0, rw, 'Still open')
        text(g, x, 1.88, rw, 1.15, [
            "The pilot's effect on hiring is still to be evaluated",
            'E-mail integration scoped; to be built after the pilot',
            'Bias reviews and DPDP Act practices are future work'],
            size=13, after=4, bullet=GOLD_TEXT, indent=0.2)
    with r.click():
        g = group(s, 'How I grew')
        line(g, x, 3.2, X1, 3.2)
        kicker(g, x, 3.35, rw, 'How I grew')
        text(g, x, 3.7, rw, 2.95, [
            [('Technical:  ', {'bold': True, 'color': NAVY}),
             ('running an AI platform and two public websites at once, and cutting AI cost with '
              'classical retrieval methods', {})],
            [('Professional:  ', {'bold': True, 'color': NAVY}),
             ('patience through many rounds of feedback, and explaining technical progress in '
              'plain language', {})],
            [('Personal:  ', {'bold': True, 'color': NAVY}),
             ('a disciplined routine for 45 hours a week alongside classes, and a clearer '
              'direction towards machine learning, data analysis and software engineering', {})]],
            size=13, after=10)
    finish(s, 16, sn, r)


def s_closing(prs, slide1):
    s = prs.slides.add_slide([l for l in prs.slide_layouts if l.name == 'TITLE'][0])
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    tree = s.shapes._spTree
    # the title slide's logos, gold dotted line, title and subtitle
    for sh in slide1.shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
            pic = s.shapes.add_picture(io.BytesIO(sh.image.blob), sh.left, sh.top, sh.width, sh.height)
            pic.name = sh.name
    for el in slide1.shapes._spTree:
        if el.tag == qn('p:cxnSp') or (el.tag == qn('p:sp') and el.xpath('./p:nvSpPr/p:nvPr/p:ph')):
            new = copy.deepcopy(el)
            new.xpath('./*[1]/p:cNvPr')[0].set('id', str(next_id(s)))
            tree.append(new)
    title = [sh for sh in s.placeholders if sh.placeholder_format.type == PP_PLACEHOLDER.CENTER_TITLE][0]
    p1, p2 = title.text_frame.paragraphs
    p1.runs[0].text = 'Thank You'
    p2.runs[0].text = 'Questions and discussion'
    sub = [sh for sh in s.placeholders if sh.placeholder_format.idx == 1][0]
    txBody = sub.text_frame._txBody
    ps = txBody.findall(qn('a:p'))
    lesson, blank, name_p = ps[2], ps[1], ps[0]
    for p in ps:
        txBody.remove(p)
    # paragraph 1: the lesson, italic, from the template's guidance paragraph
    for el in lesson.findall(qn('a:br')) + lesson.findall(qn('a:r'))[1:]:
        lesson.remove(el)
    r = lesson.find(qn('a:r'))
    r.find(qn('a:t')).text = ('Key lesson: the value of technology in a business depends as much '
                              'on the discipline around it as on the technology itself.')
    r.find(qn('a:rPr')).set('i', '1')
    txBody.append(lesson)
    txBody.append(blank)
    name_p.find(qn('a:r')).find(qn('a:t')).text = 'Abhimanyu Sharma (24112309), 5 BSc EA'
    txBody.append(name_p)
    finish(s, 17)


# ---------------------------------------------------------------- speaker notes
# sec: seconds to spend on the slide. point: the one thing to get across. open: what to say as
# the slide appears. clicks: one (cue, lines) pair per click, in the animation's order. careful:
# a warning. next: the sentence that leads into the next slide. '**bold**' works in every line.
NOTES = {
    1: dict(
        sec=25,
        point='Who you are, where you interned, and for how long.',
        open=["Good morning. I'm Abhimanyu Sharma, 24112309, from 5 BSc EA.",
              'I was a Software Engineering Intern in AI and full-stack development at Navigate '
              'Human Resources Consultants, Ahmedabad.',
              '**13 July to 16 November 2026.** My website work for the company began earlier, '
              'on 22 June, so the talk covers 21 weeks.',
              'Internal guide: Prof. Milan Chakraborty. Industry mentor: Mr. Ashish Sharma, the '
              'Managing Director.'],
        next="Here's how the talk is organised."),
    2: dict(
        sec=25,
        point="Six parts, in the department's order.",
        open=['The company, then the internship: dates, role, expectations and work mode.',
              "My two projects: **Needle**, the company's AI recruitment platform, and the "
              '**websites**.',
              "Then my mentor's feedback and the plans ahead, and finally what I learnt."],
        next='First, the company.'),
    3: dict(
        sec=50,
        point='Navigate HR does executive search, where a wrong hire is expensive. That is why '
              'technology has to help people judge, not replace them.',
        open=['Navigate HR is an HR consultancy in Ahmedabad: executive search, people '
              'operations and intelligent HR solutions.',
              'On the right is its website, navigatehr.in. **I redesigned and built that site**; '
              "I'll come back to it on slide 10.",
              'I reported directly to the Managing Director, Mr. Ashish Sharma.'],
        clicks=[('Why executive search is hard', [
                    'Few suitable people exist for senior and specialised roles.',
                    'The best of them are usually not looking for a change.',
                    'A wrong hire is costly, so **quality matters more than volume**.']),
                ('The takeaway', [
                    'So technology helps only if consultants review more in less time **and keep '
                    'the final judgement**.',
                    'That idea runs through Needle, my main project.'])],
        next='Here is what my internship looked like.'),
    4: dict(
        sec=45,
        point='21 weeks, remote, and extended by three months.',
        open=['The internship ran from **13 July to 16 November 2026**. The bar is drawn to '
              'scale.'],
        clicks=[('Website work and the initial term', [
                    'Website work began earlier, on **22 June**.',
                    'The formal internship began on 13 July; the initial term ended on '
                    '**16 August**.']),
                ('The extension', [
                    'The company extended it by **three months**, to 16 November.',
                    'The gold part is the extension: longer than everything before it.']),
                ('Role, work mode, work allotted', [
                    'Software Engineering Intern, AI and full-stack, reporting directly to the '
                    'Managing Director.',
                    'Remote, at least **45 hours a week** during the extension, alongside classes.',
                    'Three projects: Needle, navigatehr.in with its Navigate Wisdom blog, and '
                    'loanswithppfs.com.'])],
        next='What exactly was expected of me, and did I deliver it?'),
    5: dict(
        sec=55,
        point='Each expectation has a delivered result next to it.',
        open=['On the left is what the role expected. I will put what I delivered next to each.'],
        clicks=[('Testing, cost, documentation', [
                    'Every change was checked against a **fixed reference set**, and changes were '
                    'reversible.',
                    "Needle's AI cost came down from about ₹1.5 lakh to **about ₹2,500 a month**.",
                    'Decisions went into a numbered decision log, with handover notes at the end.']),
                ('Websites, hours, confidentiality', [
                    'navigatehr.in went live on **5 July**; both sites were maintained to '
                    '16 November.',
                    'Needle went from prototype to **real users in two weeks**: the live pilot '
                    'began on 24 July.',
                    '**Login-based access**: only authorised recruiters reach the platform and its '
                    'data.']),
                ('The outcome', [
                    'The company recorded the results in its **letter of 28 July** and extended '
                    'the internship by three months.'])],
        next='Here is how those 21 weeks unfolded.'),
    6: dict(
        sec=60,
        point='Six phases. The biggest result, the cost cut, came late, in weeks 13 to 17.',
        open=['Each segment of the bar is as long as its phase.'],
        clicks=[('Weeks 1 to 3: websites', [
                    'The three websites, redesigned and built; navigatehr.in went live on '
                    '**5 July**.']),
                ('Weeks 4 and 5: Needle', [
                    'Prototype, reference set, decision log, then the two-stage pipeline and the '
                    'production app. **Live pilot from 24 July.**']),
                ('Weeks 6 to 8: the pilot', [
                    'Bugs from real use fixed, screens reworked round by round, a newer model '
                    'tested before adopting it. Initial term ended 16 August.']),
                ('Weeks 9 to 12: the extension', [
                    'Features the pilot asked for, a cost review from real usage, and the start of '
                    'the memory data files.']),
                ('Weeks 13 to 17: cost (the gold segment)', [
                    'BM25 and vector hybrid retrieval, reworked storage and indexing: the monthly AI '
                    'cost fell by **about 98%**.']),
                ('Weeks 18 to 21: handover', [
                    "Supported the pilot's close, stabilised the platform, documented it and "
                    'handed over by **16 November**.'])],
        next='Now the main project, Needle.'),
    7: dict(
        sec=45,
        point='The job was never just "build an AI". It was reliability, responsibility and cost, '
              'with people deciding.',
        open=["Needle is the company's internal platform for finding suitable candidates faster.",
              'I started it on **13 July** as a Streamlit prototype of a résumé matcher.'],
        clicks=[('The problem statement', [
                    'Reliable, responsible, affordable every day, and **final decisions left to '
                    'people**.']),
                ('Human in the loop', [
                    'The AI suggests, **the recruiter decides**, and outcomes are fed back.',
                    'Needle only shortens the first reading of profiles.']),
                ('Five objectives', [
                    'More work in the same time, better and more consistent results, an everyday '
                    'running cost.',
                    'A secured production version with its live pilot, and sound testing and '
                    'documentation throughout.'])],
        careful='Needle is under an NDA. Say no more about it than the report does.',
        next='So how does Needle actually find candidates?'),
    8: dict(
        sec=60,
        point='Cheap methods read the whole pool; the expensive language model reads only a '
              'short list.',
        clicks=[('The input', [
                    'The recruiter enters a job description.']),
                ('Stage 1: the whole pool', [
                    'Candidate data is pre-processed **once** into memory data files.',
                    'Hybrid retrieval ranks the whole pool cheaply: **BM25**, a classical '
                    'keyword-ranking method, catches exact skills; **vector search** catches '
                    'meaning.',
                    'The box heights show how much candidate data each step handles.']),
                ('Stage 2: the shortlist', [
                    'Only a short list goes to the **language model**, through the Gemini API.']),
                ('The decision', [
                    'The recruiter makes the final call.']),
                ('Three design choices', [
                    'Two search methods that cover each other: keywords and meaning.',
                    'Process data once, not for every search.',
                    'Test every change against a **fixed reference set** before adopting it.'])],
        careful='Stay at the level of detail in the report: method names, no code or data.',
        next='And this design is what brought the cost down.'),
    9: dict(
        sec=55,
        point='About ₹1.5 lakh a month became about ₹2,500, without losing quality.',
        open=["This is Needle's monthly AI running cost, measured from real usage."],
        clicks=[('The bars', [
                    'The first approach, in week 4, sent résumés to the language model for every '
                    'search: **about ₹1.5 lakh a month**.',
                    'After the work in weeks 12 to 17: **about ₹2,500**. The second bar is that '
                    'thin.']),
                ('About 98% lower', [
                    'Roughly 98% lower, and it still matches against the **whole candidate '
                    'database**.']),
                ('How it got there', [
                    'Week 5: the two-stage pipeline cut compute per search by **more than 95%**. '
                    "The company recorded this in its letter of 28 July.",
                    'Weeks 12 to 17: memory data files with BM25 and vector search.']),
                ('The quality guard', [
                    "My mentor's condition: **no loss in quality**. Every step was checked "
                    'against the reference set.'])],
        next="My second project was the company's web presence."),
    10: dict(
        sec=50,
        point='Three real, live sites. These are screenshots, not mock-ups.',
        open=['Screenshots of the live sites, taken on 4 December 2026.'],
        clicks=[('navigatehr.in', [
                    'Designed in Figma, built in React: an editorial, magazine-style layout.',
                    'Four brand colours, navy, crimson, gold and warm ivory, in an **80/15/5** '
                    'proportion; motion with Framer Motion.',
                    'Live since **5 July 2026**.']),
                ('Navigate Wisdom', [
                    'The blog. Staff write in WordPress; articles appear in the site\'s own design, '
                    'with real comments and reactions. Live by 4 July.']),
                ('loanswithppfs.com', [
                    'For Loans with PPFS, a loan facilitation business in Gujarat with bank '
                    'tie-ups.',
                    'Same section-by-section design and review cycle; maintained to 16 November.']),
                ('Headless WordPress', [
                    'WordPress is only the editor. The React site fetches the articles through the '
                    '**REST API**.',
                    'So staff publish without needing a developer.'])],
        next='Going live is where the real problems showed up.'),
    11: dict(
        sec=60,
        point='Live servers fail in ways testing does not show. Find the cause before fixing.',
        open=['On the right is the enquiry form on navigatehr.in. It went live on 5 July.'],
        clicks=[('Problem 1', [
                    'The form failed: a validation pattern did not compile on the server\'s newer '
                    '**PHP 8.4**. Fixed.']),
                ('Problem 2', [
                    'The form seemed to hang: the server\'s mail function took **about 20 '
                    'seconds** to respond. Fixed.']),
                ('Problem 3', [
                    'Real enquiries were rejected as spam: browser **autofill** filled the hidden '
                    'honeypot field meant to catch bots.',
                    'Fixed, and the form was confirmed working end to end.']),
                ('Problem 4, a little later', [
                    'The blog editor and image picker stopped working.',
                    'A **Content Security Policy** header for the main site also applied to the '
                    'WordPress admin area. I specified a fix that limits it to the public site.']),
                ('The lesson', [
                    'The causes were in unexpected places: a server setting and a browser '
                    'feature. **Patience and a methodical approach** found them.'])],
        careful='Problem 4: say the fix was specified, not that it was applied.',
        next='So what did my mentor make of all this?'),
    12: dict(
        sec=45,
        point='The feedback came as standards and decisions, not just comments.',
        clicks=[('Websites and the pilot', [
                    'He reviewed every section of both websites himself and asked for redesigns '
                    'until each matched his vision. Many rounds ran late into the night.',
                    'He chose to judge Needle on **real hiring work**, through a three-month '
                    'pilot.']),
                ('The letter and the bar', [
                    "The company's letter of 28 July recorded the two-stage pipeline, the saving "
                    'of more than 95% per search and the production launch.',
                    'His condition for the cost work: **no loss in quality**. He extended my '
                    'internship by three months.']),
                ('What comes next', [
                    'Complete the pilot evaluation, then build the features it asked for, such as '
                    'the e-mail integration with OAuth 2.0 sign-in.',
                    'Bias and fairness reviews, and DPDP Act practices for consent, retention and '
                    'deletion.',
                    'Faster, more accessible websites. For me: machine learning engineering, data '
                    'analysis and software engineering.'])],
        next='Where did the classroom come in?'),
    13: dict(
        sec=50,
        point='Economics, not just engineering, decided how Needle was built.',
        open=['One idea from microeconomics did more work than any library: **usage-priced AI is '
              'a variable cost**, so the architecture decides the running cost.'],
        clicks=[('Cost and statistics', [
                    'Cost concepts framed the ₹1.5 lakh problem.',
                    'Statistics taught me to **measure from real use**, not estimate.']),
                ('Experiments and evaluation', [
                    'Controlled comparison is how I tested every change against a fixed '
                    'reference set; the pilot is the real-world test.',
                    'Model evaluation decided whether to adopt a newer model version.']),
                ('Programming and ethics', [
                    'Programming and databases met messy real data.',
                    'Ethics and data protection became daily practice, because résumés hold '
                    '**personal data**.'])],
        next="It wasn't all smooth, though."),
    14: dict(
        sec=45,
        point='The hardest part was keeping three live systems running at once.',
        clicks=[('Challenges', [
                    'Three live systems, 45 hours a week from home alongside classes.',
                    'Requirements as calls and voice notes, late-night redesign rounds, and '
                    'back-end work with nothing visible to show.']),
                ('Opportunities', [
                    'Owning an AI platform in a live pilot, launching two public websites, and '
                    'working directly with the Managing Director.']),
                ('Learnings', [
                    '**Ownership**: when a system is live, the job includes testing before release '
                    'and fixing quickly after it.',
                    'Reliability and communication matter as much as technical skill.'])],
        next='So what did I actually contribute?'),
    15: dict(
        sec=45,
        point="Five objectives delivered. One is in pilot, and I won't claim its result early.",
        clicks=[('Cost, quality, production', [
                    'Cost: about ₹1.5 lakh down to about ₹2,500 a month.',
                    'Quality: more consistent results through the reference set and rework.',
                    'Production: live since 24 July, with login-based access.']),
                ('Documentation and the websites', [
                    'A numbered decision log and handover notes; the websites built, launched and '
                    'maintained.']),
                ('The one still in pilot', [
                    '"More work in the same time" matters most to the company, and it is **still '
                    'in pilot**.',
                    "Its effect on hiring will be known only from the company's evaluation."])],
        next='Looking back critically.'),
    16: dict(
        sec=45,
        point='Not everything went to plan. What I did about it is where I grew.',
        clicks=[('Cost and rework', [
                    'My first design was too costly, about ₹1.5 lakh a month. Measuring real usage '
                    'in week 4 showed it early.',
                    'Some logic had to be reworked over several rounds, each checked against the '
                    'reference set.']),
                ('Bugs and a hard-to-describe vision', [
                    'Bugs appeared once recruiters used Needle, so I made changes **reversible** '
                    'and rolled back those that affected live records.',
                    "My mentor's vision was hard to put into words, so I **showed working "
                    'screens** and improved them round by round.']),
                ('Still open', [
                    "The pilot's effect on hiring, the e-mail integration, bias reviews and DPDP "
                    'Act practices.']),
                ('How I grew', [
                    'Technical: running an AI platform and two websites at once.',
                    'Professional: patience and plain-language updates. Personal: discipline at '
                    '45 hours a week alongside classes, and a clearer career direction.'])],
        next='To close.'),
    17: dict(
        sec=15,
        point='End on the lesson, then take questions.',
        open=['The value of technology in a business depends as much on **the discipline around '
              'it** as on the technology itself: testing before adopting, working carefully, '
              'protecting data and communicating clearly.',
              "Thank you. I'm happy to take questions."]),
}


def main():
    if not (TEMPLATE and OUT):
        raise SystemExit('usage: build_progress_deck.py <template.pptx> <out.pptx>')
    prs = Presentation(TEMPLATE)
    if len(prs.slides) != 2:
        raise SystemExit('expected the two-slide template (title and agenda)')
    slide1, slide2 = prs.slides[0], prs.slides[1]
    sn = slide_number_source(prs)
    fill_title_slide(slide1)
    fill_agenda(slide2)
    for build in (s_company, s_overview, s_role, s_timeline, s_needle_problem, s_needle_pipeline,
                  s_needle_results, s_websites, s_debugging, s_feedback, s_classroom, s_learnings,
                  s_contribution, s_reflection):
        build(prs, sn)
    s_closing(prs, slide1)
    prs.core_properties.title = 'Progress Presentation 1: Industry Internship at Navigate HR'
    prs.core_properties.author = 'Abhimanyu Sharma'
    prs.core_properties.last_modified_by = 'Abhimanyu Sharma'
    prs.save(OUT)
    total = sum(n['sec'] for n in NOTES.values())
    print(f'{OUT}: {len(prs.slides)} slides, about {mmss(total)} of speaking')


if __name__ == '__main__':
    main()
