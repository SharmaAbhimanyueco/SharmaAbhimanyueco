"""Per-class formatting statistics for a docx (effective values incl. style + docDefaults).

usage: python3 -I fmt_stats.py <unpacked_dir>
Classes: H1..H4 (by pStyle), body (plain paragraph in body), list (numPr), caption-table,
caption-figure, source, toc, table-cell, empty.
Reports char-weighted distribution of: font, size, bold, italic; and paragraph-level
distribution of jc, spacing before/after/line, indent.
"""
import sys, os, re, collections
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'


def q(t):
    return '{%s}%s' % (W, t)


d = sys.argv[1]
st = etree.parse(os.path.join(d, 'word', 'styles.xml')).getroot()
doc = etree.parse(os.path.join(d, 'word', 'document.xml')).getroot()

styles = {s.get(q('styleId')): s for s in st.findall(q('style'))}
dd = st.find(q('docDefaults'))
dd_r = dd.find('.//' + q('rPr')) if dd is not None else None
dd_p = dd.find('.//' + q('pPr')) if dd is not None else None


def chain(sid):
    out = []
    while sid and sid in styles:
        out.append(styles[sid])
        b = styles[sid].find(q('basedOn'))
        sid = b.get(q('val')) if b is not None else None
    return out


def rprop(rprs, name, attr='val'):
    for rp in rprs:
        if rp is None:
            continue
        el = rp.find(q(name))
        if el is not None:
            if name == 'rFonts':
                return el.get(q('ascii')) or el.get(q('hAnsi')) or ('theme:' + str(el.get(q('asciiTheme'))))
            v = el.get(q(attr))
            if name in ('b', 'i'):
                return v not in ('0', 'false')
            return v
    return None


def pprop(pprs, name, attr):
    for pp in pprs:
        if pp is None:
            continue
        el = pp.find(q(name))
        if el is not None and el.get(q(attr)) is not None:
            return el.get(q(attr))
    return None


def classify(p, text, in_table, sid):
    if in_table:
        return 'table-cell'
    if not text.strip():
        return 'empty'
    if sid and sid.lower().startswith('heading'):
        return 'H' + sid[-1]
    if sid and sid.lower().startswith('toc'):
        return 'toc'
    t = text.strip()
    if re.match(r'^Table\s+[A-Z]?\d', t):
        return 'caption-table'
    if re.match(r'^Fig(ure|\.)\s*[A-Z]?\d', t):
        return 'caption-figure'
    if re.match(r'^Source', t):
        return 'source'
    ppr = p.find(q('pPr'))
    if ppr is not None and ppr.find(q('numPr')) is not None:
        return 'list'
    return 'body'


stats = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
examples = collections.defaultdict(list)

body = doc.find(q('body'))
for p in body.iter(q('p')):
    in_table = any(a.tag == q('tc') for a in p.iterancestors())
    in_toc = False
    for a in p.iterancestors():
        if a.tag == q('sdt'):
            in_toc = True
    ppr = p.find(q('pPr'))
    sid = None
    if ppr is not None and ppr.find(q('pStyle')) is not None:
        sid = ppr.find(q('pStyle')).get(q('val'))
    text = ''.join(t.text or '' for t in p.iter(q('t')))
    cls = 'toc' if in_toc else classify(p, text, in_table, sid)
    sch = chain(sid) if sid else chain('Normal')
    pprs = [ppr] + [s.find(q('pPr')) for s in sch] + [dd_p]
    jc = pprop(pprs, 'jc', 'val') or 'left'
    sb = pprop(pprs, 'spacing', 'before') or '0'
    sa = pprop(pprs, 'spacing', 'after') or '0'
    ln = pprop(pprs, 'spacing', 'line') or '240'
    il = pprop(pprs, 'ind', 'left') or '0'
    fl = pprop(pprs, 'ind', 'firstLine') or pprop(pprs, 'ind', 'hanging') and ('-' + pprop(pprs, 'ind', 'hanging')) or '0'
    S = stats[cls]
    S['jc'][jc] += 1
    S['before/after/line'][(sb, sa, ln)] += 1
    S['ind left/first'][(il, fl)] += 1
    if len(examples[cls]) < 4 and text.strip():
        examples[cls].append(text.strip()[:60])
    for r in p.iter(q('r')):
        t = ''.join(x.text or '' for x in r.iter(q('t')))
        if not t.strip():
            continue
        rpr = r.find(q('rPr'))
        rprs = [rpr] + [s.find(q('rPr')) for s in sch] + [dd_r]
        n = len(t)
        S['font'][rprop(rprs, 'rFonts')] += n
        S['size'][rprop(rprs, 'sz')] += n
        S['bold'][bool(rprop(rprs, 'b'))] += n
        S['italic'][bool(rprop(rprs, 'i'))] += n
        S['color'][rprop(rprs, 'color')] += n

order = ['H1', 'H2', 'H3', 'H4', 'body', 'list', 'caption-table', 'caption-figure', 'source', 'toc', 'table-cell']
for cls in order + [c for c in stats if c not in order and c != 'empty']:
    if cls not in stats:
        continue
    print('==== %s   e.g. %s' % (cls, ' | '.join(examples[cls])))
    for k, c in stats[cls].items():
        tot = sum(c.values())
        top = ', '.join('%s:%d%%' % (kk, round(100 * v / tot)) for kk, v in c.most_common(5))
        print('   %-18s %s' % (k, top))
