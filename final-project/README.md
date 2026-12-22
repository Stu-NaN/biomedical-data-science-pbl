# 相似参照能否改善医学图像的异常排序？

**南铂山｜人工智能与数据科学：生物医药中的方法与实践｜2026 年课程大作业**

**本次提交**　[论文 Word](paper/问题驱动版/相似参照与医学图像异常排序_南铂山.docx) · [论文 PDF](paper/问题驱动版/相似参照与医学图像异常排序_南铂山.pdf) · [14 页课堂汇报](talk/问题驱动版/医学图像异常排序_问题驱动版.pptx) · [汇报 PDF](talk/问题驱动版/医学图像异常排序_问题驱动版.pdf) · [汇总数据字典](data/README.md) · [计算计划与变更](PLAN.md)

[逐页口语稿](talk/问题驱动版/逐页口语稿_含投影片.docx) · [答辩手册](talk/问题驱动版/答辩手册_研究问题与代码.docx) · [两分钟稿](talk/问题驱动版/两分钟主题介绍.docx) · [胸片复算说明](talk/problem-study/README.md) · [答辩自查单](docs/课程要求与答辩自查_问题驱动版.pdf)

## 先看研究问题

原始重建误差把一部分参照类图排在了异常图前面。借助相似图来估计每个位置通常有多大的波动，能否减少这种错序？本文是对既有输出的配对再分析，不主张提出新网络。第 1 页提出问题，第 2–4 页交代数据和方法，第 5–10 页给出主结果、对照、稳健性检查和事后模拟，第 11 页讨论局限并回答研究问题，第 12 页为参考文献与 AI 使用和核验说明。

从本人双视图异常检测项目保存的七项实验出发，固定已训练模型和图像，只改变估计逐位置标准差的参照集合。清理后 7,261 张图像，七项任务等权的 AUROC 从全库的 **84.79%** 上升到近邻的 **85.91%**。这个比较不能替代与原始评分的比较：在 OCT 上，近邻比全库高 1.06 个百分点，却比原始分数低 0.19 个百分点。

![七项影像任务近邻法与全库法的配对差值](figures/forest.png)

## 复核本次提交

在 `final-project` 根目录运行以下两行。仅需 Python 3.12 标准库，勿加 `-O`。第一行核对归档计数、论文主表、补充表和嵌图等；第二行核对胸片汇总、图表标记、演讲者备注和逐页讲稿。脚本核对引用编号，不代替查阅文献。

```bash
python src/verify_paper_revised.py
python talk/problem-study/verify_study.py
```

### 在副本中重建结果、6 幅图和 Word

从公开汇总量开始，不需要显卡或原图。下列命令会重写结果、图片和 Word。图 1–5 需微软雅黑或 Noto Sans CJK SC 等中文字体；图 6 默认读取 Windows 微软雅黑，也可设置 `PBL_FONT_DIR` 指向 `msyh.ttc` 和 `msyhbd.ttc` 所在目录。PDF 可用 Word 或 LibreOffice 从新生成的 Word 导出。

```bash
python -m pip install -r requirements.txt
python src/analyze.py
python src/figures.py
python src/paper_revised.py
python src/verify_paper_revised.py
```

[论文排版源文](paper/问题驱动版/manuscript.txt)中的叙述针对本次结果，不会因输入变化而自动改写。图表与主要数值可以从汇总重算，不能仅凭这些文件重训历史模型。受控提取所需文件结构和运行方法见[数据说明](data/README.md)与[胸片补算说明](talk/problem-study/README.md)。

| 论文位置 | 输入或输出 | 可以核对什么 |
|---|---|---|
| 表 1–2 | `data/image_audit.csv`、`src/extract.py` 的 `score` | 任务划分、清理、七种评分规则 |
| 表 3、图 1 | `results/dataset_summary.csv`、`figures/forest.png` | 原始、全库、近邻及配对差和条件区间 |
| 图 2、公式 4 | `data/concordance.csv`、`figures/movement.png` | 改善减损失，与双倍排序得分相互核对 |
| 图 3–4 | `results/by_seed.csv`、`figures/controls.png`、`figures/seeds.png` | 随机与单尺度对照、49 组配对差值 |
| 表 4 | `results/summary.json`、`dataset_summary.csv` 的 `loo` 列 | 清理前后、邻居数、任务权重与剔除分析 |
| 图 5 | `data/oct_groups.csv`、`data/oct_replicates.csv`、`figures/oct.png` | OCT 排除交叉分组后的估计和 2,000 次重抽样区间 |
| 图 6、表 5 | `talk/problem-study/chest_checks.csv`、`paper/问题驱动版/chest_sd.png` | 胸片误差波动分层、前 50 张和七次训练的配对差 |
| 附录 | `data/crosscheck.csv` | 同一运行与历史混合基线的差异 |

### 可以手算的例子

`chexpert,0` 这一行的近邻与全库双倍排序得分是 98,786 和 98,050。差值 736 也等于 `changed_up2 − changed_down2 = 1596 − 860`。除以 `2 × 250 × 250` 再乘 100，得 **0.5888 个百分点**。表 3 的 0.81 是七个种子的均值，不是这一行的结果。

### 三个样本，三个不同的比较

| 样本 | 近邻减全库 | 近邻减原始 | 读法 |
|---|---:|---:|---|
| 七任务清理集，7,261 张 | +1.12 | +1.80 | 主结果，任务等权，单位为 AUROC 百分点 |
| OCT 清理集，956 张 | +1.06 | −0.19 | 只比较一种影像，原始分数仍较高 |
| OCT 另排跨集同码后，692 张 | +0.95 | −0.47 | 事后检查；相对原始分数的分组区间跨零 |

旧原始基线的纠错只能在原留存口径（清理前 7,405 张图）核对：近邻减原始从 1.7969 变为 1.7924 个百分点，49 组中无一改变方向，不影响近邻减全库的主比较。附录与 `src/verify_paper_revised.py` 保留这次核对。前 50 张只在 500 张胸片上事后模拟，不是七项任务的主评价指标。

## 复现边界与 AI 使用

这里提供从汇总量到论文结果的独立复算，以及在持有相同受控研究归档时使用的提取代码。公开数据无法恢复病历、个体预测、训练图像、历史模型或查重对象。逐图核查路径及限制见[数据说明](data/README.md)。既有评估集在开发时已被查看；结果是回顾性图像排序比较，不是独立盲测或临床有效性证明。AI 分工与一次基线纠错见论文最后一页。此前课程训练中关于假设、配对、过拟合与分组重抽样的经验用于设计本次分析，没有把不同作业中的分数合并。


## 历史版本存档（非本次提交）

下述 12 页幻灯片、讲稿及原始排版命令只供追溯。`src/verify.py` 和 `src/verify_redesign.py` 用于旧版，不能代替本页上方的新版核验。

### 初版排版

```bash
python src/paper.py
python src/talk.py --ppt-master-root "C:/Users/A/.codex/skills/ppt-master"
soffice --headless --convert-to pdf --outdir paper paper/相似参照与医学图像异常排序.docx
```

`paper/manuscript.txt` 为排版源文，`===` 表示换页，`%` 和 `!` 引入表和图。表中实测值与图表从数据文件读入，正文、说明和讲稿基于本次归档结果撰写，不会随新数据自动改写。`talk/逐页讲稿与答辩.md` 的 12 段口语稿写入演讲者备注。正文约 2,405 个汉字，按约 10 分钟编排，尚未真人计时。语速和公式停顿会影响现场时长。PDF 由 LibreOffice 26.2.4.2 在 Windows 上排版。使用 Word、微软雅黑、宋体、Arial 和 Times New Roman 可接近原版；以 PDF 为固定版面。

### 教师反馈修订

本修订版把异常检测的基本流程、既有网络、本文的后处理评分比较和证据边界分开说明。新增读懂手册、课程要求对照表和答辩备查，不改变结果数据。

- `docs/异常检测与本项目读懂手册.md`
- `docs/课程要求对照与提交自查_科研重设计版.md`
- `talk/逐页讲稿与答辩.md`


### 科研汇报重设计

当时的入口为 `talk/相似参照与异常排序_科研重设计版.pptx`，PDF 同名。12 页均为可编辑 DrawingML 形状。公式、代码、森林图与点图重新绘制，没有使用原始临床影像。教学数字明确标注，实验结果保持不变。旧版课堂汇报保留供回溯。

- [逐页图文口语稿 Word](talk/科研重设计版_逐页口语稿.docx)
- [逐页图文口语稿 PDF](talk/科研重设计版_逐页口语稿.pdf)
- [研究问题与答辩手册 Word](docs/研究问题与答辩读懂手册.docx)
- [研究问题与答辩手册 PDF](docs/研究问题与答辩读懂手册.pdf)
- [验收与协作记录](talk/科研重设计_验收记录.md)

内容组织参考用户指定的 nature-paper2ppt，页面执行使用 ppt-master。Claude 对叙事、统计表述和版式进行了三轮审阅。采纳了等高数字、公式下标、参照类评估图的区分、事后敏感性分析标记和逐任务点估计等修改。没有期刊发表或认可含义。

`talk/scientific-redesign/svg_output/` 是可编辑 SVG 页面源，`notes/total.md` 是纯口语备注源，`render/` 是实际 PPTX 导出 PDF 后的页面图。`src/finalize_pptx.py` 根据字体度量修正单行文本框，避免跨 Office 渲染时自动折行。自定义图表由可编辑形状组成，没有内嵌 Excel 数据表。

需要重排 Word 时，先安装 Node 依赖 `npm install`，再运行 `node src/build_materials.cjs talk/scientific-redesign/materials talk/scientific-redesign/render talk`。该命令会把两份 Word 写到 talk，读懂手册可复制至 docs。重建 PPT 需要已安装的 ppt-master 和 Windows 微软雅黑、Arial、Consolas 字体。仅核对归档结果与图表坐标无需这些排版工具。
