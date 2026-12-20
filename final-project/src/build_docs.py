from pathlib import Path
from docx import Document
from docx.shared import Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(r'C:\Users\A\Documents\PBL-Final-2026-TeacherFeedback-Revision')

def set_cell_shading(cell, fill):
    tcPr=cell._tc.get_or_add_tcPr(); shd=tcPr.find(qn('w:shd'))
    if shd is None: shd=OxmlElement('w:shd'); tcPr.append(shd)
    shd.set(qn('w:fill'),fill)

def set_cell_margins(cell, top=80, start=100, bottom=80, end=100):
    tc=cell._tc; tcPr=tc.get_or_add_tcPr(); mar=tcPr.first_child_found_in('w:tcMar')
    if mar is None: mar=OxmlElement('w:tcMar'); tcPr.append(mar)
    for m,v in [('top',top),('start',start),('bottom',bottom),('end',end)]:
        node=mar.find(qn('w:'+m))
        if node is None: node=OxmlElement('w:'+m); mar.append(node)
        node.set(qn('w:w'),str(v)); node.set(qn('w:type'),'dxa')

def add_page_num(paragraph):
    run=paragraph.add_run()
    fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); run._r.addnext(fld)

def setup(doc,title):
    sec=doc.sections[0]
    sec.page_width=Mm(210); sec.page_height=Mm(297)
    sec.left_margin=Mm(22); sec.right_margin=Mm(22); sec.top_margin=Mm(20); sec.bottom_margin=Mm(20)
    styles=doc.styles
    normal=styles['Normal']; normal.font.name='Microsoft YaHei'; normal._element.rPr.rFonts.set(qn('w:eastAsia'),'微软雅黑'); normal.font.size=Pt(10.5)
    normal.paragraph_format.line_spacing=1.18; normal.paragraph_format.space_after=Pt(5)
    for name,size,color in [('Title',20,'102E43'),('Heading 1',15,'006B6B'),('Heading 2',12.5,'006B6B'),('Heading 3',11.5,'435F71')]:
        st=styles[name]; st.font.name='Microsoft YaHei'; st._element.rPr.rFonts.set(qn('w:eastAsia'),'微软雅黑'); st.font.size=Pt(size); st.font.bold=True; st.font.color.rgb=RGBColor.from_string(color); st.paragraph_format.space_before=Pt(10); st.paragraph_format.space_after=Pt(5)
    header=sec.header.paragraphs[0]; header.text=title; header.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    for r in header.runs: r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string('78909C')
    footer=sec.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.CENTER; add_page_num(footer)
    return doc

def add_para(doc,text,style=None,bold_prefix=None):
    p=doc.add_paragraph(style=style)
    if bold_prefix and text.startswith(bold_prefix):
        p.add_run(bold_prefix).bold=True; p.add_run(text[len(bold_prefix):])
    else: p.add_run(text)
    return p

def render_md(md_path,out_path,title):
    lines=Path(md_path).read_text(encoding='utf-8-sig').splitlines()
    doc=setup(Document(),title)
    in_code=False; code=[]; table_rows=[]
    def flush_table():
        nonlocal table_rows
        if not table_rows:return
        rows=[]
        for row in table_rows:
            vals=[x.strip() for x in row.strip().strip('|').split('|')]
            if all(set(v)<=set('-: ') for v in vals): continue
            rows.append(vals)
        if rows:
            n=max(len(r) for r in rows); tbl=doc.add_table(rows=0,cols=n); tbl.alignment=WD_TABLE_ALIGNMENT.CENTER; tbl.style='Table Grid'
            for i,row in enumerate(rows):
                cells=tbl.add_row().cells
                for j in range(n):
                    cells[j].text=row[j] if j<len(row) else ''
                    cells[j].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; set_cell_margins(cells[j])
                    if i==0:
                        set_cell_shading(cells[j],'D9EFEC')
                        for r in cells[j].paragraphs[0].runs: r.bold=True; r.font.color.rgb=RGBColor.from_string('006B6B')
                    for p in cells[j].paragraphs:
                        p.paragraph_format.space_after=Pt(1)
                        for r in p.runs: r.font.size=Pt(8.5)
            doc.add_paragraph().paragraph_format.space_after=Pt(1)
        table_rows=[]
    for line in lines:
        if line.strip().startswith('```'):
            if in_code:
                p=doc.add_paragraph(); p.paragraph_format.left_indent=Mm(6); p.paragraph_format.right_indent=Mm(6); p.paragraph_format.space_after=Pt(6)
                r=p.add_run('\n'.join(code)); r.font.name='Consolas'; r.font.size=Pt(8.7); r.font.color.rgb=RGBColor.from_string('263238')
                code=[]; in_code=False
            else:
                flush_table(); in_code=True
            continue
        if in_code: code.append(line); continue
        if line.startswith('|'):
            table_rows.append(line); continue
        flush_table()
        if not line.strip(): continue
        if line.startswith('# '):
            p=doc.add_paragraph(style='Title'); p.add_run(line[2:].strip())
        elif line.startswith('### '): add_para(doc,line[4:].strip(),'Heading 3')
        elif line.startswith('## '): add_para(doc,line[3:].strip(),'Heading 2')
        elif line.startswith('#'): add_para(doc,line.lstrip('#').strip(),'Heading 1')
        elif re.match(r'^\d+\. ',line):
            p=doc.add_paragraph(style='List Number'); p.add_run(re.sub(r'^\d+\. ','',line))
        elif line.startswith('- '):
            p=doc.add_paragraph(style='List Bullet'); p.add_run(line[2:])
        elif line.startswith('> '):
            p=doc.add_paragraph(); p.paragraph_format.left_indent=Mm(8); r=p.add_run(line[2:]); r.italic=True; r.font.color.rgb=RGBColor.from_string('435F71')
        else:
            add_para(doc,line)
    flush_table()
    doc.core_properties.title=title; doc.core_properties.author='南铂山'
    doc.save(out_path)
    return out_path

import re
outs=[]
outs.append(render_md(ROOT/'docs/异常检测与本项目读懂手册.md',ROOT/'docs/异常检测与本项目读懂手册.docx','异常检测与本项目读懂手册'))
outs.append(render_md(ROOT/'docs/课程要求对照与提交自查.md',ROOT/'docs/课程要求对照与提交自查.docx','课程要求对照与提交自查'))
outs.append(render_md(ROOT/'talk/逐页讲稿与答辩.md',ROOT/'talk/教师反馈修订版_逐页讲稿与答辩.docx','教师反馈修订版逐页讲稿与答辩'))
print('\n'.join(map(str,outs)))
