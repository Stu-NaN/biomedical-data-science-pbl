"""Typeset the manuscript with editable Word text/tables; figures from figures.py."""
from datetime import datetime, timezone
from pathlib import Path
import csv, json
from docx import Document
from docx.shared import Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as A, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement as O
from docx.oxml.ns import qn

B = Path(__file__).resolve().parents[1]


def rows(f):
    with open(B / f, encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


audit = rows("data/image_audit.csv")
d = rows("results/dataset_summary.csv")
s = json.loads((B / "results/summary.json").read_text())
m = s["macro"]
names = ["ZhangLab", "CheXpert", "SARS-CoV-2 CT", "ISIC 2018", "Br35H", "APTOS 2019", "OCT2017"]
labels = [
    "胸片：正常 / 肺炎",
    "胸片：正常 / 异常",
    "胸部 CT：非新冠 / 新冠",
    "皮肤镜：痣 / 其他",
    "脑 MRI：无 / 有肿瘤",
    "眼底：0 级 / 1–4 级",
    "视网膜：正常 / 三类病变",
]
fmt = lambda n: f"{int(n):,}"
main = lambda r: [
    format(float(r[k]), ".2f" if k in ["raw", "global", "near32"] else "+.2f").replace("-", "−")
    for k in ("raw", "global", "near32", "delta", "vs_raw")
]
tables = {
    "audit": (
        [31, 49, 16, 20, 15, 16, 17],
        [["影像任务", "参照类 / 异常类", "训练", "原评估", "剔除", "参照", "异常"]]
        + [
            [
                n,
                l,
                fmt(r["train"]),
                fmt(int(r["n0"]) + int(r["n1"])),
                t["drop"],
                fmt(r["clean_n0"]),
                fmt(r["clean_n1"]),
            ]
            for n, l, r, t in zip(names, labels, audit, d)
        ]
        + [["合计", "", fmt(s["audit"]["train"]), "7,405", "144", "2,365", "4,896"]],
        2,
    ),
    "main": (
        [33, 19, 19, 20, 21, 27, 25],
        [["任务", "原始", "全库 G", "近邻 R32", "R32−G", "R32−原始", "正向次数"]]
        + [[n, *main(r), r["positive_seeds"] + "/7"] for n, r in zip(names, d)]
        + [["宏平均", *main(m), str(s["seed_wins"]) + "/49"]],
        1,
    ),
    "design": (
        [29, 70, 65],
        [
            ["对照", "评分规则", "要检验的解释"],
            ["原始分数", "直接取两个视图的平均重建误差", "标准化本身是否有用"],
            ["随机 32 张", "每张查询独立无放回抽取 32 张", "缩小样本量是否足以改善排序"],
            ["单尺度", "同一近邻集合，每个视图只留一个尺度", "逐位置的差异是否值得保留"],
            ["K = 16、64", "按相同顺序缩小或扩大近邻集合", "增益是否依赖特定的邻居数量"],
        ],
        3,
    ),
    "sens": (
        [62, 75, 27],
        [
            ["分析条件", "纳入方式", "差值（点）"],
            ["主分析", "清理后，七项等权，K = 32", f"{m['delta']:+.3f}"],
            ["保留原评估集", "7,405 张，不清理", f"{m['full_delta']:+.3f}"],
            ["近邻数减半 / 加倍", "K = 16 / 64", f"{s['d16']:+.2f} / {s['d64']:+.2f}"],
            ["逐次去掉一项", "剩余六项等权", f"{s['loo'][0]:.2f} 至 {s['loo'][1]:.2f}"],
            ["排除 APTOS 与 OCT", "其余五项等权", f"{s['excluding_overlapping_tasks']:+.3f}"],
            ["按清理集图数加权", "较大任务得到较高权重", f"{s['weighted_by_image_count']:+.3f}"],
        ],
        2,
    ),
}
ink = "142E42"
teal = "006B6B"
gray = "435F71"
body = "192D3C"
ms = "微软雅黑"
cn = "宋体"
latin = "Times New Roman"
doc = Document()
sec = doc.sections[0]
sec.page_width = Mm(210)
sec.page_height = Mm(297)
sec.left_margin = sec.right_margin = Mm(23)
sec.top_margin = Mm(22)
sec.bottom_margin = Mm(20)
sec.header_distance = Mm(10.6)
sec.footer_distance = Mm(9.8)
for g in sec._sectPr.findall(qn("w:docGrid")):
    sec._sectPr.remove(g)


def el(tag, **attrs):
    e = O("w:" + tag)
    for k, v in attrs.items():
        e.set(qn("w:" + k), str(v))
    return e


def add(p, text, sz=11, col=body, bold=False, face=cn, en=latin):
    r = p.add_run(text)
    r.font.name = en
    r.font.size = Pt(sz)
    r.font.color.rgb = RGBColor.from_string(col)
    r.bold = bold
    f = r._element.get_or_add_rPr().rFonts
    f.set(qn("w:eastAsia"), face)
    for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme"):
        if qn("w:" + a) in f.attrib:
            del f.attrib[qn("w:" + a)]
    return r


def config(p, line, pre=0, post=0, align=A.LEFT):
    f = p.paragraph_format
    f.line_spacing = Pt(line)
    f.space_before = Pt(pre)
    f.space_after = Pt(post)
    f.widow_control = False
    f.keep_with_next = False
    f.keep_together = False
    p.alignment = align
    return p


def para(line, pre=0, post=0, align=A.LEFT, style=None):
    return config(doc.add_paragraph(style=style), line, pre, post, align)


for head in [True, False]:
    p = config((sec.header if head else sec.footer).paragraphs[0], 14)
    p.style=doc.styles["Normal"]
    p.paragraph_format.tab_stops.clear_all()
    p.paragraph_format.tab_stops.add_tab_stop(Mm(164), WD_TAB_ALIGNMENT.RIGHT)
    b = el("pBdr")
    b.append(
        el(
            "bottom" if head else "top",
            val="single",
            sz=7 if head else 4,
            space=4,
            color=teal if head else "BFD0D5",
        )
    )
    p._p.get_or_add_pPr().insert_element_before(b, "w:tabs", "w:spacing", "w:jc")
    if head:
        add(p, "医学图像异常检测     /     配对再分析", 8.5, teal, True, ms, "Arial")
        add(p, "\t生物医药数据科学    ·    研究论文", 8.5, gray, False, ms, "Arial")
    else:
        add(p, "南铂山     ·     相似参照与异常排序", 8.5, gray, False, ms)
        add(p, "\t", 9, gray)
        p._p.append(el("fldSimple", instr="PAGE"))


def table(key):
    widths, data, left = tables[key]
    t = doc.add_table(rows=0, cols=len(widths))
    t.autofit = False
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, w in zip(t.columns, widths):
        c.width = Mm(w)
    tb = t._tbl.tblPr
    pad = el("tblCellMar")
    tb.insert_element_before(pad, "w:tblLook")
    for side in ["top", "left", "bottom", "right"]:
        pad.append(el(side, w=58 if side in ("left", "right") else 30, type="dxa"))
    for i, row in enumerate(data):
        h = i == 0
        final = i == len(data) - 1 and key in ["audit", "main", "priority"]
        new = t.add_row()
        new._tr.get_or_add_trPr().append(el("cantSplit"))
        if h: new._tr.get_or_add_trPr().append(el("tblHeader"))
        for j, (c, v) in enumerate(zip(new.cells, row)):
            c.width = Mm(widths[j])
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tc = c._tc.get_or_add_tcPr()
            br = el("tcBorders")
            tc.insert_element_before(br, "w:vAlign")
            if h:
                br.append(el("top", val="single", sz=11, color=teal))
            br.append(
                el(
                    "bottom",
                    val="single",
                    sz=9 if i == len(data) - 1 else 5 if h else 3,
                    color=teal if i == len(data) - 1 or h else "D8E1E3",
                )
            )
            if h or final:
                tc.insert_element_before(el("shd", val="clear", fill="E9F3F3" if h else "F1F6F6"), "w:vAlign")
            p = config(
                c.paragraphs[0],
                15.2 if key == "audit" else 16.6,
                align=A.LEFT if j < left else A.RIGHT,
            )
            add(
                p,
                v,
                8.85 if key in ["audit", "design"] else 9.2,
                teal if h or final or (key == "main" and j == 4) else ink,
                h or final,
                ms if h or final else cn,
                "Arial",
            )


from statistics import mean
from PIL import Image, ImageDraw, ImageFont
import os

PAPER = B / 'paper/问题驱动版'
PAPER.mkdir(exist_ok=True, parents=True)
chest = rows('talk/problem-study/chest_checks.csv')
assert [int(x['seed']) for x in chest] == list(range(7))
assert all(int(x['cells']) == 6272 for x in chest)

def priority_row(name,key):
    values = [int(r[key+'_top50']) if key else int(r['near32_top50'])-int(r['global_top50']) for r in chest]
    return [name]+[str(x) if key else f'{x:+d}' for x in values]+[format(mean(values), '.2f' if key else '+.2f')]

tables['priority'] = (
    [40]+[14]*7+[26],
    [['评分方法']+[str(i) for i in range(7)]+['平均']]+[
        priority_row(label, key) for label,key in [('原始误差','raw'),('全库 G','global'),('近邻 R32','near32'),('R32 − G',None)]
    ],1)


def plot_chest():
    """Paired spatial SD estimates from the seven aggregate rows only."""
    fontdir=Path(os.environ.get('PBL_FONT_DIR',r'C:/Windows/Fonts'))
    colors=['#3377A5','#006F70']; dk='#152D42'; mu='#486176'; edge='#D7E2E7'
    scale=3
    im=Image.new('RGB',(1000*scale,382*scale),'white'); draw=ImageDraw.Draw(im)
    def text(x,y,v,size=18,col=dk,weight=False,anchor='mm'):
        font=ImageFont.truetype(str(fontdir/('msyhbd.ttc' if weight else 'msyh.ttc')),size*scale)
        draw.text((x*scale,y*scale),v,fill=col,anchor=anchor,font=font)
    def line(x,y,u,v,color=edge,w=1):
        draw.line((x*scale,y*scale,u*scale,v*scale),color,width=w*scale)
    def xx(v):return 143+(v-.040)/.016*555
    text(49,22,'种子',18,mu,True);text(415,22,'组内实测标准差（各位置均值）',18,dk,True)
    text(782,22,'低波动组',18,colors[0],True);text(925,22,'高波动组',18,colors[1],True)
    line(0,45,999,45,edge,2)
    for j in range(5):
        val=.04+.004*j;x=xx(val);line(x,53,x,326);text(x,353,f'{val:.3f}',17,mu)
    for i,rec in enumerate(chest):
        y=73+39*i; text(49,y,str(i),18,mu); a,b=[float(rec[k]) for k in ('low_sd','high_sd')]
        line(xx(a),y,xx(b),y,'#9CACB6',3)
        for k,v in enumerate([a,b]):
            x=xx(v);text([782,925][k],y,f'{v:.4f}',19,colors[k],True)
            if k==0:draw.ellipse(((x-8)*scale,(y-8)*scale,(x+8)*scale,(y+8)*scale),fill='white',outline=colors[k],width=3*scale)
            else:draw.polygon([(int(U*scale),int(V*scale)) for U,V in [(x,y-10),(x+10,y),(x,y+10),(x-10,y)]],fill=colors[k])
    im.save(PAPER/'chest_sd.png',dpi=(450,450))
plot_chest()

def math_node(tag,content=None):
    n=O('m:'+tag)
    if content is not None:n.text=content
    return n

def expr(s):
    r=math_node('r');pr=math_node('rPr');pr.append(math_node('nor'));r.append(pr)
    w=el('rPr');w.append(el('rFonts',ascii='Cambria Math',hAnsi='Cambria Math',eastAsia='宋体'));w.append(el('color',val=teal));w.append(el('sz',val=23));r.append(w)
    t=math_node('t',s);t.set(qn('xml:space'),'preserve');r.append(t);return r

def sub(a,b):
    node=math_node('sSub');base=math_node('e');base.append(expr(a));node.append(base);idx=math_node('sub');idx.append(expr(b));node.append(idx);return node

def frac(top,btm):
    node=math_node('f')
    for k,items in [('num',top),('den',btm)]:
        body=math_node(k)
        for item in items:body.append(item)
        node.append(body)
    return node

def formula_one():
    p=para(16,4,7,A.CENTER);p.paragraph_format.line_spacing=1.08
    node=math_node('oMath');node.append(expr('S(x) = '));node.append(frac([expr('1')],[expr('6272')]))
    op=math_node('nary');pr=math_node('naryPr');ch=math_node('chr');ch.set(qn('m:val'),'∑');pr.append(ch);op.append(pr)
    for k,v in [('sub','j = 1'),('sup','6272')]:
        e=math_node(k);e.append(expr(v));op.append(e)
    e=math_node('e');e.append(frac([sub('e','j'),expr('(x) − '),sub('μ','j')],[sub('σ','j'),expr('(B(x)) + 0.0001')]))
    op.append(e);node.append(op);node.append(expr('        (1)'));p._p.append(node)


pages = (PAPER / "manuscript.txt").read_text(encoding="utf-8-sig").strip().split("===")
for num, section in enumerate(pages, 1):
    lines = section.strip().splitlines()
    size, lh = {
        1: (11, 18.8),
        2: (11, 19.0),
        3: (11, 18.6),
        4: (11, 20.2),
        5: (11, 19),
        6: (11.5, 23.1),
        7: (11.3, 21.9),
        8: (11, 19.8),
        9: (11.5, 21.6),
        10: (11, 19.3),
        11: (11, 19.5),
        12: (11, 18.4),
    }[num]
    for j, text in enumerate(lines):
        if num == 1 and j < 3:
            p = para([37, 25, 20][j], 0, [1, 6, 9][j])
            add(p, text, [22, 14, 9.5][j], [ink, teal, gray][j], j == 0, ms, "Arial")
        elif text.startswith("# "):
            p = para(26, 8 if j else 0, 6, style="Heading 1")
            add(p, text[2:], 15.2, ink, True, ms, "Arial")
            p.paragraph_format.page_break_before = j == 0 and num != 1
        elif text.startswith("## "):
            p = para(20.5, 5, 4, style="Heading 2")
            add(p, text[3:], 11.7, teal, True, ms, "Arial")
        elif text.startswith(":"):
            a, b = text[1:].split("|")
            p = para(17.6, 0, 4, A.JUSTIFY)
            add(p, a + "　", 10.4, teal, True, ms)
            add(p, b, 10.6, body)
        elif text.startswith("@"):
            add(para(18, 6, 3), text[1:], 10.2, ink, True, ms)
        elif text.startswith("%"):
            table(text[1:])
        elif text.startswith("~"):
            add(para(14.7, 4, 6, A.JUSTIFY), text[1:], 9.2, gray, False, cn, "Arial")
        elif text.startswith("!"):
            p = para(12, 6, 2, A.CENTER)
            p.paragraph_format.line_spacing = 1.0
            p.add_run().add_picture(str((PAPER if text=="!chest_sd" else B / "figures") / (text[1:] + ".png")), width=Mm(163))
        elif text.startswith("=S(x)"):
            formula_one()
        elif text.startswith("="):
            add(para(21, 4, 8, A.CENTER), text[1:], 11.3, teal, False, cn, "Cambria Math")
        elif text.startswith("["):
            p = para(13.1, 0, 3)
            p.paragraph_format.left_indent = Pt(15)
            p.paragraph_format.first_line_indent = Pt(-15)
            add(p, text, 9.8, body)
        else:
            p = para(lh, 0, 5, A.JUSTIFY)
            p.paragraph_format.first_line_indent = Pt(size * 2)
            # Match subscripted variables to the editable Word equation.
            import re
            for part in re.split('([μe]ⱼ)',text):
                if part.endswith('ⱼ'):
                    add(p,part[0],size,en='Cambria Math');add(p,'j',size,en='Cambria Math').font.subscript=True
                elif part:add(p,part,size)
doc.settings.element.find(qn("w:zoom")).set(qn("w:percent"), "100")
cp = doc.core_properties
cp.title = pages[0].splitlines()[0]
cp.created = cp.modified = datetime.now(timezone.utc).replace(tzinfo=None)
cp.author = "南铂山"
cp.last_modified_by = "南铂山"
cp.comments = ""
cp.subject = "医学图像异常检测的回顾性配对分析"
doc.save(PAPER / "相似参照与医学图像异常排序_南铂山.docx")
