"""Dump table #k (document order, incl. nested in sdt) compactly: tblPr raw + first N rows raw (cleaned).
usage: python3 -I tdump.py <unpacked> <k> [rows=2] [maxc=3000]"""
import sys, os, re
from lxml import etree
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q = lambda t: '{%s}%s' % (W, t)
root = etree.parse(os.path.join(sys.argv[1], 'word', 'document.xml')).getroot()
body = root.find(q('body'))
tbls = [t for t in body.iter(q('tbl')) if not any(a.tag == q('tbl') for a in t.iterancestors())]
k = int(sys.argv[2]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 2; mx = int(sys.argv[4]) if len(sys.argv) > 4 else 3000
t = tbls[k]
def clean(s):
    s = re.sub(r' xmlns:\w+="[^"]+"', '', s); s = re.sub(r' w:rsid\w*="[0-9A-F]*"', '', s); s = re.sub(r' w14:\w+="[0-9A-F]*"', '', s)
    for pat in (r'<w:rtl w:val="0"/>', r'<w:rFonts [^>]*/>', r'<w:szCs [^>]*/>', r'<w:bCs [^>]*/>', r'<w:iCs [^>]*/>'):
        s = re.sub(pat, '', s)
    return s.replace('w:val=', '=')
print('ntables', len(tbls))
print(clean(etree.tostring(t.find(q('tblPr')), encoding='unicode')))
print(clean(etree.tostring(t.find(q('tblGrid')), encoding='unicode'))[:300])
for tr in t.findall(q('tr'))[:n]:
    print('ROW', clean(etree.tostring(tr, encoding='unicode'))[:mx])
