from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
d=Document('CIA3_Cloud_Cost_Report.docx')
cp=d.core_properties; cp.author=''; cp.last_modified_by=''; cp.comments=''; cp.keywords=''
for s in d.sections:
    s.top_margin=s.bottom_margin=Cm(1.8); s.left_margin=s.right_margin=Cm(1.9)
for st in d.styles:
    try:
        if st.type==1:
            st.font.name='Calibri'; rpr=st.element.get_or_add_rPr(); rf=rpr.find(qn('w:rFonts'))
            if rf is None: rf=OxmlElement('w:rFonts'); rpr.append(rf)
            for a in ('w:ascii','w:hAnsi','w:cs','w:eastAsia'): rf.set(qn(a),'Calibri')
    except Exception: pass
for name,size in (('Normal',10.5),('Body Text',10.5),('First Paragraph',10.5),('Compact',10.5),('Title',20),('Subtitle',12),('Heading 1',15),('Heading 2',12.5)):
    try: d.styles[name].font.size=Pt(size)
    except KeyError: pass
for name in ('Body Text','First Paragraph','Compact'):
    try: pf=d.styles[name].paragraph_format; pf.space_after=Pt(4); pf.space_before=Pt(2)
    except KeyError: pass
for t in d.tables:
    b=OxmlElement('w:tblBorders')
    for e in ('top','left','bottom','right','insideH','insideV'):
        el=OxmlElement('w:'+e); el.set(qn('w:val'),'single'); el.set(qn('w:sz'),'4'); el.set(qn('w:color'),'888888'); b.append(el)
    t._tbl.tblPr.append(b)
    for i,row in enumerate(t.rows):
        for c in row.cells:
            if i==0:
                sh=OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:fill'),'DCE6F1'); c._tc.get_or_add_tcPr().append(sh)
            for p in c.paragraphs:
                p.paragraph_format.space_after=Pt(1); p.paragraph_format.space_before=Pt(1)
                for r in p.runs: r.font.size=Pt(9)
d.save('CIA3_Cloud_Cost_Report.docx')
