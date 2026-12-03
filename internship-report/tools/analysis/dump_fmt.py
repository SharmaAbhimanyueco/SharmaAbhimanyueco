"""Dump paragraph/run/table/section formatting of an unpacked .docx in document order.

usage: python3 -I dump_fmt.py <unpacked_dir> <out_prefix>
writes <out_prefix>.body.txt, <out_prefix>.styles.txt, <out_prefix>.hf.txt
"""
import sys, os, re
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS = {'w': W, 'r': R}


def q(tag):
    return '{%s}%s' % (W, tag)


def local(tag):
    return tag.split('}')[-1] if '}' in tag else tag


def attrs(el):
    out = []
    for k, v in el.attrib.items():
        out.append('%s=%s' % (local(k), v))
    return ','.join(out)


SKIP_RPR = {'lang', 'rtl', 'cs', 'noProof', 'webHidden'}
SKIP_PPR = {'rPr'}


def compact(el, skip=()):
    """compact one-line description of a pPr / rPr / tblPr etc."""
    if el is None:
        return ''
    parts = []
    for ch in el:
        if not isinstance(ch.tag, str):
            continue
        n = local(ch.tag)
        if n in skip:
            continue
        if n == 'rFonts':
            a = ch.attrib
            f = a.get(q('ascii')) or a.get(q('hAnsi')) or a.get(q('asciiTheme')) or ''
            parts.append('font=%s' % f)
            continue
        if n in ('sz',):
            parts.append('sz=%s' % ch.get(q('val')))
            continue
        if n in ('szCs', 'kern', 'bCs', 'iCs'):
            continue
        sub = [c for c in ch if isinstance(c.tag, str)]
        if sub:
            parts.append('%s{%s}' % (n, ' '.join('%s(%s)' % (local(c.tag), attrs(c)) for c in sub)))
        else:
            a = attrs(ch)
            parts.append('%s(%s)' % (n, a) if a else n)
    return ' '.join(parts)


def para_text(p):
    txt = []
    for node in p.iter():
        if not isinstance(node.tag, str):
            continue
        # skip anything inside paragraph properties (tab-stop definitions etc.)
        if any(local(a.tag) == 'pPr' for a in node.iterancestors() if isinstance(a.tag, str)):
            continue
        n = local(node.tag)
        if n == 't':
            txt.append(node.text or '')
        elif n == 'tab':
            txt.append('<TAB>')
        elif n == 'br':
            t = node.get(q('type'))
            txt.append('<BR:%s>' % t if t else '<BR>')
        elif n == 'instrText':
            txt.append('{FLD:%s}' % (node.text or '').strip())
        elif n == 'drawing' or n == 'pict':
            txt.append('<IMG>')
    return ''.join(txt)


def run_sigs(p):
    sigs = []
    for r in p.iter(q('r')):
        rpr = r.find(q('rPr'))
        t = ''.join((x.text or '') for x in r.iter(q('t')))
        if not t.strip():
            continue
        s = compact(rpr, SKIP_RPR) if rpr is not None else ''
        if sigs and sigs[-1][0] == s:
            sigs[-1][1] += len(t)
        else:
            sigs.append([s, len(t)])
    return sigs


def describe_sect(sp, rels):
    out = []
    for ch in sp:
        if not isinstance(ch.tag, str):
            continue
        n = local(ch.tag)
        if n in ('headerReference', 'footerReference'):
            rid = ch.get('{%s}id' % R)
            out.append('%s[%s]->%s' % (n, ch.get(q('type')), rels.get(rid, rid)))
        else:
            out.append('%s(%s)' % (n, attrs(ch)) if not len(ch) else '%s{%s}' % (n, compact(ch)))
    return ' | '.join(out)


def load_rels(d):
    rels = {}
    p = os.path.join(d, 'word', '_rels', 'document.xml.rels')
    if os.path.exists(p):
        t = etree.parse(p)
        for rel in t.getroot():
            rels[rel.get('Id')] = rel.get('Target')
    return rels


def dump_table(tbl, out, depth, idx):
    tp = tbl.find(q('tblPr'))
    grid = [g.get(q('w')) for g in tbl.findall(q('tblGrid') + '/' + q('gridCol'))]
    rows = tbl.findall(q('tr'))
    out.append('%sTABLE#%d rows=%d grid=%s tblPr: %s' % ('  ' * depth, idx, len(rows), grid, compact(tp)))
    for ri, tr in enumerate(rows):
        trpr = tr.find(q('trPr'))
        cells = tr.findall(q('tc'))
        for ci, tc in enumerate(cells):
            tcpr = tc.find(q('tcPr'))
            out.append('%s  r%dc%d tcPr: %s %s' % ('  ' * depth, ri, ci, compact(tcpr), ('trPr: ' + compact(trpr)) if (ci == 0 and trpr is not None) else ''))
            for p in tc.findall(q('p')):
                dump_para(p, out, depth + 2, None)
            for sub in tc.findall(q('tbl')):
                dump_table(sub, out, depth + 2, -1)


def dump_para(p, out, depth, idx, rels=None):
    ppr = p.find(q('pPr'))
    style = ''
    if ppr is not None:
        ps = ppr.find(q('pStyle'))
        if ps is not None:
            style = ps.get(q('val'))
    txt = para_text(p)
    sigs = run_sigs(p)
    sig_s = ' || '.join('[%s]x%d' % (s, n) for s, n in sigs[:6])
    pre = '  ' * depth
    tag = ('P#%d' % idx) if idx is not None else 'p'
    out.append('%s%s style=%s pPr: %s' % (pre, tag, style, compact(ppr, ('pStyle', 'rPr', 'sectPr'))))
    if ppr is not None and ppr.find(q('rPr')) is not None:
        out.append('%s   markRPr: %s' % (pre, compact(ppr.find(q('rPr')), SKIP_RPR)))
    out.append('%s   runs: %s' % (pre, sig_s))
    out.append('%s   text: %s' % (pre, txt[:220].replace('\n', ' ')))
    if ppr is not None and ppr.find(q('sectPr')) is not None and rels is not None:
        out.append('%s   *** SECTION BREAK: %s' % (pre, describe_sect(ppr.find(q('sectPr')), rels)))


def dump_body(d, outp):
    rels = load_rels(d)
    doc = etree.parse(os.path.join(d, 'word', 'document.xml'))
    body = doc.getroot().find(q('body'))
    out = []
    cnt = {'p': 0, 't': 0}

    def walk(container, depth):
        for el in container:
            if not isinstance(el.tag, str):
                continue
            n = local(el.tag)
            if n == 'p':
                dump_para(el, out, depth, cnt['p'], rels)
                cnt['p'] += 1
            elif n == 'tbl':
                dump_table(el, out, depth, cnt['t'])
                cnt['t'] += 1
            elif n == 'sectPr':
                out.append('*** FINAL SECTION: %s' % describe_sect(el, rels))
            elif n == 'sdt':
                sp = el.find(q('sdtPr'))
                out.append('%s<sdt %s>' % ('  ' * depth, compact(sp)[:160] if sp is not None else ''))
                sc = el.find(q('sdtContent'))
                if sc is not None:
                    walk(sc, depth + 1)
                out.append('%s</sdt>' % ('  ' * depth))
            else:
                out.append('%s<%s>' % ('  ' * depth, n))

    walk(body, 0)
    open(outp + '.body.txt', 'w').write('\n'.join(out))


def dump_styles(d, outp):
    st = etree.parse(os.path.join(d, 'word', 'styles.xml')).getroot()
    out = []
    dd = st.find(q('docDefaults'))
    if dd is not None:
        out.append('DOCDEFAULTS rPr: %s' % compact(dd.find('.//' + q('rPr'))))
        out.append('DOCDEFAULTS pPr: %s' % compact(dd.find('.//' + q('pPr'))))
    for s in st.findall(q('style')):
        sid = s.get(q('styleId'))
        nm = s.find(q('name'))
        based = s.find(q('basedOn'))
        out.append('STYLE %s type=%s name=%s basedOn=%s default=%s' % (
            sid, s.get(q('type')), nm.get(q('val')) if nm is not None else '',
            based.get(q('val')) if based is not None else '', s.get(q('default'))))
        if s.find(q('pPr')) is not None:
            out.append('   pPr: %s' % compact(s.find(q('pPr'))))
        if s.find(q('rPr')) is not None:
            out.append('   rPr: %s' % compact(s.find(q('rPr')), SKIP_RPR))
        if s.find(q('tblPr')) is not None:
            out.append('   tblPr: %s' % compact(s.find(q('tblPr'))))
    open(outp + '.styles.txt', 'w').write('\n'.join(out))


def dump_hf(d, outp):
    out = []
    wd = os.path.join(d, 'word')
    for fn in sorted(os.listdir(wd)):
        if re.match(r'(header|footer)\d+\.xml$', fn):
            root = etree.parse(os.path.join(wd, fn)).getroot()
            out.append('==== %s' % fn)
            i = 0
            for el in root:
                if local(el.tag) == 'p':
                    dump_para(el, out, 1, i)
                    i += 1
                elif local(el.tag) == 'tbl':
                    dump_table(el, out, 1, 0)
                else:
                    out.append('  <%s>' % local(el.tag))
                    for p in el.iter(q('p')):
                        dump_para(p, out, 2, i)
                        i += 1
    # settings
    sp = os.path.join(wd, 'settings.xml')
    if os.path.exists(sp):
        root = etree.parse(sp).getroot()
        out.append('==== settings.xml: ' + compact(root))
    open(outp + '.hf.txt', 'w').write('\n'.join(out))


if __name__ == '__main__':
    d, outp = sys.argv[1], sys.argv[2]
    dump_body(d, outp)
    dump_styles(d, outp)
    dump_hf(d, outp)
    print('ok', outp)
