"""Create a 16:9 classroom deck from aggregate metrics and a timed Chinese script."""
from datetime import datetime, timezone
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches as I, Pt
from pptx.enum.shapes import MSO_SHAPE as S, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN as A, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.dml.color import RGBColor
from pptx.oxml.xmlchemy import OxmlElement
import json, csv

B = Path(__file__).resolve().parents[1]
p = Presentation()
p.slide_width = I(13 + 1 / 3)
p.slide_height = I(7.5)
W = p.slide_width / I(1)
ink = "102E43"
deep = "0E2A3B"
sea = "006F70"
pale = "E8F4F1"
mint = "78DDCB"
rust = "AB472C"
dim = "506678"
gray = "C5D4D9"
white = "FFFFFF"
sky = "CEE3EA"
warm = "F7BA92"
C = RGBColor.from_string
ms = "Microsoft YaHei"
num = "Arial"
d = list(csv.DictReader((B / "results/dataset_summary.csv").open(encoding="utf8")))
meta = json.loads((B / "results/summary.json").read_text())
m = meta["macro"]
notes = (B / "talk/逐页讲稿与答辩.md").read_text(encoding="utf-8-sig").split("\n---")[0].split("\n## ")[1:]
assert len(notes) == 12


def box(x, y, w, h, color, typ=S.RECTANGLE):
    q = slide.shapes.add_shape(typ, I(x), I(y), I(w), I(h))
    q.fill.solid()
    q.fill.fore_color.rgb = C(color)
    q.line.fill.background()
    q.shadow.inherit = False
    return q


def ln(x, y, x2, y2, c=gray, th=0.85):
    f = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x), I(y), I(x2), I(y2))
    f.line.color.rgb = C(c)
    f.line.width = Pt(th)
    f.shadow.inherit = False
    return f


def dot(x, y, r, col):
    return box(x - r, y - r, 2 * r, 2 * r, col, S.OVAL)


def t(x, y, w, h, txt, sz=18, col=ink, b=False, align="l", font=ms):
    q = slide.shapes.add_textbox(I(x), I(y), I(w), I(h))
    f = q.text_frame
    f.margin_top = f.margin_bottom = f.margin_left = f.margin_right = 0
    f.word_wrap = False
    f.auto_size = MSO_AUTO_SIZE.NONE
    f.vertical_anchor = MSO_ANCHOR.MIDDLE
    for j, row in enumerate(txt.split("\n")):
        v = f.add_paragraph() if j else f.paragraphs[0]
        v.alignment = {"l": A.LEFT, "c": A.CENTER, "r": A.RIGHT}[align]
        v.space_before = v.space_after = Pt(0)
        v.line_spacing = 1.07
        r = v.add_run()
        r.text = row
        r.font.size = Pt(sz)
        r.font.bold = b
        r.font.name = font
        r.font.color.rgb = C(col)
        pr = r._r.get_or_add_rPr()
        e = OxmlElement("a:ea")
        e.set("typeface", ms)
        pr.append(e)
        pr.set("lang", "zh-CN")
    return q


def pic(name, x, y, w):
    q = slide.shapes.add_picture(str(B / "figures" / (name + ".png")), I(x), I(y), width=I(w))
    q.name = name
    return q


def start(k, sect, title="", src="", dark=False):
    global slide
    slide = p.slides.add_slide(p.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = C(deep if dark else white)
    slide.notes_slide.notes_text_frame.text = notes[k - 1].strip()
    col = mint if dark else sea
    fg = white if dark else ink
    t(0.68, 0.31, 9, 0.3, sect, 13, col, True)
    t(11.5, 0.31, 1.14, 0.3, f"{k:02}   /   12", 12, sky if dark else dim, True, "r", num)
    if title:
        t(0.66, 0.78, 12, 0.66, title, 29, fg, True)
    if src:
        ln(0.68, 6.92, 12.65, 6.92, "365567" if dark else gray)
        t(0.69, 7, 11.95, 0.29, src, 10.5, sky if dark else dim)


def feature(x, y, w, v, title, sub="", col=sea):
    t(x, y, w, 0.75, v, 39, col, True, "l", num)
    t(x, y + 0.87, w, 0.39, title, 17, ink, True)
    if sub:
        t(x, y + 1.38, w, 0.71, sub, 14.4, dim)


start(1, "人工智能与数据科学：生物医药中的方法与实践", dark=True)
t(0.67, 1.58, 7.4, 1.87, "相似参照能否改善\n医学图像的异常排序？", 38, white, True)
t(0.69, 3.9, 7.28, 0.7, "七项影像任务中重建误差尺度的配对再分析", 18, sky)
ln(0.7, 5.58, 6.88, 5.58, "426277")
t(0.7, 5.82, 6, 0.6, "南铂山    /    2026 年 12 月", 16, mint, True)
t(8.04, 1.03, 4.64, 0.4, "近邻相对全库的 AUROC 增幅", 15, white, True)
for i, (n, row) in enumerate(zip(["胸片 A", "胸片 B", "胸部 CT", "皮肤镜", "脑 MRI", "眼底照相", "视网膜 OCT"], d)):
    y = 1.98 + i * 0.59
    v = float(row["delta"])
    t(7.65, y - 0.2, 1.61, 0.4, n, 12.5, sky, False, "r")
    ln(9.56, y, 9.56 + v * 0.77, y, mint, 2.4)
    dot(9.56 + v * 0.77, y, 0.066, mint)
    t(11.84, y - 0.2, 0.75, 0.4, f"{v:+.2f}", 13.7, white, True, "r", num)
ln(9.56, 1.7, 9.56, 5.83, "7C9BAC")
t(8.1, 6.02, 4.48, 0.33, "单位：百分点  ·  每行平均七次训练", 12.3, sky, False, "r")
start(
    2, "数据与查重", "7,405 张评估图，清理后保留 7,261 张", "数据见论文表 1、data/image_audit.csv。图像数不等于患者数；重复标记有交集，按记录去重。"
)
feature(0.7, 1.88, 4.1, "7,261", "张图像进入配对比较", "2,365 张参照图\n4,896 张异常图")
ln(0.7, 4.21, 4.68, 4.21)
t(0.7, 4.49, 4.2, 0.41, "剔除 144 条记录", 19, rust, True)
t(0.7, 5.06, 4.2, 1.21, "跨训练集与评估集的重复\n评估集内的多余副本\n同图不同标签的整组记录", 15.7, dim)
for x, w, label in [(5.22, 2.52, "影像任务"), (8.18, 2.4, "任务名称"), (11.17, 1.37, "保留图数")]:
    t(x, 1.83, w, 0.47, label, 14, sea, True, "r" if x > 11 else "l")
for i, (l, n, row) in enumerate(
    zip(
        ["胸片 · 肺炎", "胸片 · 异常", "胸部 CT", "皮肤镜", "脑 MRI", "眼底照相", "视网膜 OCT"],
        ["ZhangLab", "CheXpert", "SARS-CoV-2 CT", "ISIC 2018", "Br35H", "APTOS 2019", "OCT2017"],
        d,
    )
):
    y = 2.36 + i * 0.57
    ln(5.23, y, 12.56, y)
    t(5.23, y, 2.72, 0.54, l, 15)
    t(8.18, y, 2.92, 0.54, n, 15, ink, False, "l", num)
    t(11.16, y, 1.38, 0.54, format(int(row["clean_n"]), ","), 16, ink, True, "r", num)
start(3, "研究设计", "固定误差图，只换衡量波动的分母", "双视图模型基于 Tang 等，IEEE TMI 2025。重建误差为特征余弦距离；图示为评分流程，不含原始影像。")
t(0.72, 1.93, 4.4, 0.42, "同一张输入图，两种视角", 17.8, ink, True)
for k in range(2):
    x = 0.74 + k * 1.88
    y = 2.72
    for j in range(6):
        for i in range(6):
            box(
                x + i * 0.217,
                y + j * 0.217,
                0.193,
                0.193,
                "8ABBB9" if (j, i) == ((1, 3) if k == 0 else (4, 2)) else "D9E9ED",
            )
    t(x - 0.13, 4.15, 1.5, 0.42, ["原图", "转 180°"][k], 15, dim, False, "c")
t(0.73, 4.93, 4.4, 0.82, "两张 56 × 56 的误差图\n每个位置都要单独打分", 16.2, dim)
ln(4.89, 1.9, 4.89, 5.93)
t(5.35, 2.03, 7.02, 0.51, "该位置的误差  −  512 张参照的平均误差", 21, ink, True, "c")
ln(5.5, 2.89, 12.2, 2.89, ink, 1.8)
t(5.35, 3.12, 7, 0.58, "该位置的标准差  +  0.0001", 23, sea, True, "c")
for j, (n, what) in enumerate([("全库 G", "每张图使用全部 512 张参照"), ("近邻 R32", "每张图只用最相似的 32 张参照")]):
    y = 4.24 + j * 0.69
    t(5.56, y, 1.63, 0.48, n, 17, sea if j else dim, True)
    t(7.29, y, 5.07, 0.48, what, 16.2, ink)
t(5.56, 5.81, 6.9, 0.49, "最后对所有位置和两个视图取平均。", 17, ink, True)
start(
    4,
    "方法与代码",
    "怎么找到最像这张图的 32 张参照？",
    "src/extract.py  ·  单次查询的等价写法。q 是单位查询向量，bank 和 maps 分别是 512 张参照的向量和误差图。",
    True,
)
t(0.71, 1.77, 11.98, 0.43, "冻结 ResNet-50，提取 2,048 维单位向量。评分函数不接收评估标签。", 17.7, sky)
for j, (code, desc) in enumerate(
    [
        ("idx = np.argsort(-(q @ bank.T))", "按余弦相似度从高到低排列"),
        ("nn = maps[idx[:32]]", "只取前 32 张训练参照"),
        ("sd = nn.std(axis=0) + 1e-4", "跨图像求标准差，保留空间位置"),
        ("score = ((x_map - mu) / sd).mean()", "减去全库均值，缩放后取平均"),
    ]
):
    y = 2.6 + j * 0.92
    ln(0.7, y, 12.59, y, "36586A", 1)
    t(0.71, y, 0.63, 0.9, "0" + str(j + 1), 13.5, sky, True, "l", num)
    t(1.41, y, 6.96, 0.9, code, 19.2, mint if j in (1, 2) else white, False, "l", "Consolas")
    t(8.56, y, 4.2, 0.9, desc, 15.8, white)
start(
    5,
    "评价指标    /    CheXpert · 种子 0",
    "一起算一次：异常胸片排在前面吗？",
    "实测记录：data/concordance.csv，chexpert,0。改变方向的分数以半分为单位存储，此处已换算为等效对数。",
)
t(0.72, 1.96, 5.31, 0.55, "250 张异常胸片  ×  250 张参照胸片", 18.3, ink, True)
t(0.7, 2.66, 5.55, 1.04, "62,500", 60, sea, True, "l", num)
t(0.75, 3.83, 5.55, 0.53, "个跨类图像对", 20, ink, True)
t(0.75, 4.76, 5.34, 1.0, "异常分数高，得 1 分；平手得半分。\n所有对的平均分就是 AUROC。", 16.8, dim)
ln(6.19, 1.98, 6.19, 6.22)
t(6.78, 1.98, 5.55, 0.51, "换成近邻评分以后", 18.5, ink, True)
for j, (label, val, col) in enumerate(
    [("改善", "+798", sea), ("损失", "−430", rust), ("净改善", "+368", ink)]
):
    y = 2.8 + j * 0.73
    t(6.79, y, 1.9, 0.55, label, 17, col, True)
    t(9.7, y, 2.72, 0.55, val, 25, col, True, "r", num)
ln(6.8, 4.16, 12.39, 4.16)
t(6.76, 5.15, 6.06, 0.61, "368 ÷ 62,500 = 0.5888%", 23, sea, True, "l", num)
t(6.79, 5.93, 5.71, 0.42, "从 78.4400% 到 79.0288%", 15.5, dim)
start(6, "主要结果", "七项任务的平均增幅均为正，眼底照相最大", "论文图 1  ·  点为七次运行平均值，横线为固定模型下的图像级配对 95% 区间，未校正多重比较。")
pic("forest", 0.5, 2.03, 9.13)
feature(9.99, 2.07, 2.8, f"+{m['delta']:.2f}", "个百分点", "等权平均 AUROC")
t(10, 4.55, 2.72, 0.91, "84.79%\n→ 85.91%", 23, sea, True)
t(10, 5.75, 2.94, 0.57, "任务中位数 +0.81", 14.4, dim)
start(7, "对照实验", "随机抽 32 张，平均表现不及相似参照", "论文图 3  ·  每格为近邻法减相应对照的 AUROC（百分点）。棕色代表近邻法更低。")
pic("controls", 0.46, 1.9, 9.05)
t(9.84, 1.99, 2.9, 0.38, "对随机 32 张", 16, dim, True)
t(9.81, 2.4, 2.95, 0.78, f"+{m['vs_random']:.2f}", 36, sea, True, "l", num)
t(9.84, 3.24, 2.99, 0.46, "参照数量相同", 15.3, ink)
ln(9.85, 3.99, 12.59, 3.99)
t(9.84, 4.32, 3.08, 0.38, "对每视图单尺度", 16, dim, True)
t(9.81, 4.78, 2.95, 0.78, f"+{m['vs_scalar']:.2f}", 36, sea, True, "l", num)
t(9.84, 5.65, 3.04, 0.46, "参照图像相同", 15.3, ink)
t(0.7, 6.05, 8.9, 0.45, "OCT 是例外：近邻法不及单尺度，也不及原始分数。", 16.1, rust, True)
start(8, "可靠性检查", "去掉增幅最大的任务，还剩多少？", "论文图 4、表 4  ·  同一批图像被反复使用。49 组训练差值仅描述稳定性，不等于 49 个独立队列。")
pic("seeds", 0.47, 1.94, 8.98)
t(0.73, 6.03, 8.84, 0.45, "47 / 49 组差值为正，两个负值都来自 OCT。", 17, ink, True)
for j, (label, v) in enumerate(
    [
        ("剔除眼底照相", meta["loo"][0]),
        ("再剔除 OCT", meta["excluding_overlapping_tasks"]),
        ("七项均改用 K=16", meta["d16"]),
    ]
):
    y = 1.96 + 1.5 * j
    t(9.79, y, 3.05, 0.4, label, 16.2, dim, True)
    t(9.77, y + 0.41, 2.36, 0.76, f"{v:+.2f}", 34, sea, True, "l", num)
t(9.8, 6.28, 2.9, 0.3, "单位：百分点", 12, dim)
start(
    9,
    "反例    /    视网膜 OCT",
    "超过全库标准化，却没超过原始分数",
    "论文表 3  ·  OCT2017 清理集，956 张评估图。差值从未舍入结果计算，每种评分均来自同次运行。",
)
t(0.72, 1.71, 5.05, 0.39, "AUROC（%）", 14.5, dim, True)
for j, yy in enumerate([90.5, 91, 91.5, 92]):
    y = 5.48 - (yy - 90.5) * 1.78
    t(0.51, y - 0.2, 0.7, 0.4, f"{yy:.1f}", 13, dim, False, "r", num)
    ln(1.44, y, 8.54, y, "DEE6EB")
pts = []
for j, (key, name, c) in enumerate(
    [("raw", "原始分数", ink), ("global", "全库标准化", rust), ("near32", "近邻标准化", sea)]
):
    v = float(d[-1][key])
    x = 2.23 + 2.78 * j
    y = 5.48 - (v - 90.5) * 1.78
    if pts:
        ln(*pts[-1], x, y, c, 2.8)
    pts.append((x, y))
    dot(x, y, 0.115, c)
    t(x - 1.05, y - 0.73, 2.1, 0.52, f"{v:.2f}", 23.5, c, True, "c", num)
    t(x - 1.24, 5.75, 2.48, 0.46, name, 16.8, ink, True, "c")
ln(9.19, 2.05, 9.19, 6.02)
t(9.7, 2.13, 3.12, 0.46, "近邻 − 全库", 17, dim, True)
t(9.66, 2.59, 3.1, 0.82, "+1.06", 39, sea, True, "l", num)
t(9.7, 4.08, 3.16, 0.46, "近邻 − 原始", 17, dim, True)
t(9.66, 4.57, 3.1, 0.82, "−0.19", 39, rust, True, "l", num)
t(9.72, 5.75, 2.96, 0.4, "单位：百分点", 13.5, dim)
start(
    10,
    "分组核查    /    视网膜 OCT",
    "像素不重复，仍可能来自同一组切片",
    "论文图 5  ·  文件名中段为分组代理，不等于已核实患者身份。每次按整组有放回抽样，区间取 2.5% 与 97.5% 分位。",
)
for j, (v, info) in enumerate(
    [("956 张", "像素查重后"), ("−264 张", "与训练侧同码"), ("692 张", "保留 408 组"), ("2,000 次", "按组重抽样")]
):
    x = 0.68 + 3.11 * j
    t(x, 1.79, 2.74, 0.64, v, 26, rust if j == 1 else sea, True, "c")
    t(x, 2.54, 2.74, 0.43, info, 15.5, dim, False, "c")
    if j < 3:
        t(x + 2.76, 1.92, 0.45, 0.5, "→", 19, gray, True, "c")
ln(0.68, 3.24, 12.62, 3.24)
pic("oct", 0.76, 3.51, 8.98)
t(10, 3.84, 2.77, 0.96, "对原始分数的\n区间跨过零", 19, rust, True)
t(10, 5.02, 2.98, 0.99, "不能确定谁更好，\n也不能认定等效。", 15.6, dim)
start(
    11,
    "AI 协作与复核",
    "同一个种子编号，未必来自同一次训练",
    "核查入口：data/crosscheck.csv、src/extract.py 和 src/analyze.py。论文附录说明 AI 分工与修正。",
)
t(0.74, 1.93, 4.08, 0.49, "旧基线与本轮记录不一致", 17, ink, True)
t(0.69, 2.53, 4.19, 1.09, "12 / 49", 52, rust, True, "l", num)
t(0.75, 3.94, 4.11, 0.88, "旧基线平均了重复训练，\n近邻评分只取其中一次。", 16, dim)
t(0.74, 5.13, 4.51, 0.79, "最大差距 0.517 个百分点", 17.1, ink, True)
ln(5.15, 1.94, 5.15, 6.13)
for j, (a, b) in enumerate(
    [
        ("AI 辅助", "Codex 编写复算脚本、绘图和整理草稿；\n参考此前 Claude 课程讨论中的验证思路。"),
        ("修正配对", "原始、全库与近邻分数全部取自同次运行，\n不再沿用旧表中混合的原始基线。"),
        ("交叉核对", "逐对计分与 AUROC 库函数独立核对，\n再检查改善量减损失量是否等于净变化。"),
    ]
):
    y = 1.8 + j * 1.54
    t(5.73, y, 6.87, 0.43, a, 17.5, sea, True)
    t(5.73, y + 0.49, 7.05, 0.79, b, 15.5, ink)
start(12, "结论    /    下一轮实验", dark=True)
t(0.7, 1.34, 11.94, 1.52, "七项任务平均，近邻优于全库。\n原始分数仍然要保留。", 35, white, True)
t(0.75, 3.48, 11.8, 0.72, "七项任务平均提高 1.12 个百分点，但 OCT 没有超过原始分数。", 20, mint, True)
ln(0.72, 4.7, 12.53, 4.7, "416074")
t(0.74, 5.01, 11.99, 0.86, "下一步先按患者划分，冻结评分规则，再换一个中心验证：\n同样的审核名额，能否让更多异常图排在前面？", 18, sky)
t(0.75, 6.54, 10.6, 0.42, "南铂山     /     七项既有影像任务的回顾性分析", 13.2, sky)
t(10.86, 6.41, 1.64, 0.57, "谢谢", 20, mint, True, "r")
for i, sl in enumerate(p.slides):
    for q in sl.shapes:
        assert (
            q.left >= 0
            and q.top >= 0
            and q.left + q.width < p.slide_width + I(0.005)
            and q.top + q.height < p.slide_height + I(0.005)
        ), (i, q.name)
cp = p.core_properties
cp.created = cp.modified = datetime.now(timezone.utc).replace(tzinfo=None)
cp.author = "南铂山"
cp.last_modified_by = "南铂山"
cp.title = "相似参照能否改善医学图像的异常排序？"
cp.comments = ""
cp.subject = "课程大作业课堂汇报"
p.save(B / "talk/相似参照与异常排序_课堂汇报.pptx")
