"""Compact outline from a dump_fmt body file. usage: python3 -I outline.py <x.body.txt>"""
import re, sys
lines = open(sys.argv[1]).read().split('\n')
out = []
for i, l in enumerate(lines):
    m = re.match(r'(\s*)(P#\d+|p) style=(\S*) pPr: (.*)', l)
    if m:
        dep, pid, st, ppr = m.groups()
        sp = re.search(r'spacing\(([^)]*)\)', ppr); jc = re.search(r'jc\(val=(\w+)\)', ppr); ind = re.search(r'ind\(([^)]*)\)', ppr)
        flags = [f.split('(')[0] for f in ('pageBreakBefore(val=1)', 'keepNext(val=1)', 'numPr') if f in ppr]
        j = i + 1
        mark = ''
        if j < len(lines) and 'markRPr' in lines[j]:
            mark = lines[j]; j += 1
        runs = lines[j] if j < len(lines) else ''
        txt = lines[j + 1] if j + 1 < len(lines) else ''
        sz = re.findall(r'sz=(\d+)', runs)
        fonts = set(re.findall(r'font=([^ \]]+)', runs))
        b = 'B' if re.search(r'\bb\b', runs) else ''
        it = 'I' if re.search(r'\bi\b', runs) else ''
        out.append('%s%s %s sp[%s] jc=%s ind[%s] %s sz=%s%s%s f=%s | %s' % (dep, pid, st, (sp.group(1) if sp else '').replace(',lineRule=auto', ''), jc.group(1) if jc else '', ind.group(1) if ind else '', ','.join(flags), '/'.join(sorted(set(sz))), b, it, '/'.join(sorted(fonts)), txt.split('text: ', 1)[1][:100] if 'text: ' in txt else ''))
        k = j + 2
        if k < len(lines) and '*** SECTION' in lines[k]:
            out.append('   ' + lines[k].strip()[:300])
    elif l.lstrip().startswith(('TABLE#', '<sdt', '</sdt', '*** FINAL')) or re.match(r'\s*r\d+c\d+ ', l):
        out.append(l[:200])
print('\n'.join(out))
