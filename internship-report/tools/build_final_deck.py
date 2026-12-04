#!/usr/bin/env python3
"""Build the final presentation of the internship: 18 slides, 16:9, with click-by-click
animations and formatted speaker notes.

Usage:
    python3 build_final_deck.py <out.pptx> <logo.png> <qr.png>

<logo.png> is the university logo used in the report (word/media/image9.png in
source/Internship_Report_Abhimanyu_Sharma_original.docx). <qr.png> is the QR code that opens the
presentation/ folder, made with make_qr.py --color 14213D. Appendix 3 of the report prints the
same link, so a rebuilt deck published to that folder needs no new QR code.

Look. The slides use the navigatehr.in palette and follow the rule its redesign followed: no icons
and no grids of cards, but split layouts, type, hairline rules and real material. That means
screenshots of the live websites, a timeline drawn to scale and a cost chart made of squares.
Navy carries the deck. Crimson marks labels and the numbers that matter. Gold is used only for
rules, one highlight and text on navy. Warm ivory is the one panel colour. Titles and numerals are
in Cambria and text is in Calibri. The theme holds the same colours and fonts, the slides sit in
five sections, and every content slide has the footer and slide-number placeholders.

Animation and notes work as in build_progress_deck.py, whose helpers this script uses:
- every content slide builds click by click;
- section openings use a wipe transition and the other slides fade;
- each slide's notes give its time, the key point, a CLICK cue per click and a lead-in to the
  next slide.
The script stops if a slide's cues and its clicks differ in number.

Every fact is in the built report. Needs python-pptx.
"""
import os
import sys
import uuid
from datetime import datetime, timezone
from xml.sax.saxutils import escape

from lxml import etree
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE, PP_PLACEHOLDER
from pptx.enum.text import MSO_AUTO_SIZE, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.parts.image import Image as ImageInfo
from pptx.util import Emu, Inches

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_progress_deck as kit  # noqa: E402  text, shape, animation and notes helpers

# ---------------------------------------------------------------- look
NAVY = '14213D'
NAVY_LINE = '3A4A6E'        # rules on navy
CRIMSON = 'A4161A'
GOLD = 'C9A227'             # never as text on white: too pale
IVORY = 'F3ECDD'
INK = '1C1C1C'
MUTED = '5B6576'
PALE = 'C9CFDA'             # hairlines; quiet text on navy
TINT = 'EEF1F6'
WHITE = 'FFFFFF'
RULE = PALE
HEAD, BODY = 'Cambria', 'Calibri'
SDG_COLOURS = {8: 'A21942', 9: 'FD6925', 10: 'DD1367', 4: 'C5192D', 12: 'BF8B2E'}  # the UN's own

THEME = dict(dk1=INK, lt1=WHITE, dk2=NAVY, lt2=TINT, accent1='1E3A6B', accent2=CRIMSON,
             accent3=GOLD, accent4=IVORY, accent5=MUTED, accent6=PALE, hlink=CRIMSON,
             folHlink='7A1014')

X0, X1 = 0.6, 12.733        # text edges; the slide is 13.333 in wide
W = X1 - X0
Y0 = 1.55                   # top of the content area; the footer sits at 6.98 in
FOOTER = 'Abhimanyu Sharma  ·  Industry Internship at Navigate Human Resources Consultants'
SECTIONS = [('Introduction', 1, 4), ('Websites', 5, 6), ('Needle', 7, 12), ('Reflection', 13, 16),
            ('Close', 17, 18)]


# ---------------------------------------------------------------- helpers
def text(target, x, y, w, h, paras, **fmt):
    fmt.setdefault('font', BODY)
    fmt.setdefault('color', INK)
    fmt.setdefault('size', 14)
    return kit.text(target, x, y, w, h, paras, **fmt)


def kicker(target, x, y, w, label, color=CRIMSON, size=11, align='l', h=0.3, anchor='t'):
    """Small spaced capitals that label a block."""
    return text(target, x, y, w, h, kit.tidy(label).upper(), size=size, bold=True, color=color,
                spacing=1.5, align=align, anchor=anchor, name=f'Label: {label}')


def numbered(target, x, y, w, h, n, body, size=15, num_size=24, num_color=CRIMSON, hang=0.55,
             anchor='m', name=None):
    """A Cambria numeral with the text hanging beside it, in one text box."""
    runs = [(str(n), {'font': HEAD, 'size': num_size, 'bold': True, 'color': num_color}),
            ('\t', {})] + kit.parse_runs(body)
    return text(target, x, y, w, h, [{'runs': runs, 'hang': hang}], size=size, anchor=anchor,
                name=name or f'Item {n}')


def box(target, x, y, w, h, fill=TINT, line=None, line_w=1.0, name=None):
    return kit.box(target, x, y, w, h, fill=fill, line=line, line_w=line_w, name=name)


def rule(target, x1, y1, x2, y2, color=RULE, width=0.75, name=None):
    return kit.line(target, x1, y1, x2, y2, color=color, width=width, name=name)


def arrow(target, x1, y1, x2, y2, color=NAVY, width=1.75):
    return kit.line(target, x1, y1, x2, y2, color=color, width=width, head=True, name='Arrow')


group = kit.group


def label_box(target, x, y, w, h, fill, paras, inset=0.2, anchor='m', name=None, **fmt):
    """A filled rectangle with its own text."""
    s = box(target, x, y, w, h, fill=fill, name=name)
    tf = s.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = Inches(inset)
    tf.margin_top = tf.margin_bottom = Inches(0.05)
    tf.vertical_anchor = kit.ANCHOR[anchor]
    fmt.setdefault('font', BODY)
    fmt.setdefault('color', WHITE)
    fmt.setdefault('size', 14)
    kit.fill_frame(tf, paras, **fmt)
    return s


def dot(target, cx, cy, d, fill, name=None):
    s = kit.plain(target.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - d / 2), Inches(cy - d / 2),
                                          Inches(d), Inches(d)))
    s.fill.solid()
    s.fill.fore_color.rgb = kit.rgb(fill)
    s.line.fill.background()
    if name:
        s.name = name
    return s


def screenshot(target, file, x, y, w, crop=(0, 0, 0, 0), descr=None):
    pic, h = kit.screenshot(target, file, x, y, w, crop=crop, descr=descr)
    pic.line.color.rgb = kit.rgb(RULE)
    return pic, h


def picture(slide, path, x, y, w, name, descr):
    px_w, px_h = ImageInfo.from_file(path).size
    h = w * px_h / px_w
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    pic.name = name
    pic._element.nvPicPr.cNvPr.set('descr', descr)
    return pic, h


def describe(shape, descr):
    """Alt text for a group, which python-pptx has no property for."""
    shape._element.xpath('./*[1]/p:cNvPr')[0].set('descr', descr)


# ---------------------------------------------------------------- presentation and slides
def base_presentation():
    """python-pptx's default template, widened to 16:9, with the palette and the two fonts in its
    theme and left-aligned navy titles on its master."""
    prs = Presentation()
    scale = 12192000 / prs.slide_width
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    for part in [prs.slide_master, *prs.slide_layouts]:
        for xfrm in part.shapes._spTree.xpath('./*/p:spPr/a:xfrm'):
            off, ext = xfrm.find(qn('a:off')), xfrm.find(qn('a:ext'))
            off.set('x', str(round(int(off.get('x')) * scale)))
            ext.set('cx', str(round(int(ext.get('cx')) * scale)))
    theme = prs.slide_master.part.part_related_by(RT.THEME)
    root = etree.fromstring(theme.blob)
    root.set('name', 'Navigate Internship')
    scheme = root.find('.//' + qn('a:clrScheme'))
    scheme.set('name', 'Navigate Internship')
    for el in scheme:
        for child in list(el):
            el.remove(child)
        etree.SubElement(el, qn('a:srgbClr'), val=THEME[etree.QName(el).localname])
    fonts = root.find('.//' + qn('a:fontScheme'))
    fonts.set('name', 'Navigate Internship')
    for kind, face in (('a:majorFont', HEAD), ('a:minorFont', BODY)):
        fonts.find(qn(kind)).find(qn('a:latin')).set('typeface', face)
    theme._blob = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
    lvl = prs.slide_master._element.find('.//' + qn('p:titleStyle')).find(qn('a:lvl1pPr'))
    lvl.set('algn', 'l')
    rpr = lvl.find(qn('a:defRPr'))
    rpr.set('sz', '2800')
    rpr.find(qn('a:solidFill'))[0].set('val', 'tx2')
    for ph in prs.slide_master.placeholders:
        if ph.placeholder_format.type == PP_PLACEHOLDER.TITLE:
            ph.left, ph.top, ph.width, ph.height = Inches(X0), Inches(0.4), Inches(9.3), Inches(0.85)
            body_pr = ph.text_frame._txBody.find(qn('a:bodyPr'))
            for k, v in (('anchor', 'b'), ('lIns', '0'), ('rIns', '0')):
                body_pr.set(k, v)
    return prs


def title_only(prs):
    return prs.slides.add_slide([lay for lay in prs.slide_layouts if lay.name == 'Title Only'][0])


def set_title(s, title, x, y, w, h, size=28, color=NAVY, anchor='b'):
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(x), Inches(y), Inches(w), Inches(h)
    t.name = 'Title'
    tf = t.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = kit.ANCHOR[anchor]
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = kit.tidy(title)
    kit.style_run(r, size, color, font=HEAD)


def navy_background(s):
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = kit.rgb(NAVY)


def content_slide(prs, title, section):
    """A Title Only slide: the title top left and, top right, the section it belongs to."""
    s = title_only(prs)
    set_title(s, title, X0, 0.4, 9.3, 0.85)
    text(s, 9.5, 0.9, X1 - 9.5, 0.32,
         [[(f'{section:02d}   ', {'color': CRIMSON}), (SECTIONS[section - 1][0].upper(), {})]],
         size=10.5, bold=True, color=NAVY, align='r', anchor='b', spacing=1.5, name='Section label')
    return s, kit.Reveal(s)


def add_footer(slide, n):
    """Footer and slide-number placeholders, as PowerPoint's Header and Footer dialog makes them."""
    rpr = (f'<a:rPr lang="en-IN" sz="1000" dirty="0"><a:solidFill><a:srgbClr val="{MUTED}"/>'
           f'</a:solidFill><a:latin typeface="{BODY}"/></a:rPr>')
    parts = (('ftr', 11, 'Footer', X0, 9.0, 'l', f'<a:r>{rpr}<a:t>{escape(FOOTER)}</a:t></a:r>'),
             ('sldNum', 12, 'Slide Number', X1 - 1.2, 1.2, 'r',
              f'<a:fld id="{{6D3C2A4E-1B7F-4E58-9C21-5A0B8E7F3D14}}" type="slidenum">{rpr}'
              f'<a:t>{n}</a:t></a:fld>'))
    for kind, idx, name, x, w, algn, body in parts:
        slide.shapes._spTree.append(etree.fromstring(
            f'<p:sp {kit.NSDECL}><p:nvSpPr><p:cNvPr id="{kit.next_id(slide)}" name="{name}"/>'
            '<p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            f'<p:nvPr><p:ph type="{kind}" sz="quarter" idx="{idx}"/></p:nvPr></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{int(Inches(x))}" y="{int(Inches(6.98))}"/>'
            f'<a:ext cx="{int(Inches(w))}" cy="{int(Inches(0.3))}"/></a:xfrm></p:spPr>'
            '<p:txBody><a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"/><a:lstStyle/>'
            f'<a:p><a:pPr algn="{algn}"/>{body}</a:p></p:txBody></p:sp>'))


def finish(s, n, r=None, transition='fade', footer=True):
    if footer:
        add_footer(s, n)
    clicks = r.clicks if r else []
    kit.write_notes(s, n, clicks, NOTES)
    kit.set_transition_and_timing(s, transition, clicks)


def add_sections(prs):
    ids = [sld_id.get('id') for sld_id in prs.slides._sldIdLst]
    xml = [f'<p:extLst {kit.NSDECL}><p:ext uri="{{521415D9-36F7-43E2-AB2F-B90AF26B5E84}}">'
           '<p14:sectionLst xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main">']
    for name, a, b in SECTIONS:
        guid = str(uuid.uuid5(uuid.NAMESPACE_URL, f'final-presentation/{name}')).upper()
        xml.append(f'<p14:section name="{name}" id="{{{guid}}}"><p14:sldIdLst>'
                   + ''.join(f'<p14:sldId id="{i}"/>' for i in ids[a - 1:b])
                   + '</p14:sldIdLst></p14:section>')
    xml.append('</p14:sectionLst></p:ext></p:extLst>')
    prs.part._element.append(etree.fromstring(''.join(xml)))


# ---------------------------------------------------------------- the slides
def s_title(prs, logo):
    s = title_only(prs)
    navy_background(s)
    box(s, X0, 0.55, 3.2, 1.3, fill=WHITE, name='Logo card')
    _, lh = picture(s, logo, X0 + 0.22, 0.55, 2.76, 'University logo',
                    'CHRIST (Deemed to be University), Pune Lavasa Campus')
    s.shapes[-1].top = Inches(0.55 + (1.3 - lh) / 2)
    kicker(s, X0, 2.4, 10, 'Industry internship  ·  Final presentation', color=GOLD, size=12)
    set_title(s, 'AI-Assisted Recruitment Technology and Full-Stack Web Development', X0, 2.78,
              9.0, 1.5, size=40, color=WHITE, anchor='t')     # 9 in: "Full-Stack" stays whole
    text(s, X0, 4.3, 11.4, 0.55, 'for an Executive Search Consultancy', font=HEAD, size=24,
         italic=True, color=GOLD)
    rule(s, X0, 5.22, X1, 5.22, color=NAVY_LINE, width=1)
    text(s, X0, 5.42, 5.6, 1.3, [
        {'runs': 'Abhimanyu Sharma', 'font': HEAD, 'size': 22, 'bold': True, 'color': WHITE,
         'after': 4},
        'Reg. No. 24112309  ·  5 BSc Economics & Analytics',
        'School of Sciences'], size=13, color=PALE)
    x = 6.75
    text(s, x, 5.45, X1 - x, 1.4, [
        [('Internal guide   ', {'bold': True, 'color': GOLD}),
         ('Prof. Milan Chakraborty, Assistant Professor, School of Sciences', {})],
        [('Industry mentor   ', {'bold': True, 'color': GOLD}),
         ('Mr. Ashish Sharma, Managing Director, Navigate Human Resources Consultants, Ahmedabad',
          {})]], size=13, color=WHITE, after=8)
    finish(s, 1, footer=False)


def s_company(prs):
    s, r = content_slide(prs, 'Navigate HR and my role', 1)
    lw = 5.5
    kicker(s, X0, Y0, lw, 'The company')
    text(s, X0, 1.9, lw, 0.95, 'An executive search and HR consultancy in Ahmedabad, Gujarat.',
         font=HEAD, size=24, color=NAVY)
    text(s, X0, 3.05, lw, 1.6, [
        'Focus: executive search, people operations and intelligent HR solutions for high-growth '
        'organisations.',
        'Led by **Mr. Ashish Sharma**, Managing Director and my industry mentor.'],
        size=15, after=10)
    x = 6.75
    rw = X1 - x
    rows = [('Position', 'Software Engineering Intern – AI & Full-Stack Development'),
            ('Reporting', 'Directly to the Managing Director; worked from home'),
            ('Dates', '13 July – 16 November 2026, with website work from 22 June'),
            ('Hours', 'At least 45 hours a week during the extension')]
    rh = 0.66
    with r.click(stagger=300):
        kicker(s, x, Y0, rw, 'My role')
        for i, (k, v) in enumerate(rows):
            y = 1.9 + i * rh
            g = group(s, f'Role: {k}')
            rule(g, x, y, X1, y)
            kicker(g, x, y, 1.3, k, color=MUTED, size=10, h=rh, anchor='m')
            text(g, x + 1.4, y, rw - 1.4, rh, v, size=15, anchor='m')
            if i == len(rows) - 1:
                rule(g, x, y + rh, X1, y + rh)
    stats = [('21', ' weeks', '22 June – 16 November 2026'),
             ('3', ' live systems', 'An AI platform in a pilot and two public websites'),
             ('3', '-month extension', 'Granted by the company on the basis of the work')]
    sw = W / 3
    with r.click(stagger=450):
        for i, (num, unit, desc) in enumerate(stats):
            x = X0 + i * sw
            g = group(s, f'Stat: {num}{unit}')
            rule(g, x, 4.95, x + sw - (0.35 if i < 2 else 0), 4.95, color=NAVY, width=1.5)
            text(g, x, 5.05, sw - 0.35, 1.6, [
                [(num, {'font': HEAD, 'size': 48, 'bold': True, 'color': NAVY}),
                 (unit, {'font': HEAD, 'size': 24, 'color': NAVY})],
                {'runs': desc, 'size': 14, 'color': MUTED}])
    finish(s, 2, r, 'wipe')


def s_projects(prs):
    s, r = content_slide(prs, 'Three projects, run side by side', 1)
    gap = 0.4
    cw = (W - 2 * gap) / 3
    mh = cw * 1170 / 2160       # the screenshots' height at this width
    projects = [
        (None, 'Needle', 'Internal AI recruitment platform', [
            'Built end to end: matching logic, interface and back end.',
            'From a Streamlit prototype to a production app with login.',
            'Live pilot with the recruiting team from 24 July 2026.']),
        ('a2_1_navigatehr_home.jpg', 'navigatehr.in', 'Corporate website and the Navigate Wisdom blog', [
            'Redesigned in an editorial, magazine style and built in React.',
            'Launched on 5 July 2026.',
            'Headless WordPress blog, so staff publish on their own.']),
        ('a2_3_loanswithppfs_home.jpg', 'loanswithppfs.com',
         'Website for Loans with PPFS (Prosperity Partners)', [
             'Loan facilitation business in Gujarat with bank tie-ups.',
             'Same section-by-section design cycle as navigatehr.in.',
             'Content, forms, hosting and uptime maintained throughout.']),
    ]
    xs = [X0 + i * (cw + gap) for i in range(3)]
    for x, (shot, name, sub, _) in zip(xs, projects):
        if shot:
            screenshot(s, shot, x, Y0, cw, descr=f'Home page of {name}, 4 December 2026')
        else:
            g = group(s, 'Needle: confidential')
            box(g, x, Y0, cw, mh, fill=NAVY)
            text(g, x + 0.3, Y0 + 0.25, cw - 0.6, mh - 0.5, [
                {'runs': 'CONFIDENTIAL', 'size': 11, 'bold': True, 'color': GOLD, 'spacing': 1.5,
                 'after': 4},
                {'runs': 'An internal platform, so no screenshots here. Its story is on slides 7 '
                         'to 12.', 'font': HEAD, 'size': 17, 'color': WHITE}], anchor='b')
        text(s, x, Y0 + mh + 0.14, cw, 0.4, name, font=HEAD, size=20, bold=True, color=NAVY)
        text(s, x, Y0 + mh + 0.52, cw, 0.3, sub, size=12.5, color=CRIMSON)
    for x, (_, name, _, facts) in zip(xs, projects):
        with r.click(effect='rise', dur=500):
            text(s, x, Y0 + mh + 0.95, cw, 1.6, facts, size=14, after=5, bullet=NAVY, indent=0.2,
                 name=f'Facts: {name}')
    with r.click():
        g = group(s, 'Takeaway')
        rule(g, X0, 6.25, X1, 6.25)
        text(g, X0, 6.31, W, 0.45, 'Every system was live, so each change had to be planned, '
             'tested and communicated.', font=HEAD, size=18, italic=True, color=NAVY, anchor='m')
    finish(s, 3, r)


def s_timeline(prs):
    s, r = content_slide(prs, '21 weeks in six phases', 1)
    wk = W / 21
    ly, lh = 3.95, 0.16
    phases = [
        (1, 3, '22 Jun – 12 Jul', 'Websites',
         ['navigatehr.in redesigned', 'Navigate Wisdom connected', 'loanswithppfs.com built'],
         '5 July: navigatehr.in live'),
        (4, 5, '13 – 26 Jul', 'Prototype to production',
         ['Streamlit résumé matcher', 'Production app with login'],
         '24 July: live pilot begins'),
        (6, 8, '27 Jul – 16 Aug', 'Pilot and interface rework',
         ['Bugs from real use fixed', 'Screens reworked round by round'],
         '16 August: initial term ends'),
        (9, 12, '17 Aug – 13 Sep', 'Features and cost review',
         ['Features the pilot asked for', 'Cost measured from real use', 'Memory data files begun'],
         '17 August: extension begins'),
        (13, 17, '14 Sep – 18 Oct', 'Retrieval pipeline',
         ['BM25 and vector search', 'Storage and indexing reworked'],
         'Cost down to about ₹2,500 a month'),
        (18, 21, '19 Oct – 16 Nov', 'Stabilise and hand over',
         ['Pilot evaluation, bug fixes', 'Documentation and handover'],
         '16 November: internship ends'),
    ]
    box(s, X0, ly, W, lh, fill=TINT, name='Track: 21 weeks')
    starts = [X0 + (a - 1) * wk for a, *_ in phases]
    for i, (a, b, dates, head, items, milestone) in enumerate(phases):
        x, w = starts[i], (b - a + 1) * wk
        key = i == 4
        up = i % 2 == 0
        nxt = starts[i + 2] if i + 2 < len(starts) else X1 + 0.14
        tw = min(nxt - x - 0.3, 3.8)
        with r.click(effect='wipe', dur=600):
            box(s, x + (0.03 if i else 0), ly, w - (0.03 if i else 0), lh,
                fill=GOLD if key else NAVY, name=f'Segment: weeks {a}–{b}')
        with r.then(dur=450):
            g = group(s, f'Phase {i + 1}: {head}')
            paras = [{'runs': f'WEEKS {a}–{b}', 'size': 10.5, 'bold': True, 'color': CRIMSON,
                      'spacing': 1.2},
                     {'runs': dates, 'size': 11.5, 'color': MUTED, 'after': 3},
                     {'runs': head, 'font': HEAD, 'size': 16, 'bold': True, 'color': NAVY,
                      'after': 3}]
            paras += [{'runs': t, 'size': 12.5, 'after': 1} for t in items]
            paras.append({'runs': milestone, 'size': 12.5, 'bold': True, 'before': 5,
                          'color': CRIMSON if key else NAVY})
            if up:
                rule(g, x + 0.04, 1.62, x + 0.04, ly, color=GOLD if key else RULE, width=1)
                text(g, x + 0.16, 1.5, tw, 2.3, paras, anchor='b')
            else:
                rule(g, x + 0.04, ly + lh, x + 0.04, 6.3, color=GOLD if key else RULE, width=1)
                text(g, x + 0.16, 4.3, tw, 2.1, paras)
    text(s, X0, 6.5, W, 0.32, 'Weeks 1–3 came before the formal start on 13 July 2026; the initial '
         'term ended on 16 August and was extended to 16 November.', size=11.5, italic=True,
         color=MUTED)
    finish(s, 4, r)


def s_navigatehr(prs):
    s, r = content_slide(prs, 'navigatehr.in: redesigned section by section', 2)
    sw = 6.1
    _, sh = screenshot(s, 'a2_1_navigatehr_home.jpg', X0, Y0, sw,
                       descr='Home page of navigatehr.in, 4 December 2026')
    text(s, X0, Y0 + sh + 0.05, sw, 0.28, 'navigatehr.in home page, 4 December 2026', size=10.5,
         color=MUTED)
    x = 7.15
    rw = X1 - x
    kicker(s, x, Y0, rw, 'How each section was made')
    steps = ['Reworked the Figma design into an **editorial, magazine-style** layout suited to an '
             'executive search firm.',
             'Removed the dark mode and replaced grids of cards with **asymmetric split-screen and '
             'typographic** layouts.',
             'Built each section in **React** as soon as it was approved, with motion from Framer '
             'Motion.',
             'Launched on **5 July 2026**; loanswithppfs.com then went through the same cycle.']

    def step(i):
        y = 1.9 + i * 0.86
        g = group(s, f'Step {i + 1}')
        if i:
            rule(g, x, y - 0.05, X1, y - 0.05)
        numbered(g, x, y, rw, 0.8, i + 1, steps[i], size=14.5)

    with r.click(stagger=400):
        step(0)
        step(1)
    with r.click(stagger=400):
        step(2)
        step(3)
    with r.click():
        g = group(s, 'Brand palette')
        kicker(g, X0, 5.35, sw, 'Brand palette')
        for j, (nm, fill) in enumerate([('Navy', NAVY), ('Crimson', CRIMSON), ('Gold', GOLD),
                                        ('Warm ivory', IVORY)]):
            sx = X0 + j * 1.5
            box(g, sx, 5.69, 0.34, 0.34, fill=fill, line=RULE if fill == IVORY else None,
                name=f'Swatch: {nm}')
            text(g, sx + 0.44, 5.69, 1.0, 0.34, nm, size=13, anchor='m')
        text(g, X0, 6.12, sw, 0.62, [
            'Used in an 80 / 15 / 5 proportion, so each colour keeps one role.',
            {'runs': 'Built with Figma, React, Framer Motion and headless WordPress.',
             'color': MUTED}], size=13, after=2)
    with r.click():
        g = group(s, 'Revised until it matched the vision')
        box(g, x, 5.45, rw, 1.27, fill=IVORY)
        text(g, x + 0.25, 5.45, rw - 0.5, 1.27, [
            {'runs': 'Revised until it matched the vision', 'font': HEAD, 'size': 16, 'bold': True,
             'color': NAVY, 'after': 3},
            'The Managing Director reviewed every section himself and asked for several '
            'redesigns, often in working sessions past midnight and through the night.'],
            size=13, anchor='m')
    finish(s, 5, r, 'wipe')


def s_wisdom(prs):
    s, r = content_slide(prs, 'Navigate Wisdom and launch day', 2)
    kicker(s, X0, Y0, W, 'Navigate Wisdom: a headless WordPress blog')
    flow = [('Staff write', 'in WordPress at wisdom.navigatehr.in'),
            ('REST API', 'delivers each article as data'),
            ('navigatehr.in', "shows it at /navigate-wisdom in the site's design"),
            ('Readers', 'comment and react, with real data')]
    fw = 2.65
    fg = (W - 4 * fw) / 3
    with r.click(stagger=350):
        for i, (head, sub) in enumerate(flow):
            x = X0 + i * (fw + fg)
            g = group(s, f'Blog flow: {head}')
            if i:
                arrow(g, x - fg + 0.08, 2.17, x - 0.1, 2.17)
            rule(g, x, 1.92, x + fw, 1.92, color=GOLD if i == 3 else NAVY, width=2)
            text(g, x, 2.0, fw, 0.9, [{'runs': head, 'font': HEAD, 'size': 17, 'bold': True,
                                       'color': NAVY, 'after': 1},
                                      {'runs': sub, 'size': 13, 'color': MUTED}])
    rule(s, X0, 3.08, X1, 3.08)
    lw = 8.65
    kicker(s, X0, 3.27, lw, 'Launch day, 5 July 2026: three enquiry-form faults, each traced and fixed')
    faults = ["A validation pattern failed to compile on the server's newer **PHP 8.4**.",
              "The server's mail function took **about 20 seconds**, so the form seemed to hang.",
              'Browser **autofill** filled the hidden anti-spam field, so real enquiries were '
              'rejected as spam.']
    for i, t in enumerate(faults):
        with r.click():
            numbered(s, X0, 3.65 + i * 0.72, lw, 0.66, i + 1, t, size=15, name=f'Fault {i + 1}')
    with r.click():
        text(s, X0, 5.92, lw, 0.75, [[
            ('Later:  ', {'bold': True, 'color': CRIMSON}),
            ("a security header in the main site's .htaccess also reached the WordPress admin area "
             'and broke its editor; a fix that limits the header to the public site was specified.',
             {})]], size=13.5, name='Later: the security header')
    x = 9.6
    _, ph = screenshot(s, 'deck_navigatehr_enquiry_form.jpg', x, 3.27, X1 - x,
                       crop=(0.445, 0.088, 0.127, 0.146),
                       descr='The enquiry form on navigatehr.in, 4 December 2026')
    text(s, x, 3.27 + ph + 0.05, X1 - x, 0.28, 'The enquiry form, 4 December 2026', size=10.5,
         color=MUTED)
    finish(s, 6, r)


def s_needle_goals(prs):
    s, r = content_slide(prs, 'Needle: what it had to achieve', 3)
    lw = 5.9
    kicker(s, X0, Y0, lw, 'Problem statement')
    text(s, X0, 1.9, lw, 2.3, "Develop Needle so that it supports the firm's recruiters reliably "
         'and responsibly, at a running cost suitable for everyday use, with final decisions left '
         'to people.', font=HEAD, size=23, color=NAVY, line=1.05)
    x = 7.2
    rw = X1 - x
    goals = ['Help recruiters handle more work in the same time, **not replace them**.',
             'Improve the quality and consistency of results.',
             'Bring the running cost down to a level fit for everyday use.',
             'Move from an early prototype to a secured production version, and support its pilot.',
             'Test and document every change.']
    with r.click(stagger=300):
        kicker(s, x, Y0, rw, 'Goals')
        for i, t in enumerate(goals):
            y = 1.9 + i * 0.93
            g = group(s, f'Goal {i + 1}')
            if i:
                rule(g, x, y - 0.06, X1, y - 0.06)
            numbered(g, x, y, rw, 0.84, i + 1, t, size=15)
    loop = [('Recruiter defines the need', False), ('AI suggests suitable profiles', False),
            ('Recruiter reviews and decides', True)]
    ag = 0.45
    lw3 = (lw - 2 * ag) / 3
    with r.click(stagger=400):
        kicker(s, X0, 4.5, lw, 'Human in the loop', color=MUTED)
        for i, (t, key) in enumerate(loop):
            lx = X0 + i * (lw3 + ag)
            g = group(s, f'Loop: {t}')
            if i:
                arrow(g, lx - ag + 0.07, 5.15, lx - 0.08, 5.15, color=MUTED, width=1.5)
            text(g, lx, 4.85, lw3, 0.62, t, size=15, bold=key, color=NAVY if key else INK,
                 anchor='m')
            if key:
                rule(g, lx, 5.55, lx + lw3 - 0.1, 5.55, color=GOLD, width=2.5)
    with r.then(delay=100):
        text(s, X0, 5.85, lw, 0.6, 'Needle shortens the first reading of profiles; people make '
             'every decision.', size=13, color=MUTED)
    finish(s, 7, r, 'wipe')


def s_pilot(prs):
    s, r = content_slide(prs, 'From a Streamlit prototype to a live pilot', 3)
    steps = [('Week 4', 'Streamlit prototype',
              'A recruiter enters a job description; résumés are ranked against it.'),
             ('Week 4', 'Reference set and decision log',
              'Fixed test cases for every change; a numbered log of decisions.'),
             ('Week 5', 'Production app',
              'MongoDB back end and login-based access for authorised recruiters.'),
             ('24 July 2026', 'Live pilot',
              'Three months of real hiring work with the recruiting team.'),
             ('Weeks 6–9', 'Interface rework',
              'New screens, each grouping several features, as fixes led to new needs.')]
    cw = W / 5
    ty = 2.28
    rule(s, X0, ty, X1, ty, width=1.5, name='Time line')

    def step(i):
        when, name, what = steps[i]
        x = X0 + i * cw
        pilot = i == 3
        g = group(s, f'Step {i + 1}: {name}')
        dot(g, x + 0.12, ty, 0.32 if pilot else 0.2, GOLD if pilot else NAVY)
        text(g, x, 1.55, cw - 0.2, 0.5, when, font=HEAD, size=17, bold=True, color=CRIMSON,
             anchor='b')
        text(g, x, 2.6, cw - 0.25, 1.95, [
            {'runs': name, 'font': HEAD, 'size': 17, 'bold': True, 'color': NAVY, 'after': 4},
            what], size=14)

    with r.click(stagger=400):
        step(0)
        step(1)
    for i in (2, 3, 4):
        with r.click(effect='rise', dur=500):
            step(i)
    with r.click():
        g = group(s, 'A vision that was hard to put into words')
        box(g, X0, 4.72, W, 1.95, fill=IVORY)
        kicker(g, X0 + 0.35, 4.97, W - 0.7, 'A vision that was hard to put into words')
        text(g, X0 + 0.35, 5.32, W - 0.7, 1.2, 'The Managing Director had a very different '
             'interface and set of features in mind from my first version. I built working screens '
             'he could react to and moved towards his idea round by round, while fixing bugs that '
             'surfaced even after the pilot began.', font=HEAD, size=17, color=NAVY)
    finish(s, 8, r)


def s_cost_problem(prs):
    s, r = content_slide(prs, 'The cost problem, and the first fix', 3)
    lw = 5.5
    kicker(s, X0, Y0, lw, 'The first approach')
    text(s, X0, 1.78, lw, 1.25, '₹1.5 lakh', font=HEAD, size=72, bold=True, color=CRIMSON,
         anchor='b')
    text(s, X0, 3.02, lw, 0.45, 'a month', font=HEAD, size=24, color=CRIMSON)
    text(s, X0, 3.62, lw, 1.0, 'What the first approach would have cost: every search sent '
         'candidate résumés to a language model.', size=16)
    with r.click():
        g = group(s, 'Usage-priced AI is a variable cost')
        rule(g, X0, 4.85, X0 + lw, 4.85)
        text(g, X0, 5.0, lw, 1.5, 'Usage-priced AI is a variable cost that rises with every '
             'search, unlike the mostly fixed cost of ordinary software.', font=HEAD, size=19,
             italic=True, color=NAVY)
    x = 6.75
    rw = X1 - x
    kicker(s, x, Y0, rw, 'First fix, week 5: a two-stage pipeline')
    with r.click(effect='wipe', dur=700):
        label_box(s, x, 1.95, rw, 1.0, NAVY, [
            {'runs': 'STAGE 1  ·  VECTOR SEARCH', 'size': 11, 'bold': True, 'color': GOLD,
             'spacing': 1.5, 'after': 2},
            {'runs': 'Shortlists candidates from the whole pool by meaning', 'size': 15}],
            inset=0.25, name='Stage 1: vector search')
    sw2 = 3.5
    with r.click(effect='wipe', dur=500):
        g = group(s, 'Stage 2: language model')
        arrow(g, x + rw / 2, 3.0, x + rw / 2, 3.34, color=MUTED, width=1.5)
        label_box(g, x + (rw - sw2) / 2, 3.4, sw2, 1.0, CRIMSON, [
            {'runs': 'STAGE 2  ·  LANGUAGE MODEL', 'size': 11, 'bold': True, 'spacing': 1.5,
             'after': 2},
            {'runs': 'Gemini API; ranks only the shortlist', 'size': 15}], inset=0.25)
    with r.click(effect='rise', dur=600):
        g = group(s, 'More than 95% less compute per search')
        rule(g, x, 4.78, X1, 4.78)
        text(g, x, 4.92, 2.45, 1.05, '> 95%', font=HEAD, size=54, bold=True, color=NAVY,
             anchor='m')
        text(g, x + 2.55, 4.92, rw - 2.55, 1.05, 'less compute for each search, as the company '
             'recorded in its letter of 28 July\u00a02026', size=15, anchor='m')
    finish(s, 9, r)


def s_retrieval(prs):
    s, r = content_slide(prs, 'Memory data files and hybrid retrieval', 3)
    bw = 2.12
    gap = (W - 5 * bw) / 4
    xs = [X0 + i * (bw + gap) for i in range(5)]
    cy = 3.2                     # boxes are centred on this line
    steps = [  # name, what it does, height (how much candidate data the step handles), style
        ('Candidate database', 'The whole pool is matched on every search', 2.9, 'input'),
        ('Memory data files', 'Compact, pre-processed records, so profiles are not processed '
                              'again each time', 2.25, 'tint'),
        ('Hybrid retrieval', 'BM25 for exact skills and keywords, plus vector search for overall '
                             'meaning', 2.25, 'core'),
        ('Language model', 'Ranks only the small shortlist that retrieval returns', 1.5, 'tint'),
        ('Personalised results', 'Shown to the recruiter in the app', 1.32, 'ivory'),
    ]

    def step(i):
        name, what, h, kind = steps[i]
        x, y = xs[i], cy - h / 2
        g = group(s, f'Step {i + 1}: {name}')
        if i:
            arrow(g, x - gap + 0.06, cy, x - 0.06, cy)
        fill = {'input': WHITE, 'tint': TINT, 'core': NAVY, 'ivory': IVORY}[kind]
        box(g, x, y, bw, h, fill=fill, line=NAVY if kind == 'input' else None, line_w=1.25,
            name=f'Box: {name}')
        core = kind == 'core'
        text(g, x + 0.1, y, bw - 0.2, h, [
            {'runs': name, 'font': HEAD, 'size': 15, 'bold': True, 'color': GOLD if core else NAVY,
             'after': 3},
            {'runs': what, 'size': 12.5, 'color': WHITE if core else INK}], align='c', anchor='m')

    with r.click(stagger=400):
        step(0)
        step(1)
    with r.then():
        text(s, X0, cy + 1.45 + 0.08, W, 0.3, 'Box height: how much candidate data each step '
             'handles', size=11.5, italic=True, color=MUTED, align='c')
    with r.click():
        step(2)
    with r.click(stagger=400):
        step(3)
        step(4)
    notes = [('Stored once, queried in small steps',
              'Data is stored once and indexed, then queried in small, targeted steps.'),
             ('Checked at every step',
              'Every step was checked against the reference set, so quality held as the cost fell.')]
    nw = (W - 0.6) / 2
    with r.click(stagger=400):
        for i, (head, body) in enumerate(notes):
            x = X0 + i * (nw + 0.6)
            g = group(s, f'Principle: {head}')
            rule(g, x, 5.2, x + nw, 5.2, color=NAVY, width=1.5)
            text(g, x, 5.3, nw, 1.3, [{'runs': head, 'font': HEAD, 'size': 17, 'bold': True,
                                       'color': NAVY, 'after': 3}, body], size=14.5)
    finish(s, 10, r)


def s_cost_result(prs):
    s, r = content_slide(prs, 'From ₹1.5 lakh to about ₹2,500 a month', 3)
    kicker(s, X0, Y0, 6, 'Monthly AI running cost')
    text(s, X0, 1.84, 6.2, 0.32, 'Each square is ₹2,500 a month', size=13, color=MUTED)
    sq, pitch = 0.46, 0.56
    cells = [(X0 + c * pitch, 2.3 + row * pitch) for row in range(6) for c in range(10)]
    with r.click(effect='wipe', dur=1200):
        g = group(s, 'Sixty squares: the first approach')
        for cx, cy in cells:
            box(g, cx, cy, sq, sq, fill=NAVY)
    describe(g, 'Sixty squares of ₹2,500: the first approach, about ₹1.5 lakh a month')
    with r.then(dur=400):
        text(s, X0, 5.72, 6.3, 0.36, [[('First approach:  ', {'bold': True, 'color': NAVY}),
                                       ('about ₹1.5 lakh a month, 60 squares', {})]], size=15,
             name='Label: first approach')
    with r.click(dur=900):
        g = group(s, 'One square: hybrid retrieval')
        for k, (cx, cy) in enumerate(cells):
            if k:
                box(g, cx, cy, sq, sq, fill=WHITE, line=RULE, line_w=1)
            else:
                box(g, cx, cy, sq, sq, fill=GOLD)
    describe(g, 'One square of ₹2,500 left: hybrid retrieval, about ₹2,500 a month')
    with r.then(dur=400):
        text(s, X0, 6.12, 6.3, 0.36, [[('Hybrid retrieval:  ', {'bold': True, 'color': CRIMSON}),
                                       ('about ₹2,500 a month, 1 square', {})]], size=15,
             name='Label: hybrid retrieval')
    x = 7.3
    rw = X1 - x
    results = [('≈ 98%', 54, 'lower monthly AI running cost', Y0),
               ('Whole database', 30, 'still matched on every search, with personalised results',
                3.3),
               ('No drop in quality', 30, 'every step checked against the reference set before '
                                          'adoption', 4.85)]
    with r.click(effect='rise', dur=600, stagger=500):
        for big, size, small, y in results:
            g = group(s, f'Result: {big}')
            rule(g, x, y, X1, y, color=NAVY, width=1.5)
            text(g, x, y + 0.08, rw, 1.4, [
                {'runs': big, 'font': HEAD, 'size': size, 'bold': True, 'color': NAVY},
                {'runs': small, 'size': 15}])
    finish(s, 11, r)


def s_hurdles(prs):
    s, r = content_slide(prs, 'Hurdles cleared on a live system', 3)
    hx, hw = X0 + 0.55, 4.2
    dx = 5.75
    dw = X1 - dx
    kicker(s, hx, Y0, hw, 'Hurdle', color=MUTED)
    kicker(s, dx, Y0, dw, 'What I did')
    rows = [
        ('Inconsistent early results', 'Logic reworked over several rounds; each change checked '
                                       'against a fixed reference set first.'),
        ('A newer AI model version', 'Compared with the current one on the same reference set, '
                                     'then adopted on evidence.'),
        ('Changes on live data', 'Made reversible; rolled back when live records changed '
                                 'unexpectedly, then checked again.'),
        ('Keeping decisions consistent', 'A numbered decision log, read at the start of every '
                                         'work session.'),
        ('E-mail integration request', 'Scoped with OAuth 2.0 sign-in, so passwords are never '
                                       'handled; release after the pilot.'),
        ('Progress with nothing to show', 'Regular plain-language updates to the Managing '
                                          'Director on tests, rollbacks and cost.'),
    ]
    y0, rh = 1.92, 0.77
    for i in range(len(rows) + 1):
        rule(s, X0, y0 + i * rh, X1, y0 + i * rh)
    for i, (hurdle, _) in enumerate(rows):
        y = y0 + i * rh
        text(s, X0, y, 0.5, rh, str(i + 1), font=HEAD, size=24, bold=True, color=CRIMSON,
             anchor='m')
        text(s, hx, y, hw, rh, hurdle, font=HEAD, size=16, bold=True, color=NAVY, anchor='m')

    def did(i):
        y = y0 + i * rh
        g = group(s, f'What I did {i + 1}')
        rule(g, dx - 0.62, y + rh / 2, dx - 0.15, y + rh / 2, color=GOLD, width=2)
        text(g, dx, y, dw, rh, rows[i][1], size=14.5, anchor='m')

    for a in (0, 2, 4):
        with r.click(stagger=450):
            did(a)
            did(a + 1)
    finish(s, 12, r)


def s_challenges(prs):
    s, r = content_slide(prs, 'Challenges and opportunities', 4)
    lw = 6.4
    kicker(s, X0, Y0, lw, 'Challenges')
    challenges = ['Section designs revised many times, often through the night.',
                  'An interface vision that was hard to put into words.',
                  'Bugs that appeared only in real use, even after the pilot began.',
                  'At least 45 hours a week of remote work alongside classes.',
                  'Requirements arriving informally, by call, message and voice note.',
                  'Strict confidentiality around Needle and candidate data.']

    def challenge(i):
        y = 1.92 + i * 0.75
        g = group(s, f'Challenge {i + 1}')
        if i:
            rule(g, X0, y - 0.04, X0 + lw, y - 0.04)
        numbered(g, X0, y, lw, 0.7, i + 1, challenges[i], size=15.5, num_size=22)

    with r.click(stagger=350):
        for i in range(3):
            challenge(i)
    with r.click(stagger=350):
        for i in range(3, 6):
            challenge(i)
    px = 7.45
    pw = X1 - px
    with r.click():
        g = group(s, 'Opportunities panel')
        box(g, px, Y0, pw, 5.1, fill=NAVY)
        kicker(g, px + 0.4, Y0 + 0.35, pw - 0.8, 'Opportunities', color=GOLD)
    opportunities = ['Internship extended by three months, to 16 November 2026.',
                     'End-to-end ownership of an AI product and two live websites.',
                     'Hands-on AI product development, full-stack engineering and client work.',
                     'A clearer direction: machine learning engineering, data analysis and '
                     'software engineering.']
    with r.then(stagger=300):
        for j, t in enumerate(opportunities):
            y = Y0 + 0.8 + j * 1.05
            g = group(s, f'Opportunity {j + 1}')
            rule(g, px + 0.4, y, px + pw - 0.4, y, color=NAVY_LINE, width=1)
            text(g, px + 0.4, y + 0.1, pw - 0.8, 0.92, t, font=HEAD, size=17, color=WHITE)
    finish(s, 13, r, 'wipe')


def s_classroom(prs):
    s, r = content_slide(prs, 'From the classroom to the workplace', 4)
    cols = [(X0, 3.75, 'Concept from the programme'), (4.55, 3.9, 'Where I used it'),
            (8.65, X1 - 8.65, 'What it taught me')]
    for x, w, label in cols:
        kicker(s, x, Y0, w, label, color=MUTED)
    rows = [
        ('Fixed, variable, marginal and average cost', "Bringing down Needle's running cost",
         'A feature that works technically must also make economic sense'),
        ('Measurement and descriptive statistics', 'Measuring cost and results from real use',
         'Measured figures replace assumptions; averages need their variation'),
        ('Controlled comparison and experimental design', 'The fixed reference set and the live '
         'pilot', 'Holding inputs constant isolates the effect of a change'),
        ('Model evaluation', 'Deciding whether to adopt a newer model version',
         'Quality has to be demonstrated, not assumed'),
        ('Programming and data handling', 'Building application features',
         'Production code needs error handling, logging and reproducibility'),
        ('Database concepts', 'Working with real-world data',
         'Real-world data rarely fits a neat structure'),
        ('Ethics and data protection', 'Handling confidential and personal data',
         'Responsible use of AI is a design requirement'),
    ]
    y0, rh = 1.92, 0.65
    rule(s, X0, y0, X1, y0)

    def row(i):
        y = y0 + i * rh
        concept, used, taught = rows[i]
        g = group(s, f'Row {i + 1}: {concept}')
        if i == 0:  # the link the whole deck turns on
            box(g, X0 - 0.15, y, W + 0.3, rh, fill=IVORY)
        text(g, cols[0][0], y, cols[0][1] - 0.2, rh, concept, font=HEAD, size=15, bold=True,
             color=NAVY, anchor='m')
        text(g, cols[1][0], y, cols[1][1] - 0.2, rh, used, size=14, anchor='m')
        text(g, cols[2][0], y, cols[2][1], rh, taught, size=14, italic=True, anchor='m')
        rule(g, X0, y + rh, X1, y + rh)

    for block in ((0, 1), (2, 3), (4, 5, 6)):
        with r.click(stagger=400):
            for i in block:
                row(i)
    finish(s, 14, r)


def s_learnt(prs):
    s, r = content_slide(prs, 'What I learnt', 4)
    gap = 0.45
    cw = (W - 2 * gap) / 3
    cols = [
        ('Application', ['Building software people rely on in their work.',
                         'Treating running cost as a design requirement.',
                         'Testing before adopting: sound-looking logic can fail in practice.',
                         'Reversible changes and rollbacks on live systems.',
                         'Turning informal feedback into clear tasks.']),
        ('Concepts', ['Text as vectors, compared by meaning.',
                      'Language models: output varies between runs and with wording.',
                      'Evaluation: reference cases, precision and recall, offline tests and pilots.',
                      'The economics of usage-priced AI services.',
                      'Responsible AI and data protection in hiring.']),
        ('Tools', ['Python, JavaScript and PHP', 'React, Framer Motion and Figma',
                   'Streamlit, MongoDB and the Gemini\u00a0API',
                   'Headless WordPress, its REST\u00a0API and WPCode',
                   'Git, Linux servers, Apache and HTTPS']),
    ]
    for i, (head, items) in enumerate(cols):
        x = X0 + i * (cw + gap)
        with r.click(effect='rise', dur=600):
            g = group(s, f'Column: {head}')
            if i:
                rule(g, x - gap / 2, Y0, x - gap / 2, 6.65)
            text(g, x, Y0 - 0.05, cw, 0.5, head, font=HEAD, size=24, bold=True, color=NAVY)
            rule(g, x, 2.13, x + 0.7, 2.13, color=GOLD, width=2.5)
            if head != 'Tools':
                text(g, x, 2.33, cw, 4.3, items, size=15, after=10, bullet=NAVY, indent=0.22)
            else:   # the tools as a set list, one group to a line
                for j, t in enumerate(items):
                    y = 2.33 + j * 0.84
                    if j:
                        rule(g, x, y - 0.06, x + cw, y - 0.06)
                    text(g, x, y, cw, 0.74, t, font=HEAD, size=17, color=NAVY, anchor='m')
    finish(s, 15, r)


def s_sdgs(prs):
    s, r = content_slide(prs, 'Alignment with the SDGs', 4)
    sdgs = [(8, 'Decent Work and Economic Growth',
             'Recruiters find suitable candidates more quickly and consistently', '8.2 · 8.5 · 8.10'),
            (9, 'Industry, Innovation and Infrastructure',
             'A small consultancy runs its own AI platform, at about ₹2,500 a month', '9.5 · 9.b'),
            (10, 'Reduced Inequalities',
             'The whole pool is searched consistently; people make every decision', '10.2 · 10.3'),
            (4, 'Quality Education',
             'Classroom concepts applied in a live business, building practical skills', '4.4'),
            (12, 'Responsible Consumption and Production',
             'Far fewer model calls, so less computing for each search', '12.2')]
    gap = 0.3
    cw = (W - 4 * gap) / 5

    def column(i):
        n, title, what, targets = sdgs[i]
        x = X0 + i * (cw + gap)
        g = group(s, f'SDG {n}: {title}')
        if i:
            rule(g, x - gap / 2, Y0, x - gap / 2, 6.0)
        label_box(g, x, Y0, 0.95, 0.95, SDG_COLOURS[n],
                  [{'runs': str(n), 'size': 32, 'bold': True}], align='c', inset=0,
                  name=f'SDG {n} square')
        text(g, x + 1.07, Y0, cw - 1.07, 0.95, f'SDG {n}', size=12, bold=True,
             color=MUTED, anchor='b', spacing=1.0)
        text(g, x, 2.65, cw, 0.9, title, font=HEAD, size=16, bold=True, color=NAVY)
        text(g, x, 3.6, cw, 1.45, what, size=14)
        kicker(g, x, 5.1, cw, 'Targets', color=MUTED, size=10)
        text(g, x, 5.38, cw, 0.42, targets, font=HEAD, size=17, bold=True, color=NAVY)

    with r.click(stagger=350):
        for i in range(3):
            column(i)
    with r.click(stagger=350):
        for i in (3, 4):
            column(i)
    text(s, X0, 6.3, W, 0.32, 'Target numbers as in the 2030 Agenda, UN resolution A/RES/70/1. '
         'Chapter 4 of the report explains how the work meets each one.', size=12, italic=True,
         color=MUTED)
    finish(s, 16, r)


def s_conclusion(prs):
    s, r = content_slide(prs, 'Conclusion and next steps', 5)
    lw = 6.35
    kicker(s, X0, Y0, lw, 'What the internship delivered')
    delivered = ['Needle went from an early prototype to a **secured production platform** in a '
                 'live pilot.',
                 'Its AI running cost fell from around ₹1.5 lakh to **about ₹2,500 a month**, '
                 'without loss of quality.',
                 'navigatehr.in and Navigate Wisdom were designed, launched and maintained; '
                 'loanswithppfs.com was developed and maintained.',
                 'The company **extended the internship** by three months.']
    with r.click(stagger=350):
        for i, t in enumerate(delivered):
            y = 1.92 + i * 0.95
            g = group(s, f'Delivered {i + 1}')
            if i:
                rule(g, X0, y - 0.05, X0 + lw, y - 0.05)
            numbered(g, X0, y, lw, 0.88, i + 1, t, size=15)
    px = 7.4
    pw = X1 - px
    with r.click():
        g = group(s, 'Next steps')
        box(g, px, Y0, pw, 4.17, fill=IVORY)
        kicker(g, px + 0.35, Y0 + 0.3, pw - 0.7, 'Next steps')
        text(g, px + 0.35, Y0 + 0.72, pw - 0.7, 3.3, [
            'Complete the pilot evaluation and build the features requested during it, such as '
            'the e-mail integration.',
            "Periodic reviews of Needle's suggestions for bias and fairness.",
            'Consent, retention and deletion practices under the DPDP Act, 2023.',
            'Better website performance, accessibility and search visibility.'],
            size=15, after=16, bullet=CRIMSON, indent=0.22)
    with r.click():
        g = group(s, 'The lesson')
        rule(g, X0, 5.95, X1, 5.95)
        text(g, X0, 6.03, W, 0.75, '“The value of technology in a business depends as much on the '
             'discipline around it as on the technology itself.”', font=HEAD, size=19,
             italic=True, color=NAVY, anchor='m')
    finish(s, 17, r, 'wipe')


def s_thanks(prs, qr):
    s = title_only(prs)
    navy_background(s)
    set_title(s, 'Thank you', X0, 1.5, 7.6, 1.3, size=60, color=WHITE)
    text(s, X0, 2.9, 7.6, 0.6, 'Questions and discussion', font=HEAD, size=26, italic=True,
         color=GOLD)
    rule(s, X0, 4.25, X0 + 7.3, 4.25, color=NAVY_LINE, width=1)
    text(s, X0, 4.45, 7.3, 1.2, [
        {'runs': 'Abhimanyu Sharma', 'font': HEAD, 'size': 22, 'bold': True, 'color': WHITE,
         'after': 4},
        'Reg. No. 24112309  ·  5 BSc Economics & Analytics'], size=14, color=PALE)
    cx, cyy, cw, ch = 9.05, 1.35, 3.4, 4.25
    box(s, cx, cyy, cw, ch, fill=WHITE, name='QR card')
    q = 2.8
    picture(s, qr, cx + (cw - q) / 2, cyy + 0.3, q, 'QR code',
            'QR code that opens the presentation folder on GitHub, with these slides and the '
            'report')
    text(s, cx, cyy + 0.3 + q + 0.22, cw, 0.9, [
        {'runs': 'Scan for these slides', 'bold': True, 'size': 15, 'color': NAVY},
        {'runs': 'and the full internship report', 'size': 13, 'color': MUTED}], align='c')
    finish(s, 18, footer=False)


# ---------------------------------------------------------------- speaker notes
# As in build_progress_deck.py. sec: seconds to spend on the slide. point: the one thing to get
# across. open: what to say as the slide appears. clicks: one (cue, lines) pair per click, in the
# animation's order. careful: a warning. next: the sentence that leads into the next slide.
NOTES = {
    1: dict(
        sec=30,
        point='Who you are, where you interned, and what the work was.',
        open=["Good morning. I'm Abhimanyu Sharma, 24112309, from 5 BSc Economics and Analytics.",
              'This is the final presentation of my industry internship at **Navigate Human '
              'Resources Consultants, Ahmedabad**.',
              'The work: AI-assisted recruitment technology and full-stack web development for an '
              'executive search consultancy.',
              'Internal guide: Prof. Milan Chakraborty. Industry mentor: Mr. Ashish Sharma, the '
              'Managing Director.'],
        next='First, the company and my role.'),
    2: dict(
        sec=50,
        point='An executive search firm, and a role that reported straight to its Managing '
              'Director.',
        open=['Navigate HR is an executive search and HR consultancy in **Ahmedabad**.',
              'Its focus: executive search, people operations and intelligent HR solutions for '
              'high-growth organisations.'],
        clicks=[('My role', [
                    'Software Engineering Intern in AI and full-stack development, reporting '
                    '**directly to the Managing Director**, from home.',
                    '13 July to 16 November 2026; the website work began earlier, on **22 June**.',
                    'At least **45 hours a week** during the extension.']),
                ('Three numbers', [
                    '**21 weeks** in all.',
                    '**Three live systems**: an AI platform in a pilot and two public websites.',
                    'A **three-month extension**, granted by the company on the basis of the '
                    'work.'])],
        next='Here are the three systems.'),
    3: dict(
        sec=50,
        point='Three live systems at the same time: one AI platform and two websites.',
        open=['Three projects, side by side. Needle has no screenshot: it is internal and '
              'confidential.'],
        clicks=[('Needle', [
                    "The company's AI recruitment platform, which I built **end to end**: "
                    'matching logic, interface and back end.',
                    'Prototype, then a production app with login; live pilot from **24 July**.']),
                ('navigatehr.in', [
                    'The corporate website and its blog, redesigned in an editorial style, built '
                    'in React and launched on **5 July 2026**.']),
                ('loanswithppfs.com', [
                    'For Loans with PPFS, a loan facilitation business in Gujarat; same design '
                    'cycle, maintained throughout.']),
                ('The takeaway', [
                    'Everything was live, so **each change had to be planned, tested and '
                    'communicated**.'])],
        careful='Needle is confidential: say no more about it than the slides do.',
        next='Here is how the 21 weeks were spent.'),
    4: dict(
        sec=60,
        point='Six phases. The biggest result, the cost cut, came in weeks 13 to 17.',
        open=['The bar is drawn to scale: each segment is as long as its phase.'],
        clicks=[('Weeks 1–3: websites', [
                    'navigatehr.in live on **5 July**, the blog connected, loanswithppfs.com '
                    'built: all before the formal start.']),
                ('Weeks 4–5: prototype to production', [
                    'A Streamlit résumé matcher, then a production app. **Pilot from 24 July.**']),
                ('Weeks 6–8: the pilot', [
                    'Bugs from real use; screens reworked. Initial term ended **16 August**.']),
                ('Weeks 9–12: the extension', [
                    'Pilot features, cost measured from real use, memory data files begun.']),
                ('Weeks 13–17: the gold segment', [
                    'BM25 and vector search: cost down to **about ₹2,500 a month**.']),
                ('Weeks 18–21: handover', [
                    'Pilot evaluation, fixes, documentation; handover by **16 November**.'])],
        next='First, the websites.'),
    5: dict(
        sec=55,
        point="Every section was designed, reviewed and rebuilt until it matched the Managing "
              "Director's vision.",
        open=["This is navigatehr.in today, the company's corporate website."],
        clicks=[('Design', [
                    'I reworked the Figma design into an **editorial, magazine-style** layout '
                    'suited to an executive search firm.',
                    'No dark mode, no grids of cards: split screens and type instead.']),
                ('Build and launch', [
                    'Each section was built in **React** as soon as it was approved, with motion '
                    'from Framer Motion.',
                    'Launched on **5 July 2026**; loanswithppfs.com then went through the same '
                    'cycle.']),
                ('The palette', [
                    'Navy, crimson, gold and warm ivory, in an **80 / 15 / 5** proportion, so '
                    'each colour keeps one role. These slides use the same palette.']),
                ('Revised until it matched', [
                    'The Managing Director reviewed **every section himself** and asked for '
                    'several redesigns, often in sessions past midnight.'])],
        next="The site also carries the company's blog."),
    6: dict(
        sec=60,
        point='Launch day showed faults that only a live server reveals; each was traced to its '
              'cause.',
        open=["Navigate Wisdom is the company's blog, built as **headless WordPress**."],
        clicks=[('How the blog works', [
                    'Staff write in WordPress; the **REST API** delivers each article as data.',
                    'navigatehr.in shows it in its own design; readers comment and react.']),
                ('Fault 1', [
                    "Launch day, 5 July: a validation pattern failed to compile on the server's "
                    'newer **PHP 8.4**.']),
                ('Fault 2', [
                    'The form seemed to hang: the mail function took **about 20 seconds**.']),
                ('Fault 3', [
                    'Browser **autofill** filled the hidden anti-spam field, so real enquiries '
                    'were rejected. All three were fixed.']),
                ('Later', [
                    'A security header in .htaccess also reached the WordPress admin and broke '
                    'its editor; I **specified** a fix that limits it to the public site.'])],
        careful='The header fix was specified, not applied.',
        next='Now the main project, Needle.'),
    7: dict(
        sec=45,
        point='The goal was never just to build an AI. It had to be reliable, responsible and '
              'affordable, with people deciding.',
        open=["The problem statement: develop Needle so that it supports the firm's recruiters "
              'reliably and responsibly, at a running cost suitable for everyday use, **with '
              'final decisions left to people**.'],
        clicks=[('Five goals', [
                    'More work in the same time, **not replacing recruiters**.',
                    'Better and more consistent results, at a running cost fit for everyday use.',
                    'From prototype to a **secured production version** with its pilot, with '
                    'every change tested and documented.']),
                ('Human in the loop', [
                    'The recruiter defines the need, the AI suggests suitable profiles, and '
                    '**the recruiter reviews and decides**.'])],
        careful='Needle is confidential. Keep to what is on the slides.',
        next="Here's how it went from a prototype to a live pilot."),
    8: dict(
        sec=55,
        point='Two weeks from prototype to production, then a live pilot that shaped the '
              'interface.',
        clicks=[('Week 4', [
                    'A **Streamlit prototype**: enter a job description, and résumés are ranked '
                    'against it.',
                    'The same week: a **reference set** of test cases and a numbered **decision '
                    'log**.']),
                ('Week 5', [
                    'A **production app**: MongoDB back end, and login-based access for '
                    'authorised recruiters.']),
                ('24 July 2026', [
                    'The **live pilot**: three months of real hiring work with the recruiting '
                    'team.']),
                ('Weeks 6–9', [
                    'The interface was reworked: new screens, each grouping several features, as '
                    'fixes led to new needs.']),
                ('A vision that was hard to put into words', [
                    'He had a very different interface in mind, so I built **working screens he '
                    'could react to** and moved towards it round by round.'])],
        next='Then came the cost problem.'),
    9: dict(
        sec=55,
        point='The first design worked, but it would have cost about ₹1.5 lakh a month.',
        open=['My first approach sent candidate résumés to a language model on **every search**.',
              'That would have cost **about ₹1.5 lakh a month**.'],
        clicks=[('Why it cost so much', [
                    'Usage-priced AI is a **variable cost**: it rises with every search, unlike '
                    'the mostly fixed cost of ordinary software.']),
                ('Stage 1', [
                    'The first fix, in week 5: **vector search** shortlists candidates from the '
                    'whole pool by meaning.']),
                ('Stage 2', [
                    'Only the shortlist goes to the **language model**, through the Gemini '
                    'API.']),
                ('The result', [
                    '**More than 95% less compute** for each search, as the company recorded in '
                    'its letter of 28 July 2026.'])],
        next='The bigger saving came later, from how the data is stored and searched.'),
    10: dict(
        sec=55,
        point='Process the data once, search it cheaply, and send only a small shortlist to the '
              'AI.',
        open=["Needle's search today. Box heights show the data at each step."],
        clicks=[('Database and memory data files', [
                    'The **whole candidate pool** is matched on every search.',
                    'Compact memory data files, so profiles are **not processed again**.']),
                ('Hybrid retrieval', [
                    '**BM25** catches exact skills; **vector search** catches meaning.']),
                ('Language model and results', [
                    'The language model ranks **only the small shortlist**; the recruiter sees '
                    'personalised results.']),
                ('Two principles', [
                    'Data is stored once and indexed, then queried in small steps.',
                    'Each step checked against the **reference set**: quality held.'])],
        careful='Stay at the level of the slide: method names, no code or data.',
        next='So what did that do to the cost?'),
    11: dict(
        sec=45,
        point='About ₹1.5 lakh a month became about ₹2,500: one sixtieth.',
        open=['Each square is ₹2,500 of monthly AI running cost.'],
        clicks=[('The first approach', [
                    'The first approach: **60 squares**, about ₹1.5 lakh a month.']),
                ('Hybrid retrieval', [
                    'Hybrid retrieval: **one square**, about ₹2,500 a month.']),
                ('What it means', [
                    'About **98% lower**.',
                    'The whole database is still matched on every search, with personalised '
                    'results.',
                    'And **no drop in quality**: every step was checked against the reference '
                    'set before adoption.'])],
        next='None of this was smooth: it all happened on a live system.'),
    12: dict(
        sec=50,
        point='On a live system, every change needed evidence and a way back.',
        open=['On the left, six hurdles. On the right, what I did about each.'],
        clicks=[('Results and a newer model', [
                    'Inconsistent early results: the logic was reworked over several rounds, each '
                    'change checked against a **fixed reference set** first.',
                    'A newer AI model version was compared on the same set and **adopted on '
                    'evidence**.']),
                ('Live data and decisions', [
                    'Changes were **reversible**. When live records changed unexpectedly, I '
                    'rolled back and re-checked.',
                    'A numbered **decision log**, read at the start of every work session.']),
                ('E-mail and progress', [
                    'The e-mail integration request was scoped with **OAuth 2.0** sign-in, so '
                    'passwords are never handled; it is due after the pilot.',
                    'When there was nothing to show, I gave the Managing Director regular '
                    'plain-language updates on tests, rollbacks and cost.'])],
        next='Looking back on the whole internship.'),
    13: dict(
        sec=45,
        point='The challenges were real, and so were the opportunities that came with them.',
        clicks=[('Challenges 1 to 3', [
                    'Designs revised many times, often through the night.',
                    'An interface vision that was hard to put into words.',
                    'Bugs that appeared only in real use, even after the pilot began.']),
                ('Challenges 4 to 6', [
                    'At least **45 hours a week** of remote work alongside classes.',
                    'Requirements arriving informally, by call, message and voice note.',
                    'Strict confidentiality around Needle and candidate data.']),
                ('Opportunities', [
                    'The internship was **extended by three months**.',
                    'End-to-end ownership of an AI product and two live websites, and hands-on '
                    'product, engineering and client work.',
                    'A clearer direction: machine learning engineering, data analysis and '
                    'software engineering.'])],
        next='Where did my degree come in?'),
    14: dict(
        sec=50,
        point='Economics, statistics and ethics from the programme shaped real decisions.',
        open=['Seven concepts from the programme, where I used them, and what they taught me.'],
        clicks=[('Cost and measurement', [
                    'Fixed, variable, marginal and average cost framed **Needle\'s running '
                    'cost**: a feature must also make economic sense. That is the shaded row.',
                    'Measuring from real use replaced assumptions; averages need their '
                    'variation.']),
                ('Experiments and evaluation', [
                    'The reference set and the pilot are **controlled comparisons**: hold the '
                    'inputs constant to isolate a change.',
                    'Model evaluation decided whether to adopt a newer model: quality has to be '
                    'shown.']),
                ('Code, data and ethics', [
                    'Production code needs error handling, logging and reproducibility; real data '
                    'rarely fits a neat structure.',
                    'Handling personal data made **responsible AI a design requirement**.'])],
        next='What I take away.'),
    15: dict(
        sec=40,
        point='What I learnt falls into three kinds: application, concepts and tools.',
        clicks=[('Application', [
                    'Software people rely on; running cost as a design requirement; **test before '
                    'adopting**; reversible changes; informal feedback turned into tasks.']),
                ('Concepts', [
                    'Text as vectors; language models whose output varies; evaluation with '
                    'reference cases, precision and recall; the economics of usage-priced AI; '
                    'responsible AI in hiring.']),
                ('Tools', [
                    'Name one or two, not the list: say, React for the websites and MongoDB with '
                    'the Gemini API for Needle.'])],
        next='How this work connects to the SDGs.'),
    16: dict(
        sec=45,
        point='The work connects to five SDGs; chapter 4 of the report explains each.',
        clicks=[('SDGs 8, 9 and 10', [
                    '**8**, decent work: recruiters find suitable candidates more quickly and '
                    'consistently.',
                    '**9**, innovation: a small consultancy runs its own AI platform, at about '
                    '₹2,500 a month.',
                    '**10**, reduced inequalities: the whole pool is searched consistently, and '
                    'people make every decision.']),
                ('SDGs 4 and 12', [
                    '**4**, education: classroom concepts applied in a live business.',
                    '**12**, responsible consumption: far fewer model calls, so less computing '
                    'for each search.'])],
        next='To conclude.'),
    17: dict(
        sec=40,
        point='Delivered, measured and extended, with clear next steps.',
        clicks=[('Delivered', [
                    'Needle, from prototype to a **secured production platform** in a live '
                    'pilot.',
                    'Its AI running cost, from around ₹1.5 lakh to **about ₹2,500 a month**, '
                    'without loss of quality.',
                    'Two websites and the blog live and maintained, and the internship extended '
                    'by three months.']),
                ('Next steps', [
                    'Finish the pilot evaluation and build what it asked for, such as the e-mail '
                    'integration.',
                    'Bias and fairness reviews, and **DPDP Act, 2023** practices for consent, '
                    'retention and deletion.',
                    'Faster, more accessible and more visible websites.']),
                ('The lesson', [
                    'Read the line out: the value of technology in a business depends as much on '
                    '**the discipline around it** as on the technology itself.'])],
        next='Thank you.'),
    18: dict(
        sec=15,
        point='Thank the panel, invite questions, and point to the QR code.',
        open=["Thank you. I'm happy to take questions.",
              'The QR code opens these slides and the full report.']),
}


def set_language(prs):
    """Indian English for spelling, on every run of every slide."""
    for slide in prs.slides:
        for el in slide._element.iter(qn('a:rPr'), qn('a:endParaRPr')):
            el.set('lang', 'en-IN')


def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: build_final_deck.py <out.pptx> <logo.png> <qr.png>')
    out, logo, qr = sys.argv[1:4]
    prs = base_presentation()
    s_title(prs, logo)
    for build in (s_company, s_projects, s_timeline, s_navigatehr, s_wisdom, s_needle_goals,
                  s_pilot, s_cost_problem, s_retrieval, s_cost_result, s_hurdles, s_challenges,
                  s_classroom, s_learnt, s_sdgs, s_conclusion):
        build(prs)
    s_thanks(prs, qr)
    if len(prs.slides) != len(NOTES):
        raise SystemExit(f'{len(prs.slides)} slides but notes for {len(NOTES)}')
    add_sections(prs)
    set_language(prs)
    cp = prs.core_properties
    cp.title = 'AI-Assisted Recruitment Technology and Full-Stack Web Development'
    cp.subject = 'Final presentation: industry internship at Navigate Human Resources Consultants'
    cp.author = cp.last_modified_by = 'Abhimanyu Sharma'
    cp.keywords = ''
    cp.revision = 1
    cp.created = cp.modified = datetime.now(timezone.utc).replace(microsecond=0, tzinfo=None)
    prs.save(out)
    total = sum(n['sec'] for n in NOTES.values())
    clicks = sum(len(n.get('clicks', [])) for n in NOTES.values())
    print(f'{out}: {len(prs.slides)} slides, {clicks} clicks, about {kit.mmss(total)} of speaking')


if __name__ == '__main__':
    main()
