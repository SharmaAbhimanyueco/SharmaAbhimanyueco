"""Print raw XML of the paragraph(s)/table containing a text snippet.
usage: python3 -I px.py <docx_unpacked_dir_or_xml> <snippet> [max_hits=1] [--table]
"""
import sys, os, re
from lxml import etree
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
src, snip = sys.argv[1], sys.argv[2]
mx = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 1
want_tbl = '--table' in sys.argv
path = src if src.endswith('.xml') else os.path.join(src, 'word', 'document.xml')
root = etree.parse(path).getroot()
hits = 0
for p in root.iter('{%s}p' % W):
    t = ''.join(x.text or '' for x in p.iter('{%s}t' % W))
    if snip in t:
        el = p
        if want_tbl:
            while el is not None and el.tag != '{%s}tbl' % W:
                el = el.getparent()
            if el is None:
                el = p
        s = etree.tostring(el, encoding='unicode')
        s = re.sub(r' xmlns:\w+="[^"]+"', '', s)
        print(s[:int(os.environ.get('MAXC', '6000'))])
        print('-----')
        hits += 1
        if hits >= mx:
            break
print('hits', hits)
