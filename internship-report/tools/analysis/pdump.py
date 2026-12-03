"""Compact raw dump of top-level body paragraphs i..j: pPr XML, runs (rPr compact + text), drawing extents.
usage: python3 -I pdump.py <unpacked> <i> <j>"""
import sys, os, re
from lxml import etree
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
WP = 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
q = lambda t: '{%s}%s' % (W, t)
root = etree.parse(os.path.join(sys.argv[1], 'word', 'document.xml')).getroot()
body = root.find(q('body'))
paras = []
def walk(c):
    for el in c:
        if el.tag == q('p'): paras.append(el)
        elif el.tag == q('sdt'):
            sc = el.find(q('sdtContent'))
            if sc is not None: walk(sc)
walk(body)
def clean(s):
    s = re.sub(r' xmlns:\w+="[^"]+"', '', s)
    s = re.sub(r' w:rsid\w*="[0-9A-F]*"', '', s)
    s = re.sub(r' w14:\w+="[0-9A-F]*"', '', s)
    s = s.replace('<w:rtl w:val="0"/>', '').replace('<w:szCs ', '<sC ').replace('w:val=', '=')
    return s
i, j = int(sys.argv[2]), int(sys.argv[3])
for k in range(i, min(j + 1, len(paras))):
    p = paras[k]
    ppr = p.find(q('pPr'))
    print('P#%d %s' % (k, clean(etree.tostring(ppr, encoding='unicode')) if ppr is not None else ''))
    for r in p.iter(q('r')):
        rpr = r.find(q('rPr'))
        t = ''.join((x.text or '') if x.tag == q('t') else ('<TAB>' if x.tag == q('tab') else ('<BR%s>' % (x.get(q('type')) or '') if x.tag == q('br') else '')) for x in r)
        ext = r.find('.//{%s}extent' % WP)
        pict = r.find(q('pict'))
        extra = ''
        if ext is not None: extra = ' IMG cx=%s cy=%s (%.2fin x %.2fin)' % (ext.get('cx'), ext.get('cy'), int(ext.get('cx'))/914400, int(ext.get('cy'))/914400)
        if pict is not None: extra = ' PICT ' + clean(etree.tostring(pict, encoding='unicode'))[:200]
        if t.strip() or extra:
            print('   r %s | %s%s' % (clean(etree.tostring(rpr, encoding='unicode'))[:300] if rpr is not None else '', t[:90], extra))
