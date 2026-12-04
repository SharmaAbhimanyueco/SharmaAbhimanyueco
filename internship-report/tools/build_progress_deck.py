#!/usr/bin/env python3
"""Build Progress Presentation 1 on the college's template.

Usage:
    python3 build_progress_deck.py <template.pptx> <icons_dir> <out.pptx>

<template.pptx> is the department's Progress_Presentation_1.pptx (CHRIST (Deemed to be
University), Pune Lavasa Campus). The script keeps its masters, layouts, logos, bands and embedded
fonts. It fills in the template's title and agenda slides and adds the content slides on the
template's TITLE_ONLY layout, with a closing slide on its TITLE layout. Every slide has speaker
notes.

<icons_dir> holds Lucide icons as PNG files made by render_icons.js. If any are missing, the
script prints the commands that make them.

The slides follow the template's agenda and cover the five criteria of the Progress
Presentation 1 rubric; progress-presentation-1/README.md maps each criterion to its slides.
Every fact is in the built report: its chapters, the company's letters (the 28 July 2026 letter
gives the Gemini API and the saving of more than 95% per search) and the progress reports in
content/progress_reports.json. Nothing else is added.

Needs python-pptx (pip install python-pptx).
"""
import copy
import io
import os
import sys

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_MARK
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE, MSO_SHAPE_TYPE, PP_PLACEHOLDER
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

# ---------------------------------------------------------------- template look
FONT = 'Open Sans'          # the template's content font (embedded in the template)
NAVY = '0C5394'             # the template's bands
GOLD = 'D2AE6C'             # the template's gold line and "EXCELLENCE AND SERVICE"
INK = '1F2A37'
MUTED = '55606E'
TINT = 'EEF3F9'             # light navy for cards
GOLD_TINT = 'FAF4E8'        # light gold for call-outs
RULE = 'C9D6E5'
WHITE = 'FFFFFF'

X0, X1 = 0.59, 12.74        # left text edge of the template's titles, mirrored on the right
W = X1 - X0
Y0 = 1.55                   # top of the content area; the footer band starts at 6.98 in

ALIGN = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}
ANCHOR = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}

ICONS_WHITE = [
    'LuUsers', 'LuSearch', 'LuScale', 'LuCalendarDays', 'LuIdCard', 'LuLaptop', 'LuLayers',
    'LuBriefcase', 'LuClipboardCheck', 'LuFileText', 'LuDatabase', 'LuFilter', 'LuBot',
    'LuUserCheck', 'LuFlaskConical', 'LuGlobe', 'LuNewspaper', 'LuLandmark', 'LuBug', 'LuClock',
    'LuShieldAlert', 'LuLock', 'LuMessageSquare', 'LuRocket', 'LuShieldCheck', 'LuGauge',
    'LuGraduationCap', 'LuMountain', 'LuSprout', 'LuIndianRupee', 'LuRefreshCw',
]
ICONS_NAVY = ['LuTrophy', 'LuLightbulb']

TEMPLATE, ICON_DIR, OUT = (sys.argv[1:4] + [None, None, None])[:3]


# ---------------------------------------------------------------- text helpers
def rgb(hex_):
    return RGBColor.from_string(hex_)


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
               before=0, line=None, bullet=None, indent=0.2, spacing=None, font=FONT):
    """paras: a string, or a list of paragraphs. A paragraph is a string ('**bold**' allowed),
    a list of (text, run options) pairs, or a dict with 'runs' and paragraph options."""
    if isinstance(paras, str):
        paras = [paras]
    first = True
    for para in paras:
        o = dict(size=size, color=color, bold=bold, italic=italic, align=align, after=after,
                 before=before, line=line, bullet=bullet, indent=indent, spacing=spacing, font=font)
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
            r.text = t
            style_run(r, ro.get('size', o['size']), ro.get('color', o['color']),
                      ro.get('bold', o['bold']), ro.get('italic', o['italic']),
                      ro.get('font', o['font']), ro.get('spacing', o['spacing']))
        if o['bullet']:
            set_bullet(p, o['bullet'] if isinstance(o['bullet'], str) else NAVY, o['indent'])


def text(slide, x, y, w, h, paras, anchor='t', name=None, inset=0.0, **fmt):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(inset)
    tf.vertical_anchor = ANCHOR[anchor]
    fill_frame(tf, paras, **fmt)
    return box


# ---------------------------------------------------------------- shape helpers
def plain(shape):
    """Drop the theme style reference so only the explicit fill and line apply."""
    st = shape._element.find(qn('p:style'))
    if st is not None:
        shape._element.remove(st)
    return shape


def box(slide, x, y, w, h, fill=TINT, line=None, line_w=1.0, radius=0.12, kind=None, name=None):
    kind = kind or (MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE)
    s = plain(slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h)))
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
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = min(0.5, radius / min(w, h))
    return s


def chip(slide, x, y, w, h, label, fill=NAVY, color=WHITE, size=11, bold=True, name=None):
    s = box(slide, x, y, w, h, fill=fill, radius=h / 2, name=name or f'Label: {label}')
    tf = s.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.08)
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    fill_frame(tf, [[(label, {})]], size=size, color=color, bold=bold, align='c')
    return s


def icon_file(name, hex_):
    return os.path.join(ICON_DIR, f'{name}-{hex_}.png')


def icon(slide, name, x, y, d, bg=NAVY, fg=WHITE, scale=0.54):
    box(slide, x, y, d, d, fill=bg, radius=None, kind=MSO_SHAPE.OVAL, name=f'Icon circle: {name[2:]}')
    off = d * (1 - scale) / 2
    pic = slide.shapes.add_picture(icon_file(name, fg), Inches(x + off), Inches(y + off),
                                   Inches(d * scale), Inches(d * scale))
    pic.name = f'Icon: {name[2:]}'
    pic._element.nvPicPr.cNvPr.set('descr', f'{name[2:]} icon')


def number(slide, n, x, y, d, bg=NAVY, fg=WHITE, size=14):
    s = box(slide, x, y, d, d, fill=bg, radius=None, kind=MSO_SHAPE.OVAL, name=f'Number {n}')
    tf = s.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    fill_frame(tf, [[(str(n), {})]], size=size, color=fg, bold=True, align='c')


def arrow(slide, x1, y1, x2, y2, color=NAVY, width=1.75, head=True):
    c = plain(slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                         Inches(x2), Inches(y2)))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(width)
    if head:
        etree.SubElement(c.line._get_or_add_ln(), qn('a:tailEnd'), type='triangle', w='med', len='med')
    return c


def cell_borders(cell, color, width=0.75):
    tcPr = cell._tc.get_or_add_tcPr()
    for k, tag in enumerate(('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB')):
        old = tcPr.find(qn(tag))
        if old is not None:
            tcPr.remove(old)
        ln = etree.Element(qn(tag), w=str(int(Pt(width))), cap='flat', cmpd='sng', algn='ctr')
        etree.SubElement(etree.SubElement(ln, qn('a:solidFill')), qn('a:srgbClr'), val=color)
        etree.SubElement(ln, qn('a:prstDash'), val='solid')
        tcPr.insert(k, ln)


def table(slide, x, y, col_w, rows, row_h, header_h=None, size=12, header=True, label_col=False,
          overrides=None, name=None):
    """rows[0] is the header when header=True. label_col makes column 0 a navy label column.
    overrides maps (row, col) to dict(fill=, color=, bold=)."""
    overrides = overrides or {}
    n_r, n_c = len(rows), len(col_w)
    heights = [header_h if (i == 0 and header and header_h) else row_h for i in range(n_r)]
    gf = slide.shapes.add_table(n_r, n_c, Inches(x), Inches(y), Inches(sum(col_w)), Inches(sum(heights)))
    if name:
        gf.name = name
    tbl = gf.table
    tbl.first_row = tbl.horz_banding = False
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i, hh in enumerate(heights):
        tbl.rows[i].height = Inches(hh)
    for i, row in enumerate(rows):
        body_i = i - 1 if header else i
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            is_head = header and i == 0
            is_label = label_col and j == 0 and not is_head
            fill = NAVY if (is_head or is_label) else (WHITE if body_i % 2 == 0 else TINT)
            color = WHITE if (is_head or is_label) else INK
            bold = is_head or is_label or (j == 0 and not label_col)
            o = overrides.get((i, j), {})
            fill, color, bold = o.get('fill', fill), o.get('color', color), o.get('bold', bold)
            cell.fill.solid()
            cell.fill.fore_color.rgb = rgb(fill)
            cell.margin_left = cell.margin_right = Inches(0.12)
            cell.margin_top = cell.margin_bottom = Inches(0.05)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.text_frame.word_wrap = True
            fill_frame(cell.text_frame, val, size=o.get('size', size), color=color, bold=bold,
                       align=o.get('align', 'l'))
            cell_borders(cell, WHITE if (is_head or is_label) else RULE)
    return gf


# ---------------------------------------------------------------- slide helpers
def slide_number_source(prs):
    for sh in prs.slides[1].placeholders:
        if sh.placeholder_format.type == PP_PLACEHOLDER.SLIDE_NUMBER:
            return sh._element
    raise SystemExit('the template agenda slide has no slide number')


def next_id(slide):
    return max(int(i) for i in slide.shapes._spTree.xpath('.//p:cNvPr/@id')) + 1


def finish(slide, notes, sldnum=None):
    """Slide number (copied from the template's agenda slide, so it keeps its field) and notes."""
    if sldnum is not None:
        el = copy.deepcopy(sldnum)
        el.xpath('./p:nvSpPr/p:cNvPr')[0].set('id', str(next_id(slide)))
        slide.shapes._spTree.append(el)
    slide.notes_slide.notes_text_frame.text = notes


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
    return s


def card_with_icon(s, x, y, w, h, icon_name, heading, bullets, dark=False, size=14, after=10,
                   heading_size=15):
    """Card with an icon and heading on top and bullets below."""
    box(s, x, y, w, h, fill=NAVY if dark else TINT, name=f'Card: {heading}')
    icon(s, icon_name, x + 0.25, y + 0.25, 0.56, bg=GOLD if dark else NAVY,
         fg=NAVY if dark else WHITE)
    text(s, x + 0.95, y + 0.25, w - 1.2, 0.56, heading, size=heading_size, bold=True,
         color=GOLD if dark else NAVY, anchor='m')
    text(s, x + 0.25, y + 1.05, w - 0.5, h - 1.25, bullets, size=size,
         color=WHITE if dark else INK, after=after, bullet=GOLD if dark else NAVY, indent=0.2)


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
    finish(slide, NOTES[1])


AGENDA = [
    ('About the Company',
     'Navigate HR, Ahmedabad: executive search and HR consulting'),
    ('Overview on the Internship: Start & End Date, Roles, Expectations, Work Mode',
     '13 July – 16 November 2026, remote; the role, what was expected, and 21 weeks of progress'),
    ('Assigned Project 1: Needle, an AI-enabled recruitment platform',
     'Problem and objectives, how it finds candidates, and its cost and quality results'),
    ('Assigned Project 2: navigatehr.in, Navigate Wisdom and loanswithppfs.com',
     'From design to launch, and the problems solved on launch day'),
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
        r.find(qn('a:t')).text = sub
        rPr = r.find(qn('a:rPr'))
        rPr.set('sz', '1300')
        etree.SubElement(etree.SubElement(rPr, qn('a:solidFill')), qn('a:srgbClr'), val=MUTED)
        q.find(qn('a:endParaRPr')).set('sz', '1300')
        txBody.append(q)
    finish(slide, NOTES[2])


def s_company(prs, sn):
    s = content_slide(prs, 'About the Company', 1, 'About the Company')
    text(s, X0, Y0, 6.25, 1.3,
         'Navigate Human Resources Consultants (Navigate HR) is an Ahmedabad-based HR consultancy '
         'focused on executive search, people operations and intelligent HR solutions for '
         'high-growth organisations.', size=16)
    text(s, X0, 3.0, 6.25, 0.35, 'Why technology matters in executive search', size=14, bold=True, color=NAVY)
    rows = [('LuUsers', 'Few suitable people exist for senior and specialised roles.'),
            ('LuSearch', 'The best candidates are often not looking for a change.'),
            ('LuScale', 'A wrong hire is costly, so the quality of each recommendation matters '
                        'more than volume.')]
    for i, (ic, t) in enumerate(rows):
        y = 3.5 + i * 0.66
        icon(s, ic, X0, y + 0.04, 0.48)
        text(s, X0 + 0.68, y, 5.57, 0.56, t, size=14, anchor='m')
    box(s, X0, 5.5, 6.25, 1.1, fill=GOLD_TINT, name='Call-out: role of technology')
    text(s, X0 + 0.25, 5.5, 5.75, 1.1,
         'Technology helps when consultants can review more information in less time, '
         'while the final judgement stays with them.', size=14, color=NAVY, italic=True, anchor='m')
    x = 7.2
    text(s, x, Y0, X1 - x, 0.35, 'Navigate HR at a glance', size=14, bold=True, color=NAVY)
    table(s, x, 2.0, [1.6, X1 - x - 1.6], [
        ['Organisation', 'Navigate Human Resources Consultants (Navigate HR)'],
        ['Location', 'Maninagar East, Ahmedabad, Gujarat'],
        ['Leadership', 'Mr. Ashish Sharma, Managing Director, my industry mentor'],
        ['Technology', 'Needle, an internal AI-enabled recruitment platform (confidential)'],
        ['Web properties', 'navigatehr.in with the Navigate Wisdom blog; loanswithppfs.com for '
                           'Loans with PPFS (Prosperity Partners)'],
        ['My reporting line', 'Directly to the Managing Director'],
    ], row_h=0.76, size=12.5, header=False, label_col=True, name='Table: Navigate HR at a glance')
    finish(s, NOTES[3], sn)


def s_overview(prs, sn):
    s = content_slide(prs, 'Overview on the Internship', 2, 'Overview on the Internship')
    cw, ch = (W - 0.25) / 2, 2.42
    cards = [
        ('LuCalendarDays', 'START & END DATE', '13 July – 16 November 2026',
         'Initial term to 16 August 2026, then extended by the company for three months, to '
         '16 November. Website work began earlier, on 22 June.'),
        ('LuIdCard', 'ROLE', 'Software Engineering Intern',
         'AI & Full-Stack Development, reporting directly to the Managing Director, '
         'Mr. Ashish Sharma, my industry mentor.'),
        ('LuLaptop', 'WORK MODE', 'Remote, from home',
         'At least 45 hours a week during the extension, alongside classes, and available in '
         'working hours for calls, reviews and client requirements.'),
        ('LuLayers', 'WORK ALLOTTED', 'Three streams of work',
         [{'runs': 'AI and software development (Needle)', 'bullet': NAVY},
          {'runs': 'Full-stack development and testing', 'bullet': NAVY},
          {'runs': 'Web development and maintenance (navigatehr.in and associated web properties)',
           'bullet': NAVY}]),
    ]
    for i, (ic, label, value, detail) in enumerate(cards):
        x = X0 + (i % 2) * (cw + 0.25)
        y = Y0 + (i // 2) * (ch + 0.2)
        box(s, x, y, cw, ch, name=f'Card: {label.title()}')
        icon(s, ic, x + 0.28, y + 0.3, 0.62)
        tx = x + 1.12
        tw = cw - 1.12 - 0.28
        text(s, tx, y + 0.27, tw, 0.3, label, size=11, bold=True, color=MUTED, spacing=1.0)
        text(s, tx, y + 0.58, tw, 0.45, value, size=19, bold=True, color=NAVY)
        text(s, tx, y + 1.12, tw, 1.2, detail, size=14, after=3, indent=0.2)
    finish(s, NOTES[4], sn)


def s_role(prs, sn):
    s = content_slide(prs, 'Role, Expectations and Performance', 2, 'Overview on the Internship')
    cw = (W - 0.5) / 3
    cols = [
        ('LuBriefcase', 'Work allotted', [
            '**Needle:** end-to-end ownership of matching logic, front end and back end, and '
            'support for its live pilot',
            '**navigatehr.in and Navigate Wisdom:** build, launch and maintain',
            '**loanswithppfs.com:** develop and maintain',
            '**Throughout:** decision records and regular updates to the Managing Director'], False),
        ('LuClipboardCheck', 'What was expected', [
            'Test every change before release',
            "Bring Needle's running cost to an everyday level",
            'Keep design decisions documented',
            'Keep both websites up: content, forms, hosting, uptime',
            'At least 45 hours a week, reachable in working hours',
            'Keep company and candidate data confidential'], False),
        ('LuTrophy', 'How it went', [
            'navigatehr.in live on 5 July 2026',
            'Needle in production, with a live pilot from 24 July 2026',
            "The company's letter of 28 July 2026 recorded the two-stage pipeline and a saving "
            'of more than 95% per search',
            'AI running cost down from about ₹1.5 lakh to about ₹2,500 a month',
            'Internship extended by three months'], True),
    ]
    for i, (ic, head, bullets, dark) in enumerate(cols):
        card_with_icon(s, X0 + i * (cw + 0.25), Y0, cw, 5.1, ic, head, bullets, dark=dark)
    finish(s, NOTES[5], sn)


def s_timeline(prs, sn):
    s = content_slide(prs, 'Progress: 21 Weeks in Six Phases', 2, 'Overview on the Internship')
    phases = [
        ('Weeks 1–3', '22 Jun – 12 Jul', 'Websites',
         ['navigatehr.in redesigned and built', 'Navigate Wisdom blog connected',
          'Loans with PPFS website built'], ('5 July', 'navigatehr.in live')),
        ('Weeks 4–5', '13 – 26 Jul', 'Needle: build and pilot',
         ['Streamlit résumé matcher', 'Reference set and decision log',
          'Two-stage pipeline and production app'], ('24 July', 'Live pilot begins')),
        ('Weeks 6–8', '27 Jul – 16 Aug', 'Pilot and interface rework',
         ['Bugs from real use fixed', 'New screens, round by round', 'Newer model version tested first'],
         ('16 August', 'Initial term ends')),
        ('Weeks 9–12', '17 Aug – 13 Sep', 'Extension: pilot features',
         ['Pilot-requested features', 'Cost review from real usage', 'Memory data files begun'],
         ('17 August', 'Extension begins')),
        ('Weeks 13–17', '14 Sep – 18 Oct', 'Cost reduction',
         ['BM25 and vector hybrid retrieval', 'Storage and indexing reworked',
          'Quality checked at every step'], ('≈ 98%', 'lower AI running cost')),
        ('Weeks 18–21', '19 Oct – 16 Nov', 'Consolidation',
         ['Pilot close supported', 'Platform stabilised', 'Documentation and handover'],
         ('16 November', 'Internship ends')),
    ]
    step = W / 6
    cw = 1.86
    arrow(s, X0 + 0.25, 2.47, X1 - 0.25, 2.47, color=RULE, width=2.25, head=False)
    for i, (weeks, dates, head, bullets, (when, what)) in enumerate(phases):
        cx = X0 + step / 2 + i * step
        x = cx - cw / 2
        dark = i == 4
        text(s, x, Y0, cw, 0.3, weeks, size=13, bold=True, color=NAVY, align='c')
        text(s, x, 1.85, cw, 0.28, dates, size=11, color=MUTED, align='c')
        number(s, i + 1, cx - 0.23, 2.24, 0.46, bg=GOLD if dark else NAVY, fg=NAVY if dark else WHITE)
        box(s, x, 2.9, cw, 3.75, fill=NAVY if dark else TINT, name=f'Phase {i + 1}: {head}')
        text(s, x + 0.15, 3.05, cw - 0.3, 0.6, head, size=13, bold=True, color=GOLD if dark else NAVY)
        text(s, x + 0.15, 3.72, cw - 0.3, 1.85, bullets, size=12, color=WHITE if dark else INK,
             after=6, bullet=GOLD if dark else NAVY, indent=0.16)
        arrow(s, x + 0.15, 5.72, x + cw - 0.15, 5.72, color=GOLD if dark else RULE, width=1, head=False)
        text(s, x + 0.15, 5.8, cw - 0.3, 0.75,
             [{'runs': when, 'bold': True, 'size': 14, 'color': GOLD if dark else NAVY},
              {'runs': what, 'size': 11, 'color': WHITE if dark else MUTED}])
    finish(s, NOTES[6], sn)


def s_needle_problem(prs, sn):
    s = content_slide(prs, 'Needle: Problem and Objectives', 3, 'Assigned Project 1')
    lw = 5.75
    text(s, X0, Y0, lw, 1.15,
         "Needle is the company's internal platform that helps its recruiters find suitable "
         'candidates for a role more quickly. I started it on 13 July 2026 as a Streamlit '
         'prototype of a résumé matcher.', size=14)
    box(s, X0, 2.85, lw, 2.05, fill=NAVY, name='Problem statement')
    text(s, X0 + 0.3, 3.08, lw - 0.6, 0.3, 'PROBLEM STATEMENT', size=11, bold=True, color=GOLD, spacing=1.0)
    text(s, X0 + 0.3, 3.45, lw - 0.6, 1.35,
         "Develop Needle so that it supports the firm's recruiters reliably and responsibly, at a "
         'running cost suitable for everyday use, with final decisions left to people.',
         size=16, color=WHITE)
    text(s, X0, 5.15, lw, 0.3, 'HUMAN IN THE LOOP', size=11, bold=True, color=MUTED, spacing=1.0)
    chips = [('AI suggests', 1.3), ('Recruiter decides', 1.75), ('Outcomes fed back', 1.9)]
    gap = (lw - sum(w for _, w in chips)) / 2
    x = X0
    for i, (label, w) in enumerate(chips):
        chip(s, x, 5.52, w, 0.44, label, fill=GOLD if i == 1 else NAVY, color=NAVY if i == 1 else WHITE, size=11.5)
        if i < 2:
            arrow(s, x + w + 0.05, 5.74, x + w + gap - 0.05, 5.74, color=MUTED, width=1.5)
        x += w + gap
    text(s, X0, 6.1, lw, 0.55, 'The platform shortens the first reading of profiles; decisions '
         'about candidates stay with people.', size=12, color=MUTED)
    x = 6.75
    text(s, x, Y0, X1 - x, 0.35, 'Objectives', size=14, bold=True, color=NAVY)
    objectives = [
        'Help recruiters handle more work in the same time, rather than replace them',
        "Improve the quality and consistency of the platform's results",
        'Bring the running cost down to a level suitable for everyday use',
        'Move from an early prototype to a secured production version, and support its live pilot',
        'Follow sound testing and documentation practices throughout',
    ]
    for i, t in enumerate(objectives):
        y = 2.02 + i * 0.93
        if i:
            arrow(s, x, y - 0.1, X1, y - 0.1, color=RULE, width=0.75, head=False)
        number(s, i + 1, x, y + 0.08, 0.46)
        text(s, x + 0.65, y, X1 - x - 0.65, 0.62, t, size=14, anchor='m')
    finish(s, NOTES[7], sn)


def s_needle_pipeline(prs, sn):
    s = content_slide(prs, 'How Needle Finds Candidates', 3, 'Assigned Project 1')
    bw = 2.05
    gap = (W - 5 * bw) / 4
    steps = [
        ('LuFileText', 'Job description', 'The recruiter describes the role'),
        ('LuDatabase', 'Memory data files', 'Compact candidate records, pre-processed once'),
        ('LuFilter', 'Hybrid retrieval', 'BM25 keywords + vector search for meaning, over the whole pool'),
        ('LuBot', 'Language model', 'Ranks only the shortlist, through the Gemini API'),
        ('LuUserCheck', 'Recruiter decides', 'Ranked candidates; the final call stays with people'),
    ]
    by, bh = 2.0, 2.15
    xs = [X0 + i * (bw + gap) for i in range(5)]
    # stage brackets
    for (a, b, stage, what) in ((1, 2, 'STAGE 1', 'Ranks the whole pool cheaply'),
                                (3, 3, 'STAGE 2', 'AI on the shortlist only')):
        x1, x2 = xs[a], xs[b] + bw
        text(s, x1 - 0.2, 1.4, x2 - x1 + 0.4, 0.42,
             [{'runs': stage, 'bold': True, 'color': NAVY, 'spacing': 1.0}, what],
             size=10.5, color=MUTED, align='c')
        arrow(s, x1, 1.88, x2, 1.88, color=GOLD, width=2.5, head=False)
    for i, (ic, head, desc) in enumerate(steps):
        x = xs[i]
        dark = i == 4
        box(s, x, by, bw, bh, fill=NAVY if dark else TINT, name=f'Step {i + 1}: {head}')
        icon(s, ic, x + (bw - 0.56) / 2, by + 0.2, 0.56, bg=GOLD if dark else NAVY, fg=WHITE)
        text(s, x + 0.1, by + 0.86, bw - 0.2, 0.36, head, size=13.5, bold=True,
             color=GOLD if dark else NAVY, align='c')
        text(s, x + 0.12, by + 1.24, bw - 0.24, 0.85, desc, size=11.5,
             color=WHITE if dark else INK, align='c')
        if i < 4:
            arrow(s, x + bw + 0.07, by + bh / 2, x + bw + gap - 0.07, by + bh / 2, color=NAVY, width=2)
    cw = (W - 0.5) / 3
    why = [
        ('LuSearch', 'Keywords and meaning',
         'BM25, a classical keyword-ranking method, catches exact skills and keywords; vector '
         'search captures overall meaning.'),
        ('LuDatabase', 'Process once, reuse',
         'Profiles are pre-processed into memory data files and stored once, so they are not '
         'processed again for every search.'),
        ('LuFlaskConical', 'Tested before adopted',
         'Every change was checked against a fixed reference set of roles and suitable '
         'candidates before it was adopted.'),
    ]
    y = 4.45
    for i, (ic, head, body) in enumerate(why):
        x = X0 + i * (cw + 0.25)
        box(s, x, y, cw, 1.95, fill=WHITE, line=RULE, line_w=1.25, name=f'Design choice: {head}')
        icon(s, ic, x + 0.25, y + 0.25, 0.5)
        text(s, x + 0.9, y + 0.25, cw - 1.15, 0.5, head, size=14, bold=True, color=NAVY, anchor='m')
        text(s, x + 0.25, y + 0.9, cw - 0.5, 1.0, body, size=12.5)
    finish(s, NOTES[8], sn)


def s_needle_results(prs, sn):
    s = content_slide(prs, 'Needle: Lower Cost, Same Quality', 3, 'Assigned Project 1')
    lw = 6.7
    text(s, X0, Y0, lw, 0.35, 'Monthly AI running cost of Needle', size=14, bold=True, color=NAVY)
    text(s, X0, 1.9, lw, 0.3, 'Measured from real usage', size=11.5, color=MUTED)
    cd = CategoryChartData()
    cd.categories = ['Week 4: first approach', 'Week 17: hybrid retrieval']
    cd.add_series('Monthly AI running cost (₹)', (150000, 2500))
    gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(X0), Inches(2.25), Inches(lw),
                            Inches(2.55), cd)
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
    for i, lab in enumerate(['about\u00a0₹1.5\u00a0lakh', 'about\u00a0₹2,500']):
        dl = ser.points[i].data_label
        dl.has_text_frame = True
        dl.text_frame.text = lab
        dl.position = XL_LABEL_POSITION.OUTSIDE_END
        dl.text_frame._txBody.find(qn('a:bodyPr')).set('wrap', 'none')   # one line
        for r in dl.text_frame.paragraphs[0].runs:
            style_run(r, 14, INK, bold=True)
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
    # how it got there
    steps = [('Week 4', 'Language model reads every résumé'),
             ('Week 5', 'Two-stage pipeline: >\u00a095% less compute per search'),
             ('Weeks 12–17', 'Memory data files with BM25 and vector search')]
    sw = (lw - 2 * 0.3) / 3
    for i, (when, what) in enumerate(steps):
        x = X0 + i * (sw + 0.3)
        box(s, x, 5.1, sw, 1.55, fill=TINT, name=f'Cost step: {when}')
        text(s, x + 0.15, 5.24, sw - 0.3, 0.3, when, size=13, bold=True, color=NAVY)
        text(s, x + 0.15, 5.6, sw - 0.3, 1.0, what, size=13)
        if i < 2:
            arrow(s, x + sw + 0.04, 5.875, x + sw + 0.26, 5.875, color=NAVY, width=1.75)
    x = 7.65
    rw = X1 - x
    stats = [('≈ 98%', 'lower monthly AI cost: from about ₹1.5 lakh to about ₹2,500, while still '
                       'matching against the whole candidate database'),
             ('> 95%', 'less compute per search with the two-stage pipeline, recorded in the '
                       "company's letter of 28 July 2026")]
    for i, (big, desc) in enumerate(stats):
        y = Y0 + i * 1.72
        if i:
            arrow(s, x, y - 0.16, X1, y - 0.16, color=RULE, width=0.75, head=False)
        text(s, x, y, 1.95, 1.3, big, size=36, bold=True, color=NAVY, anchor='m')
        text(s, x + 2.0, y, rw - 2.0, 1.3, desc, size=13, anchor='m')
    box(s, x, 5.1, rw, 1.55, fill=GOLD_TINT, name='Call-out: quality guard')
    text(s, x + 0.25, 5.1, rw - 0.5, 1.55,
         [{'runs': 'Quality guard', 'bold': True, 'color': NAVY, 'after': 3},
          'The condition was that cost had to fall without any loss in the quality of results, '
          'so every step was checked against the reference set.'],
         size=12.5, anchor='m')
    finish(s, NOTES[9], sn)


def s_websites(prs, sn):
    s = content_slide(prs, 'Websites: Design to Launch', 4, 'Assigned Project 2')
    cw = (W - 0.5) / 3
    sites = [
        ('LuGlobe', 'navigatehr.in', 'Corporate website of Navigate HR',
         ['Designed in Figma, built in React', 'Editorial, magazine-style layout',
          'Navy, crimson, gold and warm ivory in an 80/15/5 proportion', 'Motion with Framer Motion'],
         'Live since 5 July 2026'),
        ('LuNewspaper', 'Navigate Wisdom', 'Editorial blog of Navigate HR',
         ['Headless WordPress on wisdom.navigatehr.in',
          'Staff publish; articles appear on navigatehr.in through the REST API',
          'Real reader comments and reactions'],
         'Live by 4 July 2026'),
        ('LuLandmark', 'loanswithppfs.com', 'Website of Loans with PPFS',
         ['Loan facilitation business in Gujarat with bank tie-ups',
          'Same section-by-section design and review cycle',
          'Content, forms, hosting and uptime maintained'],
         'Maintained to 16 Nov 2026'),
    ]
    for i, (ic, name, sub, bullets, status) in enumerate(sites):
        x = X0 + i * (cw + 0.25)
        box(s, x, Y0, cw, 3.15, name=f'Card: {name}')
        icon(s, ic, x + 0.25, Y0 + 0.25, 0.56)
        text(s, x + 0.95, Y0 + 0.2, cw - 1.2, 0.36, name, size=16, bold=True, color=NAVY)
        text(s, x + 0.95, Y0 + 0.56, cw - 1.2, 0.3, sub, size=11.5, color=MUTED)
        text(s, x + 0.25, Y0 + 1.05, cw - 0.5, 1.5, bullets, size=12.5, after=4, bullet=NAVY, indent=0.18)
        chip(s, x + 0.25, Y0 + 2.6, 2.7, 0.34, status, fill=GOLD, color=NAVY, size=11)
    text(s, X0, 4.95, W, 0.3, 'HOW THE BLOG WORKS: HEADLESS WORDPRESS', size=11, bold=True,
         color=MUTED, spacing=1.0)
    flow = [('Staff write in WordPress', 'wisdom.navigatehr.in'),
            ('WordPress REST API', 'serves the articles as data'),
            ('React website', 'navigatehr.in/navigate-wisdom'),
            ('Readers', "articles in the site's own design, with comments and reactions")]
    fw = 2.6
    gap = (W - 4 * fw) / 3
    for i, (head, sub) in enumerate(flow):
        x = X0 + i * (fw + gap)
        dark = i == 3
        box(s, x, 5.35, fw, 1.3, fill=NAVY if dark else WHITE, line=None if dark else NAVY,
            line_w=1.25, name=f'Blog flow: {head}')
        text(s, x + 0.15, 5.35, fw - 0.3, 1.3,
             [{'runs': head, 'bold': True, 'size': 13, 'color': GOLD if dark else NAVY, 'after': 2},
              {'runs': sub, 'size': 11.5, 'color': WHITE if dark else MUTED}],
             align='c', anchor='m')
        if i < 3:
            arrow(s, x + fw + 0.06, 6.0, x + fw + gap - 0.06, 6.0, color=NAVY, width=2)
    finish(s, NOTES[10], sn)


def s_debugging(prs, sn):
    s = content_slide(prs, 'Websites: Launch-Day Debugging', 4, 'Assigned Project 2')
    text(s, X0, 1.45, W, 0.45, 'navigatehr.in went live on 5 July 2026. Each problem below '
         'appeared only on the live server and was traced to its cause.', size=14)
    cx = [X0 + 0.85, 4.75, 9.85]
    for x, label in zip(cx, ['WHAT HAPPENED', 'ROOT CAUSE', 'OUTCOME']):
        text(s, x, 2.0, 3.0, 0.3, label, size=10.5, bold=True, color=MUTED, spacing=1.0)
    rows = [
        ('LuBug', 'Enquiry form failed',
         "A validation pattern (regular expression) did not compile on the server's newer PHP 8.4",
         'Traced and fixed'),
        ('LuClock', 'Form seemed to hang',
         "The server's mail function took about 20 seconds to respond", 'Traced and fixed'),
        ('LuShieldAlert', 'Genuine enquiries rejected as spam',
         'Browser autofill filled the hidden anti-spam (honeypot) field', 'Traced and fixed; form '
         'confirmed working end to end'),
        ('LuLock', 'Blog editor and image picker stopped working',
         "A Content Security Policy header in the main site's .htaccess also applied to the "
         'WordPress admin area', 'Fix specified: limit the policy to the public site'),
    ]
    for i, (ic, what, cause, outcome) in enumerate(rows):
        y = 2.38 + i * 0.92
        box(s, X0, y, W, 0.82, fill=TINT, radius=0.1, name=f'Problem {i + 1}: {what}')
        icon(s, ic, X0 + 0.2, y + 0.16, 0.5)
        text(s, cx[0], y, cx[1] - cx[0] - 0.15, 0.82, what, size=13, bold=True, anchor='m')
        text(s, cx[1], y, cx[2] - cx[1] - 0.25, 0.82, cause, size=12.5, anchor='m')
        text(s, cx[2], y, X1 - cx[2] - 0.15, 0.82, outcome, size=12.5, bold=True, color=NAVY, anchor='m')
    box(s, X0, 6.1, W, 0.58, fill=GOLD_TINT, radius=0.1, name='Call-out: lesson')
    text(s, X0 + 0.25, 6.1, W - 0.5, 0.58,
         [[('Lesson: ', {'bold': True, 'color': NAVY}),
           ('problems came from unexpected places, such as a server setting or a browser feature; '
            'solving them took patience and a methodical approach.', {})]],
         size=13, anchor='m')
    finish(s, NOTES[11], sn)


def s_feedback(prs, sn):
    s = content_slide(prs, 'Feedback and Future Plans', 5, 'Feedback and Future Plans')
    lw = 5.95
    text(s, X0, Y0, lw, 0.36, 'Feedback from the industry mentor', size=15, bold=True, color=NAVY)
    text(s, X0, 1.92, lw, 0.3, 'Mr. Ashish Sharma, Managing Director', size=12, color=MUTED)
    feedback = [
        'Reviewed every section of both websites himself, and asked for redesigns until each '
        'matched his vision for the brand.',
        'Chose to judge Needle on real hiring work, through a three-month live pilot from '
        '24 July 2026.',
        'Recorded the two-stage pipeline, the saving of more than 95% per search and the '
        "production launch in the company's letter of 28 July 2026.",
        'Asked that the cost fall with no loss in the quality of results, and extended the '
        'internship by three months.',
    ]
    for i, t in enumerate(feedback):
        y = 2.35 + i * 1.08
        box(s, X0, y, lw, 0.96, fill=TINT, radius=0.1, name=f'Feedback {i + 1}')
        icon(s, 'LuMessageSquare', X0 + 0.18, y + 0.25, 0.46)
        text(s, X0 + 0.82, y, lw - 1.0, 0.96, t, size=12.5, anchor='m')
    x = 6.85
    rw = X1 - x
    text(s, x, Y0, rw, 0.36, 'Future plans', size=15, bold=True, color=NAVY)
    text(s, x, 1.92, rw, 0.3, "Next steps, subject to the company's priorities", size=12, color=MUTED)
    plans = [
        ('LuRocket', 'Needle', 'Finish the pilot evaluation, then build the e-mail integration '
                               '(OAuth 2.0 sign-in)'),
        ('LuScale', 'Responsible AI', "Periodic bias and fairness reviews of Needle's suggestions"),
        ('LuShieldCheck', 'Data protection', 'Consent, retention and deletion practices under the '
                                             'DPDP Act, 2023'),
        ('LuGauge', 'Websites', 'Better performance, accessibility and search visibility'),
        ('LuGraduationCap', 'My direction', 'A career in machine learning engineering, data '
                                            'analysis and software engineering'),
    ]
    for i, (ic, head, body) in enumerate(plans):
        y = 2.35 + i * 0.86
        icon(s, ic, x, y + 0.05, 0.48)
        text(s, x + 0.68, y, rw - 0.68, 0.8,
             [{'runs': head, 'bold': True, 'color': NAVY, 'size': 13, 'after': 1}, body], size=12.5)
    finish(s, NOTES[12], sn)


def s_classroom(prs, sn):
    s = content_slide(prs, 'Classroom to Workplace', 6, 'Learning Outcomes')
    text(s, X0, 1.45, W, 0.55, 'Economics, statistics and analytics from the BSc proved directly '
         'useful in judging whether a change to a live system was worth making.', size=14)
    table(s, X0, 2.12, [3.05, 4.45, W - 7.5], [
        ['What I studied', 'Where I used it at Navigate HR', 'What it taught me'],
        ['Fixed, variable, marginal and average cost',
         "Bringing down Needle's running cost: usage-priced AI is a variable cost",
         'A feature that works technically must also make economic sense'],
        ['Measurement and descriptive statistics', 'Measuring cost and results from real use, '
         'not estimates', 'Measured figures replace assumptions'],
        ['Controlled comparison and experimental design', 'Testing changes against a fixed '
         'reference set; the live pilot', 'Holding inputs constant isolates the effect of a change'],
        ['Model evaluation', 'Deciding whether a newer AI model version should be adopted',
         'Quality has to be demonstrated, not assumed'],
        ['Programming, data handling and databases', 'Building features on real-world data',
         'Production code needs error handling, logging and reproducibility'],
        ['Ethics and data protection', 'Handling confidential and personal data from résumés',
         'Responsible AI is a design requirement, not an afterthought'],
    ], row_h=0.66, header_h=0.44, size=12, name='Table: classroom to workplace')
    finish(s, NOTES[13], sn)


def s_learnings(prs, sn):
    s = content_slide(prs, 'Challenges, Opportunities and Learnings', 6, 'Learning Outcomes')
    cw = (W - 0.5) / 3
    cols = [
        ('LuMountain', 'Challenges', [
            'Three live systems at once: a change in one could not break another',
            'At least 45 hours a week from home, alongside classes',
            'Requirements arriving as calls, messages and voice notes',
            "Late-night redesign rounds until the mentor's vision was met",
            'Back-end work with no visible result to show',
            'Confidentiality limits on what could be shared'], False),
        ('LuSprout', 'Opportunities', [
            'End-to-end ownership of an AI platform in a live pilot',
            'Two public websites, from design to launch',
            'Working directly with the Managing Director',
            'Hands-on AI product development, full-stack engineering and client work',
            'An internship extended by three months'], False),
        ('LuLightbulb', 'Learnings', [
            '**Ownership:** test before release, watch after it, fix quickly',
            'Reliability and communication matter as much as technical skill',
            'Document decisions so the reasoning is not lost',
            'Debug methodically: problems came from a server setting or a browser feature',
            'Present AI as helping recruiters do more, not replacing them'], True),
    ]
    for i, (ic, head, bullets, dark) in enumerate(cols):
        card_with_icon(s, X0 + i * (cw + 0.25), Y0, cw, 5.1, ic, head, bullets, dark=dark)
    finish(s, NOTES[14], sn)


def s_contribution(prs, sn):
    s = content_slide(prs, 'My Contribution to the Objectives', 6, 'Learning Outcomes')
    rows = [
        ['Objective', 'What I contributed', 'Result', 'Status'],
        ['More work in the same time', 'Took Needle from a Streamlit prototype to a production '
         'web app used in a live pilot', "In pilot since 24 July 2026; its effect on hiring "
         "will be known from the company's evaluation", 'In pilot'],
        ['Quality and consistency', 'Built a fixed reference set; reworked logic that did not '
         'give optimal results; tested the newer model version first', 'More consistent results',
         'Delivered'],
        ['Everyday running cost', 'Memory data files, BM25 and vector hybrid retrieval, and '
         'reworked storage and indexing', 'About ₹1.5 lakh to about ₹2,500 a month', 'Delivered'],
        ['Prototype to production', 'Production web app on MongoDB with login-based access',
         'Live since 24 July 2026', 'Delivered'],
        ['Testing and documentation', 'Reversible changes, a numbered decision log and handover '
         'notes', 'Design reasoning kept for the company', 'Delivered'],
        ['Websites (allotted project)', 'Designed, built and launched navigatehr.in and Navigate '
         'Wisdom; developed loanswithppfs.com', 'Live; maintained until 16 November 2026', 'Delivered'],
    ]
    over = {}
    for i in range(1, len(rows)):
        pilot = rows[i][3] == 'In pilot'
        over[(i, 3)] = dict(fill=GOLD if pilot else NAVY, color=NAVY if pilot else WHITE,
                            bold=True, align='c')
    table(s, X0, Y0, [2.45, 4.55, 3.65, W - 10.65], rows, row_h=0.76, header_h=0.44, size=12,
          overrides=over, name='Table: contribution to the objectives')
    finish(s, NOTES[15], sn)


def s_reflection(prs, sn):
    s = content_slide(prs, 'Critical Reflection and Growth', 6, 'Learning Outcomes')
    lw = 6.3
    text(s, X0, Y0, lw, 0.36, 'What did not go to plan, and what I did', size=14, bold=True, color=NAVY)
    items = [
        ('LuIndianRupee', 'The first design was too costly',
         'Sending résumés to the language model for every search would have cost about ₹1.5 lakh '
         'a month. Measuring cost from real usage in week 4 showed this early.'),
        ('LuRefreshCw', 'Some logic had to be reworked',
         'Logic tried at first did not produce optimal results; it was reworked over several '
         'rounds, each checked against the reference set.'),
        ('LuBug', 'Bugs appeared only in real use',
         'Several surfaced after the pilot began, so I made changes reversible and rolled back '
         'those that affected live records.'),
        ('LuMessageSquare', 'A vision that was hard to put into words',
         "The mentor's idea of Needle's interface was hard to describe, so I built short rounds "
         'of working screens that he could react to.'),
    ]
    for i, (ic, head, body) in enumerate(items):
        y = 2.05 + i * 1.15
        icon(s, ic, X0, y + 0.04, 0.48)
        text(s, X0 + 0.68, y, lw - 0.68, 1.08,
             [{'runs': head, 'bold': True, 'size': 13.5, 'color': NAVY, 'after': 2}, body], size=13)
    x = 7.15
    rw = X1 - x
    box(s, x, Y0, rw, 1.62, fill=GOLD_TINT, name='Card: still open')
    text(s, x + 0.25, Y0 + 0.18, rw - 0.5, 0.35, 'Still open', size=14, bold=True, color=NAVY)
    text(s, x + 0.25, Y0 + 0.58, rw - 0.5, 0.95, [
        "The pilot's effect on hiring is still to be evaluated",
        'E-mail integration scoped; to be built after the pilot',
        'Bias reviews and DPDP Act practices are future work'],
        size=13, after=3, bullet=NAVY, indent=0.18)
    box(s, x, 3.37, rw, 3.28, fill=NAVY, name='Card: how I grew')
    text(s, x + 0.25, 3.55, rw - 0.5, 0.35, 'How I grew', size=14, bold=True, color=GOLD)
    text(s, x + 0.25, 4.0, rw - 0.5, 2.55, [
        [('Technical: ', {'bold': True, 'color': GOLD}),
         ('running an AI platform and two public websites at once, and cutting AI cost with '
          'classical retrieval methods', {})],
        [('Professional: ', {'bold': True, 'color': GOLD}),
         ('patience through many rounds of feedback, and explaining technical progress in '
          'plain language', {})],
        [('Personal: ', {'bold': True, 'color': GOLD}),
         ('a disciplined routine for 45 hours a week alongside classes, and a clearer direction '
          'towards machine learning, data analysis and software engineering', {})]],
        size=13.5, color=WHITE, after=10)
    finish(s, NOTES[16], sn)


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
    finish(s, NOTES[17])


# ---------------------------------------------------------------- speaker notes
NOTES = {
    1: "Good morning. I am Abhimanyu Sharma, 24112309, from 5 BSc EA. This is my progress "
       "presentation on my industry internship as a Software Engineering Intern in AI and "
       "full-stack development at Navigate Human Resources Consultants, Ahmedabad. The internship "
       "ran from 13 July to 16 November 2026, and my website work for the company began earlier, "
       "on 22 June, so it covers 21 weeks. My internal guide is Prof. Milan Chakraborty, and my "
       "industry mentor was the company's Managing Director, Mr. Ashish Sharma.",
    2: "I will follow the department's agenda. First the company, then an overview of the "
       "internship: dates, role, expectations and work mode. Then my two assigned projects: "
       "Needle, the company's AI recruitment platform, and the websites. After that, the "
       "feedback I received and the plans ahead. I will end with my learning outcomes: how "
       "classroom concepts carried over to the workplace, the challenges and learnings, and a "
       "critical look at my own contribution.",
    3: "Navigate HR is an HR consultancy in Ahmedabad. Its main work is executive search, which "
       "is recruitment for senior and specialised roles. That kind of search is hard: there are "
       "few suitable people, the best of them are usually not looking for a change, and a wrong "
       "hire is expensive. So for a firm like this, technology is useful when it helps "
       "consultants review more profiles in less time while the judgement stays with them. The "
       "firm runs navigatehr.in with its blog, Navigate Wisdom, is building Needle, and assigned "
       "me the website of Loans with PPFS. I reported directly to the Managing Director.",
    4: "The formal internship began on 13 July 2026. The initial term ended on 16 August, and "
       "the company extended it by three months, to 16 November. My work on the company website "
       "had started earlier, on 22 June. My role was Software Engineering Intern in AI and "
       "full-stack development, reporting directly to the Managing Director. I worked remotely, "
       "at least 45 hours a week during the extension, alongside my classes. In its letter to "
       "the department, the company described the work in three streams: AI and software "
       "development on its internal platform, full-stack development, and web development and "
       "maintenance.",
    5: "This is how I understood the role. The work allotted was three projects: end-to-end "
       "ownership of Needle, the company website with its blog, and loanswithppfs.com. The "
       "expectations were clear: test every change before release, bring Needle's running cost "
       "down to a level fit for daily use, keep decisions documented, keep both websites "
       "running, stay reachable for at least 45 hours a week, and keep company and candidate "
       "data confidential. On the right is how it went: the website launched on 5 July, Needle "
       "went into production with a live pilot on 24 July, the company recorded the results in "
       "its letter of 28 July, the AI cost came down to about 2,500 rupees a month, and the "
       "internship was extended by three months.",
    6: "This is my progress over 21 weeks, in six phases. Weeks one to three were the websites; "
       "navigatehr.in launched on 5 July. In weeks four and five I built Needle's first "
       "prototype, a reference set to test against and the two-stage pipeline, and the pilot "
       "began on 24 July. Weeks six to eight were pilot support and the interface rework. In the "
       "extension I built the features recruiters asked for and started the memory data files. "
       "Weeks 13 to 17, highlighted, were the main cost reduction. The last four weeks were "
       "stabilisation, documentation and handover.",
    7: "My main project was Needle, the company's internal platform that helps its recruiters "
       "find suitable candidates for a role. I started it on 13 July as a Streamlit prototype of "
       "a résumé matcher. The problem statement is on the left: make it reliable and "
       "responsible, at a cost the company can afford every day, with people making the final "
       "decisions. The five objectives on the right guided my work. The platform only shortens "
       "the first reading of profiles; the decisions stay with recruiters. Needle is covered by "
       "an NDA, so I describe it at the level given in my report.",
    8: "This is how Needle finds candidates. The recruiter enters a job description. Candidate "
       "data is pre-processed once into memory data files. Stage one, hybrid retrieval, ranks "
       "the whole pool cheaply: BM25, a classical keyword-ranking method, catches exact skills, "
       "and vector search captures meaning. Only a short list goes to stage two, where the "
       "language model ranks it through the Gemini API. The final decision stays with the "
       "recruiter. The three cards below explain the design: two complementary search methods, "
       "processing data once instead of for every search, and testing every change against a "
       "fixed reference set.",
    9: "The first approach sent résumés to the language model for every search. Measured from "
       "real usage, that would have cost about 1.5 lakh rupees a month. The two-stage pipeline "
       "in week five cut the compute per search by more than 95 percent, which the company "
       "recorded in its letter of 28 July. The memory data files and hybrid retrieval in weeks "
       "12 to 17 brought the monthly cost down to about 2,500 rupees, roughly 98 percent lower, "
       "while still matching against the whole candidate database. The condition was that "
       "quality must not fall, so every step was checked against the reference set.",
    10: "My second assignment was the web presence. navigatehr.in was designed in Figma and built "
        "in React, with an editorial, magazine-style layout in the brand's four colours, and went "
        "live on 5 July. Navigate Wisdom, the blog, uses WordPress as a headless CMS: staff write "
        "in WordPress, and the React site fetches the articles through the REST API, so they "
        "appear in the site's own design, with real comments and reactions. I also developed and "
        "maintained loanswithppfs.com for Loans with PPFS, a loan facilitation business in "
        "Gujarat, through the same design and review cycle.",
    11: "Launch day taught me the most about live systems. The enquiry form failed because a "
        "validation pattern did not compile on the server's newer PHP 8.4. Then it seemed to "
        "hang, because the server's mail function took about 20 seconds to respond. Then genuine "
        "enquiries were rejected as spam, because browser autofill filled the hidden honeypot "
        "field meant to catch bots. Each was traced and fixed, and the form was confirmed working "
        "end to end. Later, the blog editor stopped working because a Content Security Policy "
        "header for the main site also applied to the WordPress admin area; I specified a fix "
        "that limits it to the public site.",
    12: "On feedback: the Managing Director reviewed every website section himself and asked for "
        "redesigns until each matched his vision; many of those rounds ran late into the night. "
        "For Needle, he chose to judge it on real hiring work through a three-month pilot, and "
        "the company recorded the pipeline and the per-search saving in its letter of 28 July. "
        "His condition for the cost work was no loss in quality, and he extended my internship "
        "by three months. The next steps are finishing the pilot evaluation and the e-mail "
        "integration, regular bias and fairness reviews, data-protection practices under the "
        "DPDP Act and website improvements. For me, the internship points to a career in machine "
        "learning, data analysis and software engineering.",
    13: "This is where my BSc showed up at work. Cost concepts from microeconomics framed the "
        "whole cost problem: usage-priced AI is a variable cost, so a feature that works can "
        "still make no economic sense. Statistics taught me to measure rather than estimate. "
        "Controlled comparison, keeping everything else fixed, is exactly how I tested changes "
        "against the reference set, and the pilot gave real-world evidence. Model evaluation "
        "decided whether to adopt a newer model version. Programming and database concepts met "
        "messy real data, and ethics and data protection became daily practice, because the "
        "platform handles personal information from résumés.",
    14: "The challenges were real: three live systems at once, at least 45 hours a week from "
        "home alongside classes, requirements that came as calls and voice notes, and redesign "
        "rounds late into the night. Much of my work, like testing and cost research, had "
        "nothing visible to show. The opportunities were just as real: owning an AI platform in "
        "a live pilot, launching two public websites and working directly with the Managing "
        "Director. My biggest learning is ownership: when a system is live, the work includes "
        "testing before release and fixing problems quickly after it. Reliability and "
        "communication mattered as much as technical skill.",
    15: "This table measures my contribution against the objectives. I took Needle from a "
        "prototype to a production app in a live pilot. Its real effect on hiring will be known "
        "only from the company's evaluation, so I have marked it as in pilot rather than claim "
        "it. Results became more consistent through the reference set and repeated rework. The "
        "cost objective was met: from about 1.5 lakh to about 2,500 rupees a month. The "
        "production version with login-based access has been live since 24 July, the decisions "
        "are documented, and the websites were delivered and maintained to the end of the "
        "internship.",
    16: "Not everything went to plan. My first design was too costly, and some early logic had "
        "to be reworked over several rounds. Bugs appeared once recruiters used the platform, "
        "which is why I made every change reversible. The mentor's vision for the interface was "
        "hard to describe, so I learnt to show working screens and improve them round by round. "
        "Some things are still open: the pilot evaluation, the e-mail integration, bias reviews "
        "and data-protection practices. I grew technically, professionally through patience and "
        "clear communication, and personally through discipline and a clearer career direction.",
    17: "To conclude, the lesson I take from this internship is that the value of technology in a "
        "business depends as much on the discipline around it as on the technology itself: "
        "testing before adopting, working carefully, protecting data and communicating clearly. "
        "Thank you. I am happy to take questions.",
}


def main():
    if not (TEMPLATE and ICON_DIR and OUT):
        raise SystemExit('usage: build_progress_deck.py <template.pptx> <icons_dir> <out.pptx>')
    missing = [(n, c) for c, names in ((WHITE, ICONS_WHITE), (NAVY, ICONS_NAVY)) for n in names
               if not os.path.exists(icon_file(n, c))]
    if missing:
        js = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'render_icons.js')
        cmds = '\n'.join(f'  node {js} {ICON_DIR} {c} ' + ' '.join(n for n, cc in missing if cc == c)
                         for c in sorted({c for _, c in missing}))
        raise SystemExit(f'{len(missing)} icons missing. Make them with (NODE_PATH set to a '
                         f'node_modules with react, react-dom, react-icons and sharp):\n{cmds}')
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
    print(f'{OUT}: {len(prs.slides)} slides')


if __name__ == '__main__':
    main()
