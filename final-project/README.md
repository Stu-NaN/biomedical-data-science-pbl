# 相似参照能否改善医学图像的异常排序？

**课堂汇报请用 14 页问题驱动版**　[可编辑 PPT](talk/问题驱动版/医学图像异常排序_问题驱动版.pptx) · [PDF](talk/问题驱动版/医学图像异常排序_问题驱动版.pdf) · [逐页口语稿](talk/问题驱动版/逐页口语稿_含投影片.docx) · [答辩手册](talk/问题驱动版/答辩手册_研究问题与代码.docx) · [两分钟稿](talk/问题驱动版/两分钟主题介绍.docx) · [事后胸片分析及复算说明](talk/problem-study/README.md)

本次课堂修订保留原论文与七任务主结果。新增的波动分组和前 50 张模拟仅用于说明研究动机及固定名额下的表现，限于 CheXpert 回顾性样本。下文 12 页材料为前版存档。

**南铂山｜人工智能与数据科学：生物医药中的方法与实践｜2026 年课程大作业**

[论文 PDF](paper/相似参照与医学图像异常排序.pdf) · [论文 Word](paper/相似参照与医学图像异常排序.docx) · [课堂汇报 PPTX](talk/相似参照与异常排序_科研重设计版.pptx) · [课堂汇报 PDF](talk/相似参照与异常排序_科研重设计版.pdf) · [逐页讲稿与答辩 Markdown](talk/逐页讲稿与答辩.md) · [逐页讲稿与答辩 Word](talk/科研重设计版_逐页口语稿.docx) · [读懂手册](docs/研究问题与答辩读懂手册.docx) · [数据来源与字典](data/README.md) · [分析计划与变更](PLAN.md)

从本人双视图异常检测项目保存的七项实验出发，固定已训练模型和图像，只改变估计逐位置标准差的参照集合。清理后 7,261 张图像，七项任务等权的 AUROC 从全库的 **84.79%** 上升到近邻的 **85.91%**。这个比较不能替代与原始评分的比较：在 OCT 上，近邻比全库高 1.06 个百分点，却比原始分数低 0.19 个百分点。

![七项影像任务近邻法与全库法的配对差值](figures/forest.png)

## 复现主要结果和图表

以下命令从本目录运行。公开阶段不需要显卡、原图或既有研究项目。建议先在副本中复现；重跑会写入 `results/` 和 `figures/`。不要使用 `python -O`，关键核验使用了断言。

```bash
python -m pip install -r requirements.txt
python src/analyze.py
python src/figures.py
python src/verify.py
python src/verify_redesign.py
```

作图需安装微软雅黑或 Noto Sans CJK SC 等中文字体。统计与绘图实测 Python 3.12.13、NumPy 2.5.5、pandas 3.1.2、Matplotlib 3.11.2；Office 文件生成实测 python-docx 1.2.0、python-pptx 1.0.2。`verify.py` 仅需标准库，核对归档结果、Word 主表与每页 PPT 备注。不同平台的小数尾位、字体和二进制元数据可能不同，比较数值而非生成文件的字节。

| 论文位置 | 输入或输出 | 可以核对什么 |
|---|---|---|
| 表 1–2 | `data/image_audit.csv`、`src/extract.py` 的 `score` | 任务划分、清理、七种评分规则 |
| 表 3、图 1 | `results/dataset_summary.csv`、`figures/forest.png` | 原始、全库、近邻及配对差和条件区间 |
| 图 2、公式 4 | `data/concordance.csv`、`figures/movement.png` | 改善减损失，与双倍排序得分相互核对 |
| 图 3–4 | `results/by_seed.csv`、`figures/controls.png`、`figures/seeds.png` | 随机与单尺度对照、49 组配对差值 |
| 表 4 | `results/summary.json`、`dataset_summary.csv` 的 `loo` 列 | 清理前后、邻居数、任务权重与剔除分析 |
| 图 5 | `data/oct_groups.csv`、`data/oct_replicates.csv`、`figures/oct.png` | OCT 排除交叉分组后的估计和 2,000 次重抽样区间 |
| 附录 | `data/crosscheck.csv` | 同一运行与历史混合基线的差异 |

### 可以手算的例子

`chexpert,0` 这一行的近邻与全库双倍排序得分是 98,786 和 98,050。差值 736 也等于 `changed_up2 − changed_down2 = 1596 − 860`。除以 `2 × 250 × 250` 再乘 100，得 **0.5888 个百分点**。表 3 的 0.81 是七个种子的均值，不是这一行的结果。

### 重新排版（可选）

```bash
python src/paper.py
python src/talk.py --ppt-master-root "C:/Users/A/.codex/skills/ppt-master"
soffice --headless --convert-to pdf --outdir paper paper/相似参照与医学图像异常排序.docx
```

`paper/manuscript.txt` 为排版源文，`===` 表示换页，`%` 和 `!` 引入表和图。表中实测值与图表从数据文件读入，正文、说明和讲稿基于本次归档结果撰写，不会随新数据自动改写。`talk/逐页讲稿与答辩.md` 的 12 段口语稿写入演讲者备注。正文约 2,405 个汉字，按约 10 分钟编排，尚未真人计时。语速和公式停顿会影响现场时长。PDF 由 LibreOffice 26.2.4.2 在 Windows 上排版。使用 Word、微软雅黑、宋体、Arial 和 Times New Roman 可接近原版；以 PDF 为固定版面。

## 复现边界与 AI 使用

这里提供从汇总量到论文结果的独立复算，以及在持有相同受控研究归档时使用的提取代码。公开数据无法恢复病历、个体预测、训练图像、历史模型或查重对象。逐图核查路径及限制见[数据说明](data/README.md)。既有评估集在开发时已被查看；结果是回顾性图像排序比较，不是独立盲测或临床有效性证明。AI 分工与一次基线纠错见论文最后一页。此前课程训练中关于假设、配对、过拟合与分组重抽样的经验用于设计本次分析，没有把不同作业中的分数合并。


## 教师反馈修订

本修订版把异常检测的基本流程、既有网络、本文的后处理评分比较和证据边界分开说明。新增读懂手册、课程要求对照表和答辩备查，不改变结果数据。

- `docs/异常检测与本项目读懂手册.md`
- `docs/课程要求对照与提交自查_科研重设计版.md`
- `talk/逐页讲稿与答辩.md`


## 科研汇报重设计

新版入口为 `talk/相似参照与异常排序_科研重设计版.pptx`，PDF 同名。12 页均为可编辑 DrawingML 形状。公式、代码、森林图与点图重新绘制，没有使用原始临床影像。教学数字明确标注，实验结果保持不变。旧版课堂汇报保留供回溯。

- [逐页图文口语稿 Word](talk/科研重设计版_逐页口语稿.docx)
- [逐页图文口语稿 PDF](talk/科研重设计版_逐页口语稿.pdf)
- [研究问题与答辩手册 Word](docs/研究问题与答辩读懂手册.docx)
- [研究问题与答辩手册 PDF](docs/研究问题与答辩读懂手册.pdf)
- [验收与协作记录](talk/科研重设计_验收记录.md)

内容组织参考用户指定的 nature-paper2ppt，页面执行使用 ppt-master。Claude 对叙事、统计表述和版式进行了三轮审阅。采纳了等高数字、公式下标、参照类评估图的区分、事后敏感性分析标记和逐任务点估计等修改。没有期刊发表或认可含义。

`talk/scientific-redesign/svg_output/` 是可编辑 SVG 页面源，`notes/total.md` 是纯口语备注源，`render/` 是实际 PPTX 导出 PDF 后的页面图。`src/finalize_pptx.py` 根据字体度量修正单行文本框，避免跨 Office 渲染时自动折行。自定义图表由可编辑形状组成，没有内嵌 Excel 数据表。

需要重排 Word 时，先安装 Node 依赖 `npm install`，再运行 `node src/build_materials.cjs talk/scientific-redesign/materials talk/scientific-redesign/render talk`。该命令会把两份 Word 写到 talk，读懂手册可复制至 docs。重建 PPT 需要已安装的 ppt-master 和 Windows 微软雅黑、Arial、Consolas 字体。仅核对归档结果与图表坐标无需这些排版工具。
