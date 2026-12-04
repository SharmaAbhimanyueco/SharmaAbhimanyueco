#!/usr/bin/env python3
"""Apply the reference report's formatting to the internship report without changing its text.

usage: python3 -I fix_report.py <in_unpacked> <out_unpacked> <content_dir> [pages.json]

Copies <in_unpacked> (an unzipped .docx) to <out_unpacked> and edits it there:
  * formatting of every section (cover, certificate, declaration, front matter, chapters, lists,
    captions, source lines, tables, references, appendices), headers and footers, section setup;
  * rebuilds the table of contents with tab-aligned page numbers and links;
  * inserts "4. SDG Alignment" (content_dir/sdg_alignment.json) and renumbers the two chapters
    after it; inserts the progress reports (content_dir/progress_reports.json) into Appendix 2;
  * if content_dir/screenshots.json exists, puts each website screenshot it lists into the box
    above its "Figure A2.n:" caption in Appendix 2, adding a box and caption after the last one
    for a figure the original has no box for (take_screenshots.js makes the images);
  * if content_dir/appendix3.json exists, puts its QR code (a PNG in content_dir), a line of
    text and the linked URL under the Appendix 3 heading.
Page numbers for the contents page and the lists of figures and tables come from pages.json
(written by toc_pages.py from a rendered PDF); without it they are left as 0 for a first pass.
The list of targets toc_pages.py needs is written next to <out_unpacked> as toc_targets.json.
"""
import sys, os, re, json, copy, shutil
from xml.sax.saxutils import escape
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
WP = 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
NSDECL = ('xmlns:w="%s" xmlns:r="%s" xmlns:v="urn:schemas-microsoft-com:vml" '
          'xmlns:o="urn:schemas-microsoft-com:office:office"') % (W, R)


def q(t):
    return '{%s}%s' % (W, t)


PPR = ['pStyle', 'keepNext', 'keepLines', 'pageBreakBefore', 'framePr', 'widowControl', 'numPr',
       'suppressLineNumbers', 'pBdr', 'shd', 'tabs', 'suppressAutoHyphens', 'kinsoku', 'wordWrap',
       'overflowPunct', 'topLinePunct', 'autoSpaceDE', 'autoSpaceDN', 'bidi', 'adjustRightInd',
       'snapToGrid', 'spacing', 'ind', 'contextualSpacing', 'mirrorIndents', 'suppressOverlap', 'jc',
       'textDirection', 'textAlignment', 'textboxTightWrap', 'outlineLvl', 'divId', 'cnfStyle', 'rPr',
       'sectPr', 'pPrChange']
RPR = ['ins', 'del', 'moveFrom', 'moveTo', 'rStyle', 'rFonts', 'b', 'bCs', 'i', 'iCs', 'caps',
       'smallCaps', 'strike', 'dstrike', 'outline', 'shadow', 'emboss', 'imprint', 'noProof',
       'snapToGrid', 'vanish', 'webHidden', 'color', 'spacing', 'w', 'kern', 'position', 'sz', 'szCs',
       'highlight', 'u', 'effect', 'bdr', 'shd', 'fitText', 'vertAlign', 'rtl', 'cs', 'em', 'lang',
       'eastAsianLayout', 'specVanish', 'oMath']
TCPR = ['cnfStyle', 'tcW', 'gridSpan', 'hMerge', 'vMerge', 'tcBorders', 'shd', 'noWrap', 'tcMar',
        'textDirection', 'tcFitText', 'vAlign', 'hideMark']
TBLPR = ['tblStyle', 'tblpPr', 'tblOverlap', 'bidiVisual', 'tblStyleRowBandSize',
         'tblStyleColBandSize', 'tblW', 'jc', 'tblCellSpacing', 'tblInd', 'tblBorders', 'shd',
         'tblLayout', 'tblCellMar', 'tblLook']
TRPR = ['cnfStyle', 'divId', 'gridBefore', 'gridAfter', 'wBefore', 'wAfter', 'cantSplit',
        'trHeight', 'tblHeader', 'tblCellSpacing', 'jc', 'hidden']
SECT = ['headerReference', 'footerReference', 'footnotePr', 'endnotePr', 'type', 'pgSz', 'pgMar',
        'paperSrc', 'pgBorders', 'lnNumType', 'pgNumType', 'cols', 'formProt', 'vAlign',
        'noEndnote', 'titlePg', 'textDirection', 'bidi', 'rtlGutter', 'docGrid', 'printerSettings',
        'sectPrChange']

TNR = 'Times New Roman'
TEXT_W = 9026          # A4 width 11906 minus 1440 + 1440 margins
BULLET_NUM = '1'       # numId of the document's bullet list


# ----------------------------------------------------------------------------- xml helpers
def set_el(parent, name, order, attrs=None):
    """Get or create child w:<name> at its schema position and set w: attributes (None removes)."""
    el = parent.find(q(name))
    if el is None:
        idx = order.index(name)
        pos = len(parent)
        for i, ch in enumerate(parent):
            if isinstance(ch.tag, str):
                ln = etree.QName(ch).localname
                if ln in order and order.index(ln) > idx:
                    pos = i
                    break
        el = etree.SubElement(parent, q(name))
        parent.insert(pos, el)
    for k, v in (attrs or {}).items():
        if v is None:
            el.attrib.pop(q(k), None)
        else:
            el.set(q(k), str(v))
    return el


def drop(parent, name):
    for el in parent.findall(q(name)):
        parent.remove(el)


def frag(xml):
    """Parse one or more w: elements written without namespace declarations."""
    holder = etree.fromstring('<w:holder %s>%s</w:holder>' % (NSDECL, xml))
    return list(holder)


def ptext(p):
    return ''.join(t.text or '' for t in p.iter(q('t')))


def style_of(p):
    ps = p.find(q('pPr') + '/' + q('pStyle'))
    return ps.get(q('val')) if ps is not None else ''


def ppr_of(p):
    ppr = p.find(q('pPr'))
    if ppr is None:
        ppr = etree.SubElement(p, q('pPr'))
        p.insert(0, ppr)
    return ppr


def rpr_of(r):
    rpr = r.find(q('rPr'))
    if rpr is None:
        rpr = etree.SubElement(r, q('rPr'))
        r.insert(0, rpr)
    return rpr


def fmt_p(p, before=None, after=None, line=None, jc=None, ind=None, keep_next=None,
          keep_lines=None, page_break=None, style=None, tabs=None, no_border=False, rule=None):
    ppr = ppr_of(p)
    if style is not None:
        if style:
            set_el(ppr, 'pStyle', PPR, {'val': style})
        else:
            drop(ppr, 'pStyle')
    for name, v in (('keepNext', keep_next), ('keepLines', keep_lines), ('pageBreakBefore', page_break)):
        if v is not None:
            set_el(ppr, name, PPR, {'val': '1' if v else '0'})
    if no_border:
        drop(ppr, 'pBdr')
    if tabs is not None:
        drop(ppr, 'tabs')
        if tabs:
            t = set_el(ppr, 'tabs', PPR)
            for val, pos in tabs:
                e = etree.SubElement(t, q('tab'))
                e.set(q('val'), val)
                e.set(q('leader'), 'none')
                e.set(q('pos'), str(pos))
    if before is not None or after is not None or line is not None:
        sp = set_el(ppr, 'spacing', PPR)
        for a in ('beforeAutospacing', 'afterAutospacing'):
            sp.attrib.pop(q(a), None)
        if before is not None:
            sp.set(q('before'), str(before))
        if after is not None:
            sp.set(q('after'), str(after))
        if line is not None:
            sp.set(q('line'), str(line))
            sp.set(q('lineRule'), rule or 'auto')
    if ind is not None:
        drop(ppr, 'ind')
        if ind:
            set_el(ppr, 'ind', PPR, ind)
    if jc is not None:
        set_el(ppr, 'jc', PPR, {'val': jc})
    return p


def fmt_r(r, sz=None, b=None, i=None, font=None, color=None):
    rpr = rpr_of(r)
    if font:
        set_el(rpr, 'rFonts', RPR, {'ascii': font, 'cs': font, 'eastAsia': font, 'hAnsi': font})
    if b is not None:
        set_el(rpr, 'b', RPR, {'val': '1' if b else '0'})
        set_el(rpr, 'bCs', RPR, {'val': '1' if b else '0'})
    if i is not None:
        set_el(rpr, 'i', RPR, {'val': '1' if i else '0'})
        set_el(rpr, 'iCs', RPR, {'val': '1' if i else '0'})
    if color:
        set_el(rpr, 'color', RPR, {'val': color})
    if sz:
        set_el(rpr, 'sz', RPR, {'val': sz})
        set_el(rpr, 'szCs', RPR, {'val': sz})


def fmt_runs(p, sz=None, b=None, i=None, mark=True):
    for r in p.iter(q('r')):
        fmt_r(r, sz=sz, b=b, i=i)
    if mark and (sz or b is not None):
        m = set_el(ppr_of(p), 'rPr', PPR)
        if b is not None:
            set_el(m, 'b', RPR, {'val': '1' if b else '0'})
            set_el(m, 'bCs', RPR, {'val': '1' if b else '0'})
        if sz:
            set_el(m, 'sz', RPR, {'val': sz})
            set_el(m, 'szCs', RPR, {'val': sz})


def text_runs(p):
    return [r for r in p.iter(q('r')) if ''.join(t.text or '' for t in r.findall(q('t')))]


def split_label(p, pattern, label_fmt, rest_fmt, sz):
    """Rebuild a paragraph's runs as <label><rest> (same text), e.g. 'Table 1.1:' bold + title."""
    text = ptext(p)
    m = re.match(pattern, text)
    if not m:
        return False
    label, rest = text[:m.end()], text[m.end():]
    for r in list(p.findall(q('r'))):
        p.remove(r)
    for chunk, f in ((label, label_fmt), (rest, rest_fmt)):
        if chunk:
            p.append(frag(r_xml(chunk, sz=sz, **f))[0])
    return True


def has_drawing(p):
    return p.find('.//' + q('drawing')) is not None or p.find('.//' + q('pict')) is not None


def has_num(p):
    return p.find(q('pPr') + '/' + q('numPr')) is not None


def strip_para_ids(el):
    """Remove Word's paragraph ids from a copied element, so the copy does not repeat them."""
    w14 = 'http://schemas.microsoft.com/office/word/2010/wordml'
    for p in el.iter(q('p')):
        for a in ('paraId', 'textId'):
            p.attrib.pop('{%s}%s' % (w14, a), None)
    return el


def image_size(data):
    """(width, height) in pixels of a PNG or JPEG file, from its bytes."""
    if data[:8] == b'\x89PNG\r\n\x1a\n':
        return int.from_bytes(data[16:20], 'big'), int.from_bytes(data[20:24], 'big')
    if data[:2] != b'\xff\xd8':
        raise ValueError('only PNG and JPEG pictures are supported')
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise ValueError('corrupt JPEG')
        marker = data[i + 1]
        if marker == 0xFF:                                   # fill byte
            i += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD9:       # markers without a length
            i += 2
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):   # start of frame
            return int.from_bytes(data[i + 7:i + 9], 'big'), int.from_bytes(data[i + 5:i + 7], 'big')
        else:
            i += 2 + int.from_bytes(data[i + 2:i + 4], 'big')
    raise ValueError('JPEG without a frame header')


def spaces_to_tab(p):
    """Replace a run of 3+ spaces used for alignment with a single tab (text otherwise unchanged)."""
    done = False
    for t in list(p.iter(q('t'))):
        m = re.search(r' {3,}', t.text or '')
        if not m:
            continue
        before, after = t.text[:m.start()], t.text[m.end():]
        t.text = before
        r = t.getparent()
        idx = list(r).index(t)
        tab = etree.SubElement(r, q('tab'))
        r.insert(idx + 1, tab)
        if after:
            nt = etree.SubElement(r, q('t'))
            nt.text = after
            nt.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
            r.insert(idx + 2, nt)
        done = True
        break
    return done


def scale_drawing(p, new_cx):
    ext = p.find('.//{%s}extent' % WP)
    cx, cy = int(ext.get('cx')), int(ext.get('cy'))
    new_cy = int(round(cy * new_cx / cx))
    for e in p.iter('{%s}extent' % WP, '{%s}ext' % A):
        if e.get('cx') == str(cx) and e.get('cy') == str(cy):
            e.set('cx', str(new_cx))
            e.set('cy', str(new_cy))


# ----------------------------------------------------------------------------- xml builders
def rpr_xml(sz=24, b=False, i=False, color='000000'):
    s = '<w:rFonts w:ascii="%s" w:cs="%s" w:eastAsia="%s" w:hAnsi="%s"/>' % ((TNR,) * 4)
    if b:
        s += '<w:b w:val="1"/><w:bCs w:val="1"/>'
    if i:
        s += '<w:i w:val="1"/><w:iCs w:val="1"/>'
    if color:
        s += '<w:color w:val="%s"/>' % color
    s += '<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (sz, sz)
    return '<w:rPr>%s</w:rPr>' % s


def r_xml(text, sz=24, b=False, i=False, color='000000', pre=''):
    t = '<w:t xml:space="preserve">%s</w:t>' % escape(text) if text else ''
    return '<w:r>%s%s%s</w:r>' % (rpr_xml(sz, b, i, color), pre, t)


def md_xml(text, sz=24, b=False):
    """Runs for text where **...** marks bold."""
    out = []
    for k, chunk in enumerate(re.split(r'\*\*', text)):
        if chunk:
            out.append(r_xml(chunk, sz=sz, b=b or k % 2 == 1))
    return ''.join(out)


def p_xml(runs, before=0, after=200, line=276, jc='both', ind=None, keep_next=False,
          keep_lines=False, page_break=False, style=None, num=None, mark=None, tabs=None, rule='auto'):
    s = ''
    if style:
        s += '<w:pStyle w:val="%s"/>' % style
    if keep_next:
        s += '<w:keepNext w:val="1"/>'
    if keep_lines:
        s += '<w:keepLines w:val="1"/>'
    if page_break:
        s += '<w:pageBreakBefore w:val="1"/>'
    if num:
        s += '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="%s"/></w:numPr>' % num
    if tabs:
        s += '<w:tabs>%s</w:tabs>' % ''.join(
            '<w:tab w:val="%s" w:leader="none" w:pos="%d"/>' % t for t in tabs)
    s += '<w:spacing w:before="%d" w:after="%d" w:line="%d" w:lineRule="%s"/>' % (before, after, line, rule)
    if ind:
        s += '<w:ind %s/>' % ' '.join('w:%s="%s"' % kv for kv in ind.items())
    if jc:
        s += '<w:jc w:val="%s"/>' % jc
    s += mark or rpr_xml()
    return '<w:p><w:pPr>%s</w:pPr>%s</w:p>' % (s, runs)


HR_RUN = ('<w:r><w:pict><v:rect style="width:0.0pt;height:1.5pt" o:hr="t" o:hrstd="t" '
          'o:hralign="center" fillcolor="#A0A0A0" stroked="f"/></w:pict></w:r>')


def cell_xml(width, paras, valign=None):
    tcpr = ('<w:tcW w:w="%d" w:type="dxa"/><w:tcMar><w:top w:w="100" w:type="dxa"/>'
            '<w:left w:w="120" w:type="dxa"/><w:bottom w:w="100" w:type="dxa"/>'
            '<w:right w:w="120" w:type="dxa"/></w:tcMar>') % width
    if valign:
        tcpr += '<w:vAlign w:val="%s"/>' % valign
    return '<w:tc><w:tcPr>%s</w:tcPr>%s</w:tc>' % (tcpr, ''.join(paras))


def tbl_xml(widths, rows, border=4):
    b = ''.join('<w:%s w:val="single" w:sz="%d" w:space="0" w:color="000000"/>' % (s, border)
                for s in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'))
    grid = ''.join('<w:gridCol w:w="%d"/>' % w for w in widths)
    rows_x = ''.join('<w:tr><w:trPr><w:cantSplit w:val="0"/></w:trPr>%s</w:tr>' % ''.join(r) for r in rows)
    return ('<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:jc w:val="left"/>'
            '<w:tblBorders>%s</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblLook w:val="0000"/>'
            '</w:tblPr><w:tblGrid>%s</w:tblGrid>%s</w:tbl>') % (sum(widths), b, grid, rows_x)


# ----------------------------------------------------------------------------- formatting rules
def heading(p, level, page_break=None):
    """H1 14pt bold centred 0/200/1.25; H2 12pt bold centred 240/120/1.15; H3 11pt bold left 360/120/1.15."""
    spec = {1: (28, 0, 200, 300, 'center'), 2: (24, 240, 120, 276, 'center'), 3: (22, 360, 120, 276, 'left')}
    sz, bf, af, ln, jc = spec[level]
    fmt_p(p, before=bf, after=af, line=ln, jc=jc, keep_next=True, keep_lines=True,
          style='Heading%d' % level, page_break=page_break, no_border=True)
    fmt_runs(p, sz=sz, b=True)
    m = ppr_of(p).find(q('rPr'))
    if m is not None:
        drop(m, 'color')


def prose(p, front=False):
    """Body text 12pt justified, line 1.15; 10pt after (chapters) or 10pt before+after (front matter)."""
    fmt_p(p, before=200 if front else 0, after=200, line=276, jc='both')
    fmt_runs(p, sz=24)


def list_item(p):
    """Bullets 12pt, 4pt before/after, line 1.15, indent 0.5in hanging 0.25in."""
    fmt_p(p, before=80, after=80, line=276, jc='both', ind={'left': 720, 'hanging': 360})
    fmt_runs(p, sz=24)


def caption(p, kind, followed_by_source=False):
    """'Table x.y:' / 'Figure x.y:' label bold, title regular, 12pt centred."""
    split_label(p, r'(Table|Figure) A?\d+(\.\d+)?:', {'b': True}, {}, 24)
    if kind == 'Table':        # above its table
        fmt_p(p, before=220, after=0, line=360, jc='center', keep_next=True, ind={}, style='')
    else:                      # below its figure
        fmt_p(p, before=0, after=0 if followed_by_source else 200, line=276, jc='center',
              keep_next=False, ind={}, style='')
    fmt_runs(p, sz=24, mark=True)


def source_line(p):
    """'Source:' italic, rest regular, 12pt centred, 11pt before, 10pt after, single spacing."""
    split_label(p, r'Source:', {'i': True}, {}, 24)
    fmt_p(p, before=220, after=200, line=240, jc='center', keep_next=False, ind={}, style='',
          no_border=True)
    fmt_runs(p, sz=24, b=False, mark=True)


def image_para(p):
    fmt_p(p, before=200, after=0, jc='center', keep_next=True, ind={})


def reference(p):
    """References 12pt, single spacing, 12pt after; [n] label then a tab to the hanging indent."""
    fmt_p(p, before=0, after=240, line=240, jc='left', ind={'left': 567, 'hanging': 567},
          tabs=[('left', 567)])
    for t in p.iter(q('t')):
        m = re.match(r'(\[\d+\])(\S)', t.text or '')
        if m:
            rest = t.text[len(m.group(1)):]
            t.text = m.group(1)
            r = t.getparent()
            idx = list(r).index(t)
            tab = etree.SubElement(r, q('tab'))
            r.insert(idx + 1, tab)
            nt = etree.SubElement(r, q('t'))
            nt.text = rest
            nt.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
            r.insert(idx + 2, nt)
        break
    fmt_runs(p, sz=24)


def fmt_table(tbl, cell_sz=24, border=8):
    """Tables: 1pt black grid, no shading, 12pt text, single-spaced cells, header row bold."""
    tp = tbl.find(q('tblPr'))
    tb = tp.find(q('tblBorders'))
    if tb is not None:
        for e in tb:
            if e.get(q('val')) not in (None, 'nil', 'none'):
                e.set(q('sz'), str(border))
    for tc in tbl.iter(q('tc')):
        tcpr = tc.find(q('tcPr'))
        if tcpr is not None:
            bd = tcpr.find(q('tcBorders'))
            if bd is not None:
                for e in bd:
                    if e.get(q('val')) not in (None, 'nil', 'none'):
                        e.set(q('sz'), str(border))
            drop(tcpr, 'shd')
        for p in tc.findall(q('p')):
            fmt_p(p, before=0, after=0, line=240, keep_next=False)
            fmt_runs(p, sz=cell_sz)


# ----------------------------------------------------------------------------- main
def main():
    src, dst, cdir = sys.argv[1:4]
    pages = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst)
    wd = os.path.join(dst, 'word')
    doc_path = os.path.join(wd, 'document.xml')
    tree = etree.parse(doc_path)
    body = tree.getroot().find(q('body'))
    sdg = json.load(open(os.path.join(cdir, 'sdg_alignment.json')))
    prog = json.load(open(os.path.join(cdir, 'progress_reports.json')))

    def blocks():
        return [el for el in body if el.tag in (q('p'), q('tbl'))]

    def find(text, prefix=False, start=None):
        seen = start is None
        for el in blocks():
            if not seen:
                seen = el is start
                continue
            if el.tag == q('p'):
                t = ptext(el).strip()
                if (t.startswith(text) if prefix else t == text):
                    return el
        raise KeyError(text)

    bm = [100]

    def bookmark(p, name):
        bm[0] += 1
        bs = etree.SubElement(p, q('bookmarkStart'))
        bs.set(q('id'), str(bm[0]))
        bs.set(q('name'), name)
        be = etree.SubElement(p, q('bookmarkEnd'))
        be.set(q('id'), str(bm[0]))
        idx = 1 if p.find(q('pPr')) is not None else 0
        p.insert(idx, bs)
        p.insert(idx + 1, be)

    # sections: paragraphs carrying sectPr end sections 1..4, body sectPr is section 5
    sect_ends = [el for el in blocks() if el.tag == q('p') and el.find(q('pPr') + '/' + q('sectPr')) is not None]
    assert len(sect_ends) == 4, len(sect_ends)

    # ---------------------------------------------------------------- styles / numbering
    sp = os.path.join(wd, 'styles.xml')
    st = etree.parse(sp)
    hspec = {'Heading1': (28, 0, 200, 300, 'center'), 'Heading2': (24, 240, 120, 276, 'center'),
             'Heading3': (22, 360, 120, 276, 'left')}
    for s in st.getroot().findall(q('style')):
        sid = s.get(q('styleId'))
        if sid in hspec:
            sz, bf, af, ln, jc = hspec[sid]
            drop(s, 'pPr')
            drop(s, 'rPr')
            new = frag('<w:pPr><w:keepNext w:val="1"/><w:keepLines w:val="1"/>'
                       '<w:spacing w:before="%d" w:after="%d" w:line="%d" w:lineRule="auto"/>'
                       '<w:jc w:val="%s"/></w:pPr>%s' % (bf, af, ln, jc, rpr_xml(sz, b=True)))
            for e in new:
                s.append(e)   # pPr and rPr come last in CT_Style here (after name/basedOn/next/qFormat)
    st.write(sp, xml_declaration=True, encoding='UTF-8', standalone=True)

    npth = os.path.join(wd, 'numbering.xml')
    nt = etree.parse(npth)
    for an in nt.getroot().findall(q('abstractNum')):
        lv = an.find(q('lvl'))
        if lv.find(q('numFmt')).get(q('val')) == 'bullet':
            lv.find(q('lvlText')).set(q('val'), '●')
    nt.write(npth, xml_declaration=True, encoding='UTF-8', standalone=True)

    # ---------------------------------------------------------------- section setup
    for i, el in enumerate(sect_ends + [None]):
        sect = el.find(q('pPr') + '/' + q('sectPr')) if el is not None else body.find(q('sectPr'))
        mar = sect.find(q('pgMar'))
        mar.set(q('header'), '720')
        mar.set(q('footer'), '720')
        if i in (0, 1):                     # cover and front matter
            mar.set(q('top'), '990')
            mar.set(q('bottom'), '915')
        if i == 3:                          # Appendix 1 restarts page numbering
            set_el(sect, 'pgNumType', SECT, {'start': '1'})

    # ---------------------------------------------------------------- cover
    title = blocks()[0]
    fmt_p(title, before=200, after=200, line=240)
    line_p = title.getnext()
    assert ptext(line_p).strip() == ''
    fmt_p(line_p, before=200, after=200, line=276, jc='center', ind={}, no_border=True)
    line_p.append(frag(HR_RUN)[0])
    m = set_el(ppr_of(line_p), 'rPr', PPR)
    set_el(m, 'sz', RPR, {'val': 34})
    set_el(m, 'szCs', RPR, {'val': 34})
    cover = [
        ('An Industry Internship Report Submitted by', 200, 200, 276),
        ('ABHIMANYU SHARMA', 200, 0, 276),
        ('(Reg No: 24112309, 5 BSc EA )', 0, 200, 276),
        ('Under the guidance of', 970, 200, 276),
        ('Prof. Milan Chakraborty', 200, 0, 276),      # prefix: line break then 'Assistant Professor'
        ('School of Sciences', 0, 0, 276),
        ('and', 160, 360, 276),
        ('Mr. Ashish Sharma', 200, 0, 240),
        ('Managing Director', 0, 0, 240),
        ('Navigate Human Resources Consultants, Ahmedabad', 0, 200, 240),
    ]
    cur = line_p
    for text, bf, af, ln in cover:
        cur = find(text, prefix=True, start=cur)
        fmt_p(cur, before=bf, after=af, line=ln, jc='center')
    reg = find('(Reg No:', prefix=True)
    for r in text_runs(reg):        # only the register number is bold, as in the reference
        t = r.find(q('t'))
        if t.text.strip() in ('(', ')'):
            fmt_r(r, b=False)
        elif t.text.strip().startswith('24112309'):
            s = t.text
            lead, num, tail = s[:s.index('2')], '24112309', s[s.index('2') + 8:]
            t.text = lead
            t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
            fmt_r(r, b=False)
            new = frag(r_xml(num, sz=28, b=True) + r_xml(tail, sz=28))
            idx = list(reg).index(r)
            for k, e in enumerate(new):
                reg.insert(idx + 1 + k, e)
    logo = cur.getnext()
    assert has_drawing(logo)
    fmt_p(logo, before=1644, after=200, jc='center')
    scale_drawing(logo, 2331720)                      # 2.55 in wide, as all logos in the reference
    cur = logo
    for text, bf, af in (('School of Sciences', 200, 0), ('CHRIST (Deemed to be University)', 0, 0),
                         ('Pune Lavasa Campus', 0, 200), ('September 2026', 200, 200)):
        cur = find(text, prefix=True, start=cur)
        fmt_p(cur, before=bf, after=af, line=276, jc='center')

    # ---------------------------------------------------------------- certificate
    cert = find('CERTIFICATE')
    clogo = cert.getprevious()
    assert has_drawing(clogo)
    fmt_p(clogo, before=200, after=200, jc='right', keep_next=True)
    scale_drawing(clogo, 2331720)                     # 2.55 in wide, as in the reference
    fmt_p(cert, before=200, after=200, line=276, jc='center', keep_next=True)
    ctext = find('This is to certify', prefix=True)
    fmt_p(ctext, before=200, after=916, line=276, jc='both')
    sig1 = find('Dr. Ashaq Hussain Ganie', prefix=True)
    sig2 = find('Course Incharge', prefix=True)
    for p in (sig1, sig2):
        spaces_to_tab(p)
        fmt_p(p, before=0, after=0, line=300, jc='left', tabs=[('right', TEXT_W)], no_border=True)
    hr1 = frag(p_xml(HR_RUN, 0, 0, 300, 'both'))[0]
    sig2.addnext(hr1)
    ver = find('Verified by:')
    fmt_p(ver, before=200, after=916, line=300)
    guide = find('Prof. Milan Chakraborty, School of Sciences')
    fmt_p(guide, before=0, after=0, line=300, no_border=True)
    guide.addnext(frag(p_xml(HR_RUN, 0, 0, 300, 'both'))[0])
    fmt_p(find('Valued by:'), before=200, after=200, line=300)
    fmt_p(find('1.', prefix=True, start=guide), before=200, after=516, line=300, ind={'left': 360, 'firstLine': 0})
    fmt_p(find('2.', prefix=True, start=guide), before=200, after=916, line=300, ind={'left': 360, 'firstLine': 0})
    fmt_p(find('Examination Centre:', prefix=True), before=200, after=200, line=300)
    fmt_p(find('Date of Examination:', prefix=True), before=200, after=200, line=300)

    # ---------------------------------------------------------------- letters and declaration
    for t in ('Offer Letter', 'Industry Internship Completion Certificate'):
        p = find(t)
        fmt_p(p, before=200, after=200, line=300, jc='center', keep_next=True)
        nxt = p.getnext()
        while nxt is not None and nxt.tag == q('p') and has_drawing(nxt) and not ptext(nxt).strip():
            fmt_p(nxt, before=0, after=0, jc='center')
            nxt = nxt.getnext()
    decl = find('STUDENT DECLARATION')
    dlogo = decl.getprevious()
    assert has_drawing(dlogo)
    fmt_p(dlogo, before=200, after=200, jc='center', keep_next=True)
    scale_drawing(dlogo, 2331720)
    fmt_p(decl, before=200, after=200, line=276, jc='center', keep_next=True)
    p = decl.getnext()
    paras = []
    while ptext(p).strip() != 'Abhimanyu Sharma':
        paras.append(p)
        p = p.getnext()
    for k, dp in enumerate(paras):
        fmt_p(dp, before=200, after=916 if k == len(paras) - 1 else 200, line=300, jc='both',
              ind={'firstLine': 720})
    for k in range(4):
        fmt_p(p, before=0, after=0, line=300, jc='left')
        p = p.getnext()

    # ---------------------------------------------------------------- front matter pages
    front_titles = ['About the Company', 'Internship Details', 'Abstract', 'Acknowledgement',
                    'Table of Contents', 'List of Acronyms', 'List of Figures', 'List of Tables']
    toc_last = find('Appendix 3: Final Presentation Slides', prefix=True)   # last old TOC line
    ftp = {}
    for t in front_titles:
        ftp[t] = find(t, start=toc_last if t.startswith('List of') else None)
    for t, p in ftp.items():
        heading(p, 1)
    fmt_p(ftp['Internship Details'], before=600)
    el = ftp['About the Company'].getnext()
    while el is not ftp['Table of Contents']:
        if el.tag == q('p') and el not in ftp.values():
            if has_num(el):
                list_item(el)
            elif ptext(el).strip():
                prose(el, front=True)
        el = el.getnext()
    for t in ('List of Acronyms', 'List of Figures', 'List of Tables'):
        tb = ftp[t].getnext()
        assert tb.tag == q('tbl')
        fmt_table(tb)
        set_el(tb.find(q('tblPr')), 'jc', TBLPR, {'val': 'center'})

    # ---------------------------------------------------------------- main chapters
    intro = find('1. Introduction')
    in_refs = False
    el = intro
    end_main = sect_ends[2]
    while True:
        nxt = el.getnext()
        if el.tag == q('tbl'):
            fmt_table(el)
        else:
            t = ptext(el).strip()
            s = style_of(el)
            follows_tbl = el.getprevious() is not None and el.getprevious().tag == q('tbl')
            if t.startswith('Source:'):
                source_line(el)
            elif s in ('Heading1', 'Heading2', 'Heading3') and t:
                lvl = int(s[-1])
                heading(el, lvl)
                if lvl == 1:
                    in_refs = t.endswith('References')
            elif re.match(r'(Table|Figure) \d+\.\d+:', t):
                nx = el.getnext()
                caption(el, t.split()[0], followed_by_source=nx is not None and nx.tag == q('p')
                        and ptext(nx).strip().startswith('Source:'))
            elif has_drawing(el) and not t:
                image_para(el)
            elif in_refs and re.match(r'\[\d+\]', t):
                reference(el)
            elif has_num(el):
                list_item(el)
            elif t:
                prose(el)
                if follows_tbl:
                    fmt_p(el, before=200)
        if el is end_main:
            break
        el = nxt

    # chapter renumbering for the new chapter 4
    for old, new in (('5. References', '6. References'), ('4. Conclusion', '5. Conclusion')):
        h = find(old)
        for t in h.iter(q('t')):
            if t.text and t.text.startswith(old[:2]):
                t.text = new[:2] + t.text[2:]
                break

    # ---------------------------------------------------------------- SDG chapter
    concl = find('5. Conclusion')
    sx = [p_xml(r_xml(sdg['heading'], sz=28, b=True), 0, 200, 300, 'center', keep_next=True,
                keep_lines=True, page_break=True, style='Heading1', mark=rpr_xml(28, b=True)),
          p_xml(md_xml(sdg['intro']), 0, 320, 276, 'both')]
    for g in sdg['goals']:
        sx.append(p_xml(r_xml(g['title'], b=True), 0, 0, 276, 'both', ind={'left': 630, 'firstLine': 0},
                        keep_next=True, mark=rpr_xml(24, b=True)))
        sx.append(p_xml(md_xml(g['core']), 0, 320, 276, 'both', ind={'left': 900, 'firstLine': 0}))
        sx.append(p_xml(r_xml('Key Targets Addressed:'), 0, 0, 276, 'both',
                        ind={'left': 900, 'firstLine': 0}, keep_next=True))
        for k, tg in enumerate(g['targets']):
            last = k == len(g['targets']) - 1
            sx.append(p_xml(md_xml(tg), 0, 320 if last else 0, 276, 'both',
                            ind={'left': 1440, 'firstLine': 0}))
    for e in frag(''.join(sx)):
        concl.addprevious(e)

    # ---------------------------------------------------------------- Appendix 1: five boxes
    a1 = find('Appendix 1: Learning and Reflection')
    heading(a1, 1)
    t1 = a1.getnext()
    assert t1.tag == q('tbl')
    rows = t1.findall(q('tr'))
    assert len(rows) == 2
    boxes = []
    p = t1.getnext()
    extra = []
    while True:
        extra.append(p)
        if p is sect_ends[3]:
            break
        p = p.getnext()
    texts = [ptext(x).strip() for x in extra if ptext(x).strip()]
    assert len(texts) == 8, texts
    for k in range(0, 8, 2):
        boxes.append((texts[k], texts[k + 1]))
    for x in extra[:-1]:
        body.remove(x)
    carrier = extra[-1]                       # keeps the Appendix 1 section break
    for r in list(carrier.findall(q('r'))):
        carrier.remove(r)
    fmt_p(carrier, before=0, after=0, line=20, rule='exact', page_break=False)
    m = set_el(ppr_of(carrier), 'rPr', PPR)
    set_el(m, 'sz', RPR, {'val': 2})
    set_el(m, 'szCs', RPR, {'val': 2})
    fmt_table(t1, cell_sz=None)
    set_el(rows[1].find(q('trPr')), 'trHeight', TRPR, {'val': 11100, 'hRule': 'atLeast'})
    r3 = strip_para_ids(copy.deepcopy(rows[1]))
    set_el(r3.find(q('trPr')), 'trHeight', TRPR, {'val': 12400, 'hRule': 'atLeast'})
    rows[1].addnext(r3)
    for row in t1.findall(q('tr')):
        for cp in row.iter(q('p')):
            fmt_p(cp, before=0, after=0, line=240)
    prev = t1
    for ttl, sub in boxes:
        sep = frag(p_xml('', 0, 0, 20, 'left', page_break=True, rule='exact',
                         mark='<w:rPr><w:sz w:val="2"/><w:szCs w:val="2"/></w:rPr>'))[0]
        prev.addnext(sep)
        nt_ = strip_para_ids(copy.deepcopy(t1))
        hp = nt_.find(q('tr')).find('.//' + q('p'))
        for r in list(hp.findall(q('r'))):
            hp.remove(r)
        for e in frag(r_xml(ttl, sz=22, b=True, pre='') + r_xml(sub, sz=22, pre='<w:br/>')):
            hp.append(e)
        trs = nt_.findall(q('tr'))
        set_el(trs[1].find(q('trPr')), 'trHeight', TRPR, {'val': 11621, 'hRule': 'atLeast'})
        sep.addnext(nt_)
        prev = nt_
    # header row of the first box: title bold + subtitle regular, 11pt, as in the reference
    hp = t1.find(q('tr')).find('.//' + q('p'))
    fmt_runs(hp, sz=22)

    # ---------------------------------------------------------------- Appendix 2: progress reports
    a2 = find('Appendix 2: Progress Reports')
    heading(a2, 1)
    shots = find('Supporting Screenshots')
    w1 = [2314, TEXT_W - 2314]
    w2 = [2507, TEXT_W - 2507]

    def cp(text, b=False, before=0, after=0):
        return p_xml(md_xml(text, b=b) if text else '', before, after, 240, 'left', mark=rpr_xml(24, b=b))

    def bullet(text):
        return p_xml(md_xml(text), 0, 60, 240, 'left', num=BULLET_NUM, ind={'left': 504, 'hanging': 259})

    out = []
    stud = prog['student']
    for k, rep in enumerate(prog['reports'], 1):
        out.append(p_xml(r_xml('Internship Progress Report %d' % k, b=True), 200, 200, 276, 'center',
                         keep_next=True, page_break=k > 1, mark=rpr_xml(24, b=True)))
        info = [('Name', stud['Name']), ('Reg. No and Class', stud['Reg. No and Class']),
                ('Sem. & Programme', stud['Sem. & Programme']), ('Progress Period', rep['period']),
                ('Details of Mentor', stud['Details of Mentor'])]
        out.append(tbl_xml(w1, [[cell_xml(w1[0], [cp(a, b=True)]), cell_xml(w1[1], [cp(b_)])]
                                for a, b_ in info]))
        out.append(p_xml(r_xml('Progress Details', b=True), 240, 160, 240, 'center', keep_next=True,
                         mark=rpr_xml(24, b=True)))
        work = [cp('Work Assigned:', b=True, before=160, after=60)]
        work += [cp(a, before=160, after=60) for a in rep['work_assigned']]
        for blk in rep['work_done']:
            work.append(cp(blk['heading'], b=True, before=160, after=60))
            work += [bullet(x) for x in blk['bullets']]
        fb = [cp('Industry Guide:', b=True, after=60)] + [bullet(x) for x in rep['industry_feedback']]
        fb += [cp('', after=60), cp('Internal Guide:', b=True, after=60), cp('', after=60)]
        learn = []
        for blk in rep['learnings']:
            learn.append(cp(blk['heading'], b=True, before=160, after=60))
            learn += [bullet(x) for x in blk['bullets']]
        out.append(tbl_xml(w2, [
            [cell_xml(w2[0], [cp('Details of Work Done and Personal Contribution', b=True)], 'top'),
             cell_xml(w2[1], work)],
            [cell_xml(w2[0], [cp('Feedback given from Industry Mentor', b=True)], 'top'),
             cell_xml(w2[1], fb)],
            [cell_xml(w2[0], [cp('Learnings', b=True)], 'top'), cell_xml(w2[1], learn)]]))
        out.append(p_xml('', 0, 0, 276, 'left'))
    for e in frag(''.join(out)):
        shots.addprevious(e)
    fmt_p(shots, before=200, after=200, line=276, jc='center', page_break=True, keep_next=True)
    fmt_runs(shots, sz=24, b=True)
    el = shots.getnext()
    while el is not None and el.tag in (q('p'), q('tbl')):
        if el.tag == q('tbl'):
            fmt_table(el)
        else:
            t = ptext(el).strip()
            if re.match(r'Figure A\d+\.\d+:', t):
                caption(el, 'Figure')
            elif t.startswith('Appendix 3'):
                heading(el, 1, page_break=True)
        el = el.getnext()

    # ---------------------------------------------------------------- pictures: media part, relationship, run
    rels_path = os.path.join(wd, '_rels', 'document.xml.rels')
    REL = '{http://schemas.openxmlformats.org/package/2006/relationships}Relationship'
    pic_ids = [max([int(e.get('id')) for e in body.iter('{%s}docPr' % WP)] or [0])]

    def add_rel(kind, target, external=False):
        rt = etree.parse(rels_path)
        used = {e.get('Id') for e in rt.getroot()}
        n = 1
        while 'rId%d' % n in used:
            n += 1
        e = etree.SubElement(rt.getroot(), REL, Id='rId%d' % n, Type=R + '/' + kind, Target=target)
        if external:
            e.set('TargetMode', 'External')
        rt.write(rels_path, xml_declaration=True, encoding='UTF-8', standalone=True)
        return 'rId%d' % n

    def picture_run(data, media, width_cm, descr, outline=None):
        """An inline picture run width_cm wide, and its height in EMU. Writes word/media/<media>
        and its relationship. outline is (hex colour, width in EMU) for a thin frame, or None."""
        px_w, px_h = image_size(data)
        os.makedirs(os.path.join(wd, 'media'), exist_ok=True)
        open(os.path.join(wd, 'media', media), 'wb').write(data)
        rid = add_rel('image', 'media/' + media)
        cx = int(round(width_cm * 360000))           # 360000 EMU to the centimetre
        cy = int(round(cx * px_h / px_w))
        pic_ids[0] += 1
        ln = ('<a:ln w="%d"><a:solidFill><a:srgbClr val="%s"/></a:solidFill></a:ln>' % (outline[1], outline[0])
              if outline else '')
        return ('<w:r><w:drawing><wp:inline xmlns:wp="%s" xmlns:a="%s" '
                'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" '
                'distT="0" distB="0" distL="0" distR="0"><wp:extent cx="%d" cy="%d"/>'
                '<wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="%d" name="%s" descr="%s"/>'
                '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
                '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
                '<pic:pic><pic:nvPicPr><pic:cNvPr id="0" name="%s"/><pic:cNvPicPr/></pic:nvPicPr>'
                '<pic:blipFill><a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
                '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
                '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>%s</pic:spPr></pic:pic></a:graphicData>'
                '</a:graphic></wp:inline></w:drawing></w:r>') % (
            WP, A, cx, cy, pic_ids[0], media, escape(descr, {'"': '&quot;'}), media, rid, cx, cy, ln), cy

    # ---------------------------------------------------------------- Appendix 2: website screenshots
    shots_json = os.path.join(cdir, 'screenshots.json')
    if os.path.exists(shots_json):
        sc = json.load(open(shots_json, encoding='utf-8'))
        caps, el = {}, shots.getnext()
        while el is not None and not (el.tag == q('p') and ptext(el).strip().startswith('Appendix 3')):
            if el.tag == q('p') and re.match(r'Figure A2\.\d+:', ptext(el).strip()):
                caps[ptext(el).strip()] = el
            el = el.getnext()
        last_cap = list(caps.values())[-1]
        assert last_cap.getprevious().tag == q('tbl'), 'expected a box (table) above each caption'
        blank_box = strip_para_ids(copy.deepcopy(last_cap.getprevious()))
        blank_cap = strip_para_ids(copy.deepcopy(last_cap))
        pad = int(round(sc['padding_cm'] * 567))                     # 567 twips to the centimetre
        for k, fig in enumerate(sc['figures'], 1):
            cap = caps.get(fig['caption'])
            if cap is None:                          # a figure the original has no box for
                box, cap = copy.deepcopy(blank_box), copy.deepcopy(blank_cap)
                for r in list(cap):
                    if r.tag != q('pPr'):
                        cap.remove(r)
                cap.append(frag(r_xml(fig['caption']))[0])
                caption(cap, 'Figure')
                last_cap.addnext(box)
                box.addnext(cap)
                last_cap = cap
            box = cap.getprevious()
            assert box.tag == q('tbl'), fig['caption']
            cell_p = box.find('.//' + q('p'))
            for r in cell_p.findall(q('r')):
                cell_p.remove(r)
            data = open(os.path.join(cdir, fig['image']), 'rb').read()
            run, cy = picture_run(data, 'appendix2_figure%d%s' % (k, os.path.splitext(fig['image'])[1]),
                                  sc['width_cm'], 'Screenshot of %s, taken on %s' % (fig['url'], sc['captured']),
                                  outline=('A6A6A6', 6350))
            cell_p.append(frag(run)[0])
            fmt_p(cell_p, keep_next=True)            # keep the box on the page of its caption
            trpr = box.find(q('tr')).find(q('trPr'))
            set_el(trpr, 'cantSplit', TRPR, {'val': 1})
            set_el(trpr, 'trHeight', TRPR, {'val': cy // 635 + 2 * pad, 'hRule': 'atLeast'})

    # ---------------------------------------------------------------- Appendix 3: QR code to the slides
    a3_json = os.path.join(cdir, 'appendix3.json')
    if os.path.exists(a3_json):
        a3c = json.load(open(a3_json, encoding='utf-8'))
        a3 = find('Appendix 3: Final Presentation Slides')
        png = open(os.path.join(cdir, a3c['qr_image']), 'rb').read()
        assert png[:8] == b'\x89PNG\r\n\x1a\n', 'qr_image must be a PNG'
        pic, _ = picture_run(png, 'presentation_qr.png', a3c['qr_width_cm'], 'QR code: ' + a3c['url'])
        link_rid = add_rel('hyperlink', a3c['url'], external=True)
        r20 = rpr_xml(20)
        link = '<w:hyperlink r:id="%s" w:history="1"><w:r>%s<w:t xml:space="preserve">%s</w:t></w:r></w:hyperlink>' % (
            link_rid, r20, escape(a3c['url']))
        xml = (p_xml(r_xml(a3c['intro']), 200, 200, 276, 'center')
               + p_xml(pic, 240, 120, 240, 'center', keep_next=True)
               + p_xml(link, 0, 200, 240, 'center', mark=r20))
        prev = a3
        for e in frag(xml):
            prev.addnext(e)
            prev = e

    # ---------------------------------------------------------------- headers and footers
    rels = etree.parse(os.path.join(wd, '_rels', 'document.xml.rels')).getroot()
    target = {r_.get('Id'): r_.get('Target') for r_ in rels}

    def part_for(sect, kind):
        ref = sect.find(q(kind + 'Reference'))
        return os.path.join(wd, target[ref.get('{%s}id' % R)])

    sects = [e.find(q('pPr') + '/' + q('sectPr')) for e in sect_ends] + [body.find(q('sectPr'))]

    def rewrite(path, paras_xml):
        t = etree.parse(path)
        root = t.getroot()
        for ch in list(root):
            root.remove(ch)
        for e in frag(paras_xml):
            root.append(e)
        t.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)

    def header_texts(path):
        t = etree.parse(path)
        out = []
        for p in t.getroot().iter(q('p')):
            out.append(''.join((x.text or '') if x.tag == q('t') else '\t'
                               for x in p.iter(q('t'), q('tab')) if x.getparent().tag == q('r')))
        return out

    page_fld = ('<w:r>%s<w:fldChar w:fldCharType="begin"/></w:r><w:r>%s<w:instrText xml:space="preserve">'
                'PAGE</w:instrText></w:r><w:r>%s<w:fldChar w:fldCharType="separate"/></w:r>'
                '<w:r>%s<w:fldChar w:fldCharType="end"/></w:r>')
    tabs_r = [('right', TEXT_W)]
    # main chapters: course line + page number, title line, grey rule
    hp3 = part_for(sects[2], 'header')
    ht = header_texts(hp3)
    line1, line2 = ht[0].rstrip(), ht[1].strip()
    rp = rpr_xml(24, color=None)
    rewrite(hp3, p_xml(r_xml(line1, color=None) + '<w:r>%s<w:tab/></w:r>' % rp + page_fld % ((rp,) * 4),
                       0, 0, 276, 'left', tabs=tabs_r, mark=rp)
            + p_xml(r_xml(line2, color=None), 0, 0, 276, 'left', tabs=tabs_r, mark=rp)
            + p_xml(HR_RUN, 0, 200, 276, 'left', tabs=tabs_r, ind={'left': -720, 'right': -510, 'firstLine': 0},
                    mark='<w:rPr/>'))
    # appendices: course code + "Student's Reflection" + page number, grey rule
    for sect in sects[3:]:
        hpath = part_for(sect, 'header')
        t = etree.parse(hpath)
        first = next(p for p in t.getroot().iter(q('p')) if ptext(p).strip())
        txt = re.sub(r'\s+\d*\s*$', '', ptext(first))
        assert txt.count(':') >= 1, txt
        code, rest = txt.split(':', 1)
        r18 = rpr_xml(18, color=None)
        rewrite(hpath, p_xml(r_xml(code, sz=24, color=None) + r_xml(':' + rest, sz=18, color=None)
                             + '<w:r>%s<w:tab/></w:r>' % r18 + page_fld % ((r18,) * 4),
                             200, 200, 276, 'left', tabs=tabs_r, mark=r18)
                + p_xml(HR_RUN, 200, 200, 276, 'left', tabs=tabs_r,
                        ind={'left': -720, 'right': -510, 'firstLine': 0}, mark='<w:rPr/>'))
    # front matter (certificate to the lists): one empty paragraph in the header and in the footer,
    # spaced 200/200/276 with a right tab at 9000, as in the reference, whose front-matter header
    # and footer get that spacing from its document defaults. Their height decides where the body
    # of each front-matter page starts and ends, so without it every title sits ~0.3 in too high.
    rewrite(part_for(sects[1], 'header'),
            p_xml('', 200, 200, 276, 'left', tabs=[('right', 9000)], mark='<w:rPr/>'))
    rewrite(part_for(sects[1], 'footer'),
            p_xml('', 200, 200, 276, 'right', tabs=[('right', 9000)], mark='<w:rPr/>'))
    for sect in sects[2:]:
        fpath = part_for(sect, 'footer')
        txt = header_texts(fpath)[0]
        left, num = re.match(r'(.*?)(?:\t\s*|\s{2,})(\S+)\s*$', txt).groups()
        left = left.rstrip()
        r20 = '<w:rPr><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr>'
        rewrite(fpath, p_xml('', 200, 200, 276, 'left', tabs=tabs_r, mark=r20)
                + p_xml(HR_RUN, 200, 200, 276, 'left', tabs=tabs_r,
                        ind={'left': -540, 'right': -330, 'firstLine': 0}, mark=r20)
                + p_xml(r_xml(left, sz=18, color=None) + '<w:r>%s<w:tab/></w:r>' % rpr_xml(18, color=None)
                        + r_xml(num, sz=18, b=True, i=True, color=None),
                        200, 200, 276, 'left', tabs=tabs_r, mark=rpr_xml(18, b=True, i=True, color=None)))

    # ---------------------------------------------------------------- table of contents
    toc_title = ftp['Table of Contents']
    old = []
    el = toc_title.getnext()
    while el is not ftp['List of Acronyms']:
        old.append(el)
        el = el.getnext()
    front_map = {'Certificate': 'CERTIFICATE', 'Offer Letter': 'Offer Letter',
                 'Completion Certificate': 'Industry Internship Completion Certificate',
                 'Student’s Declaration': 'STUDENT DECLARATION'}
    entries = []
    for p in old:
        t = ptext(p).strip()
        if not t:
            continue
        ind = p.find(q('pPr') + '/' + q('ind'))
        left = int(float(ind.get(q('left'), '0'))) if ind is not None else 0
        level = {0: 1, 360: 2, 720: 3}[left]
        m = re.match(r'^(.*?)(\d+|[ivxlc]+)?$', t)
        cands = []
        if re.search(r'\d+$', t):
            cands.append(re.sub(r'\d+$', '', t))
        if re.search(r'[ivxlc]+$', t):
            cands.append(re.sub(r'[ivxlc]+$', '', t))
        cands.append(t)
        title_txt = None
        for c in cands:
            c = c.strip()
            tgt = front_map.get(c, c)
            if c.startswith('Appendix 1:'):
                tgt = 'Appendix 1: Learning and Reflection'
            if c in ('4. Conclusion', '5. References'):
                c = {'4. Conclusion': '5. Conclusion', '5. References': '6. References'}[c]
                tgt = c
            try:
                find(tgt)
                title_txt = (c, tgt)
                break
            except KeyError:
                continue
        assert title_txt, t
        entries.append({'title': title_txt[0], 'target': title_txt[1], 'level': level})
    k = next(i for i, e in enumerate(entries) if e['title'] == '5. Conclusion')
    entries.insert(k, {'title': sdg['heading'], 'target': sdg['heading'], 'level': 1})
    cat = 'front'
    for e in entries:
        if e['title'] == '1. Introduction':
            cat = 'main'
        if e['title'].startswith('Appendix'):
            cat = 'app'
        e['cat'] = cat
    for p in old:
        body.remove(p)
    tp = pages.get('toc', {})
    xml = []
    for n, e in enumerate(entries):
        anchor = 'toc_%d' % (n + 1)
        bookmark(find(e['target']), anchor)
        rp = rpr_xml(22, b=e['level'] == 1)
        num = str(tp.get(e['title'], '0'))
        xml.append(p_xml('<w:hyperlink w:anchor="%s" w:history="1"><w:r>%s<w:t xml:space="preserve">%s'
                         '</w:t><w:tab/><w:t xml:space="preserve">%s</w:t></w:r></w:hyperlink>'
                         % (anchor, rp, escape(e['title']), num),
                         60, 0, 240, 'left', ind={'left': {1: 0, 2: 360, 3: 720}[e['level']], 'firstLine': 0},
                         tabs=[('right', TEXT_W)], mark=rp))
    prev = toc_title
    for e in frag(''.join(xml)):
        prev.addnext(e)
        prev = e

    # ---------------------------------------------------------------- lists of figures / tables
    caps = []
    for key, t in (('fig', 'List of Figures'), ('tab', 'List of Tables')):
        tb = ftp[t].getnext()
        for tr in tb.findall(q('tr'))[1:]:
            cells = tr.findall(q('tc'))
            label = ptext(cells[1]).strip()
            caps.append({'kind': key, 'label': label})
            num = str(pages.get(key, {}).get(label, '0'))
            ts = list(cells[3].iter(q('t')))
            ts[0].text = num
            for x in ts[1:]:
                x.text = ''

    json.dump({'toc': entries, 'captions': caps},
              open(os.path.join(os.path.dirname(os.path.abspath(dst)), 'toc_targets.json'), 'w'),
              indent=1, ensure_ascii=False)
    tree.write(doc_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    print('ok: %d toc entries, %d captions, pages=%s' % (len(entries), len(caps), bool(pages)))


if __name__ == '__main__':
    main()
