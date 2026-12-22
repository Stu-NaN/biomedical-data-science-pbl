<!-- ppt-master-schema: design-spec/v1 -->
# problem-study - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | problem-study |
| Canvas Format | PPT 16:9 (1280×720) |
| Page Count | 14 |
| Target Audience | 初学异常检测的本科课堂与任课老师 |
| Communication Intent | 讲清问题、方法、代码与证据边界 |
| Desired Audience Outcome | 能复述改了哪个分母及结果支持什么 |
| Core Message / Ask / Action | 相似参照比全库平均高1.12个百分点，OCT仍低于原始分数 |
| Delivery Context | 中文投屏10 分钟内 |
| Artifact Afterlife | 可编辑PPT与口语稿 |
| Reading Mode | presentation |
| Content Strategy | 按用户要求重构表达，主结果不变，胸片补充分析单列，示意数字明确标注 |
| Design Style | editorial / instructional |
| Created Date | 2026-12-22 |

## II. Canvas Specification

| Property | Value |
| --- | --- |
| Format | PPT 16:9 |
| Dimensions | 1280×720 |
| viewBox | `0 0 1280 720` |
| Margins | 56px |
| Content Area | x56–1224 y168–632 |

## III. Visual Theme

### Theme Style

- **Mode**: instructional
- **Visual style**: editorial
- **Theme**: 克制的科研证据图版
- **Tone**: 准确、可解释、自然

### Color Scheme

| Role | HEX | Purpose |
| --- | --- | --- |
| Background | #FCFCFA | 全篇画布 |
| Primary | #202A34 | 主文字 |
| Accent | #008C82 | 近邻与主结果 |
| Body text | #202A34 | 正文 |

## IV. Typography System

### Font Plan

| Role | Chinese | English | Fallback tail |
| --- | --- | --- | --- |
| Title | Microsoft YaHei | Arial | sans-serif |
| Body | Microsoft YaHei | Arial | sans-serif |
| Emphasis | Microsoft YaHei | Arial | serif |
| Code | Microsoft YaHei | Consolas | monospace |

### Font Size Hierarchy

| Purpose | Size |
| --- | --- |
| Body | 24 |
| Page title | 36 |
| Subtitle | 28 |
| Annotation | 18 |
| Footnote | 18 |
| Code | 24 |

## V. Layout Principles

### Page Structure

- **Header area**: y40–135
- **Content area**: y150–625
- **Footer area**: y645–690

### Spacing Specification

| Element | Current Project |
| --- | --- |
| Safe margin | 56px |
| Content block gap | 24px |
| Icon-text gap | none |

## VI. Icon Usage Specification

No icons. Original editable diagrams and evidence plots.

## VII. Visualization Reference List

| Page | Template | Path | Summary-quote | Usage |
| --- | --- | --- | --- | --- |
| P02 | no-template-match | no-template-match | 胸片排反比例 | 0–100% 条形图 |
| P07 | no-template-match | no-template-match | 波动分组 | 0–0.06 条形图 |
| P09 | no-template-match | no-template-match | delta与lo/hi | 森林图，x0–4 |
| P10 | no-template-match | no-template-match | 七种宏平均AUROC | 水平点图，x83.5–86.5 |
| P12 | no-template-match | no-template-match | OCT原始、全库、近邻 | 水平点图，x90–93 |

## VIII. Image Resource List

| Filename | Dimensions | Ratio | Purpose | Type | Layout pattern | Acquire Via | Status | Reference | text_policy | page_role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

全部可视元素用原生SVG绘制，不使用外部图片。公式text-only。

## IX. Content Outline

### Part 1: 从问题到证据

#### Slide 01 - 重建误差大，就该排在前面吗？

- **Audience move**: 今天的问题从 500 张胸片开始
- **Layout**: 复核名额示意
- **Title**: 重建误差大，就该排在前面吗？
- **Core message**: 先问问题，停两秒。50 是事后模拟的名额，主指标仍是整批图的排序。
- **Content**: 如果手里有五百张胸片，只能先看五十张，大家会怎么选？最直接的办法是让模型给每张图打个分，挑分数最高的五十张。可这个分数有个问题。它最初量到的是模型重建图像特征时出了多大的错。模型觉得难，和片子真的有异常，是一回事吗？我用自己之前做的双视图异常检测项目，回头查了这件事。
- **Cover impact**: 500张胸片中先看50张，引出问题。

#### Slide 02 - 为什么要改评分？原始误差会把部分胸片排反

- **Audience move**: 原始误差确实会把图排反
- **Layout**: 实测排反比例
- **Title**: 为什么要改评分？原始误差会把部分胸片排反
- **Core message**: 指向两条色带。排反是观察结果，排反的原因仍是猜想。
- **Content**: 先看一次真实结果。这批胸片里有二百五十张标为异常，另外二百五十张属于参照类。我们把两类各拿一张，一共能配出六万两千五百对。按原始误差排，有一万四千六百九十七对，反而是参照类那张分数更高。按整个参照库的波动调整后，还是有一万三千多对排反了。这说明排序确实有问题。至于原因，我有一个猜想。同一个位置，有的图本来就比较难重建。用一套固定的权重评价所有图，会不会忽略了这种差别？

#### Slide 03 - 两处误差都比平均值高 10，应该给一样的分吗？

- **Audience move**: 两格都多出 10，该怎么打分
- **Layout**: 两位置教学算例
- **Title**: 两处误差都比平均值高 10，应该给一样的分吗？
- **Core message**: 这里是教学数字。标准差描述波动，不是平均误差。
- **Content**: 我们一起算两道除法。假设误差图上有两个格子，都比各自的平均值多十。看左边，全库里两个格子的标准差都是十，除完都得一。再看右边，如果只看外观相似的图，第一格平时很稳定，标准差只有二，多十就相当于五个标准差。第二格平时就波动很大，十除以二十只得零点五。这样，同样的偏差，在更稳定的地方就更有分量。当然，参照少了，标准差也可能算得不准。这道算术题只能解释思路。

#### Slide 04 - 重建模型算误差，ResNet-50 找相似图

- **Audience move**: 两条支路分别做了什么
- **Layout**: 双支路架构
- **Title**: 重建模型算误差，ResNet-50 找相似图
- **Core message**: 上面算误差，下面选参照。全库法跳过检索。这次直接读取已有输出。
- **Content**: 看这张图，先走上面这条线。已有模型看原图，也看旋转一百八十度的图，比较原来的特征和重建出来的特征。每个视图得到一张五十六乘五十六的误差表。下面这条线只干一件事，找相似图。我们用已有的 ResNet 五十，把每张图变成两千零四十八个数。把这组数想成一个箭头，方向越接近，余弦相似度就越高。然后从同一任务的五百一十二张训练参照里挑出最像的三十二张，取出它们的误差表。

#### Slide 05 - 同一张误差图，换一把衡量波动的尺子

- **Audience move**: 读公式时只看发生变化的地方
- **Layout**: 并列公式
- **Title**: 同一张误差图，换一把衡量波动的尺子
- **Core message**: 分母加 0.0001 防止除零。分子一直减全库均值，不能说整套基准都换了。
- **Content**: 这两个分式，先看上面，完全一样。字母 e 是待评图这一格的误差。希腊字母缪，是五百一十二张参照在这一格的平均误差。相减就知道这一格比平时高多少。下面的西格玛是标准差。左边用五百一十二张算，右边只用最相似的三十二张算。除以一个小数，偏差会被放大。最后，把两个视图六千二百七十二个格子的结果取平均。这一步保留正负号，所以低于平均的地方也会把总分拉低。

#### Slide 06 - 第 3 行决定权重：跨 32 张相似图，逐格求标准差

- **Audience move**: 用四行代码解释评分
- **Layout**: 代码与逐行解释
- **Title**: 第 3 行决定权重：跨 32 张相似图，逐格求标准差
- **Core message**: np 是 NumPy 的简称。nn 是取出的近邻误差图。先讲穿针，再指出 std(axis=0)。
- **Content**: 第一行，两个向量都已经调到单位长度，所以这里相乘求和，就能算出余弦相似度。加负号，是为了让排序函数把最相似的放在最前面。取前三十二个编号，第二行就能按编号拿到三十二张图的误差表。第三行的轴零是什么意思？想象把这三十二张表摞起来，拿一根针从同一个格子穿过去。针碰到的三十二个数，就用来算这个格子的标准差。第四行，减平均、除标准差、再取平均，就得到这张图的异常分数。评估标签不参与这四行计算。

#### Slide 07 - 近邻说某处波动大，实际也更大吗？

- **Audience move**: 近邻估计的波动能对上实测吗
- **Layout**: 实测标准差对照
- **Title**: 近邻说某处波动大，实际也更大吗？
- **Core message**: 这是新增的事后描述。每格重新分组，每组 125 张。它没有比较两种标准差估计的绝对精度。
- **Content**: 到这里大家可能会问，凭什么说近邻知道哪个地方容易波动？我补做了一次检查，只用那二百五十张参照类评估图。固定一个格子，先用各自的近邻估计波动，按估计值从小到大分成两半。然后再看这两组胸片自己在这个格子上，误差到底有多分散。所有格子都这样算，最后取平均。预估波动小的那一半，实际标准差约为零点零四三，大的那一半约为零点零五二。方向对得上，但这还不能告诉我们差异是怎么来的，也不能代替排序检验。

#### Slide 08 - 如何判断异常图排得更靠前？看每一对谁得分高

- **Audience move**: 把排反的图像对换算成 AUROC
- **Layout**: 分数定义与配对演算
- **Title**: 如何判断异常图排得更靠前？看每一对谁得分高
- **Core message**: 本例三种评分均无平手。368 不是多检出的人数。接下来从一次训练扩展到全部任务。
- **Content**: 现在回到开场的胸片。我们用一个叫 AUROC 的指标看整批图的排序。异常图排在前面，得一分。两张打平，得半分。排反了，得零分。把所有配对的得分平均，就是这个指标。刚才那次训练，全库法排反了一万三千四百七十五对。换成近邻后，有七百九十八对变好，也有四百三十对变差。两边相减，净多排对三百六十八对。除以全部六万两千五百对，提升约零点五九个百分点。这里数的是配对，同一张图会出现很多次。

#### Slide 09 - 七项任务中，近邻法的平均 AUROC 比全库法高 1.12 个百分点

- **Audience move**: 七项任务的主结果
- **Layout**: 主结果森林图
- **Title**: 七项任务中，近邻法的平均 AUROC 比全库法高 1.12 个百分点
- **Core message**: 横线是在模型固定时的图像级条件区间。七次训练重复使用同一批评估图。
- **Content**: 我还想知道，换一种影像，结果会不会反过来。整个项目有七项任务，包含胸片、皮肤镜和眼底照相等。排除像素重复、与训练重合和标签冲突的记录后，保留了七千二百六十一张评估图。每项先平均七次训练，再给七项任务相同的权重。看左边的点，零的右边表示近邻更好。七个点都在右边，但改善幅度不同。整体从百分之八十四点七九升到百分之八十五点九一，相差一点一二个百分点。

#### Slide 10 - 提高来自参照更少，还是选得更相似？

- **Audience move**: 少取一些图就有用吗
- **Layout**: 对照点图
- **Title**: 提高来自参照更少，还是选得更相似？
- **Core message**: 随机对照每张查询只抽一次。32 沿用原设定，16 的结果很接近，不宣称 32 最优。
- **Content**: 如果随便抽三十二张也一样好，那我们根本用不着找相似图。实际比较下来，相似的三十二张比随机的三十二张高一点一零个百分点。另一个问题是，每个位置都算标准差，会不会太麻烦？我把它们压成每个视图一个数，结果比保留每一格低一点七七个百分点。还有，去掉提升最大的眼底照相任务，平均差值仍然有零点八三个百分点。这些对照说明，选哪些图、保不保留位置信息，都会影响这批数据的结果。

#### Slide 11 - 回到开场：只看前 50 张，能看到多少张异常胸片？

- **Audience move**: 只看前 50 张，答案是多少
- **Layout**: 三行七列实测计数
- **Title**: 回到开场：只看前 50 张，能看到多少张异常胸片？
- **Core message**: 这页是事后模拟。50 取自这批图的前 10%，没有用这个结果来选参数。
- **Content**: 现在回答开头的问题。整体排得更好，前五十张也一定更好吗？不一定，所以我把前五十张单独数了一遍。看第一列，原始方法排进四十五张异常图，全库法四十六张，近邻法四十七张。再看最右边，七次训练平均下来，近邻比全库多排进一点七一张。这里出现小数，是因为取了平均。这个例子里一半胸片都标为异常，不能照搬到医院里去。

#### Slide 12 - 视网膜 OCT 是个反例：原始误差排得更好

- **Audience move**: 为什么保留原始分数
- **Layout**: 点图与分组核查
- **Title**: 视网膜 OCT 是个反例：原始误差排得更好
- **Core message**: 左边 956 张，右边 692 张。分组码只是患者身份的代理。−0.19 和 −0.47 来自两批样本。
- **Content**: 再看一个会改变结论的例子。OCT 是视网膜的断层影像。近邻比全库高一点零六个百分点，可最上面的原始评分反而更高。也就是说，如果原来就在用原始评分，这里没有看到值得替换的证据。我还排除了和训练集分组码相同的评估图，剩下六百九十二张，再按组重抽样两千次。近邻和原始评分的差值区间跨过了零。在这批数据里，我们还分不清谁更好，也不能说两种方法等效。

#### Slide 13 - 复算时，发现 49 组中有 12 组原始基线没有配对

- **Audience move**: 我怎么知道结果算对了
- **Layout**: 运行配对核验流程
- **Title**: 复算时，发现 49 组中有 12 组原始基线没有配对
- **Core message**: 能说清楚怎么查错，比背 AI 工具名称更重要。核验步骤见答辩手册。
- **Content**: 我用 Codex 辅助写分析代码、复算和制图，前一版也请 Claude 审过表达。我重点核对了两件事。第一，直接数图像对，和用统计工具算出来的 AUROC 能不能对上。第二，比较的是不是同一次训练的结果。第二步真查出了问题。旧表有十二组混用了不同运行的原始基线，最大差了约零点五二个百分点。现在已经改为同一次运行配对。开发时看过这批数据，所以我把这次结果限定为回顾性比较。

#### Slide 14 - 用相似图估计波动，平均排序更好

- **Audience move**: 结论与下一步
- **Layout**: 结论与反例
- **Title**: 用相似图估计波动，平均排序更好
- **Core message**: 贡献是有对照、可复算的评分比较。没有新网络、因果证明或临床部署结论。
- **Content**: 最后回到第一句话。模型重建得差，不能直接断定图像有异常。这次我保留原来的模型，只改变每个位置的误差怎么加权。用相似图估计波动，七项任务平均比全库高一点一二个百分点，但在视网膜断层图上，还没有超过原始分数。接下来最值得做的，是按患者把数据分开，提前定好能复核多少张，再换一家医院，看排在前面的异常图是不是真的更多。谢谢大家。
- **Closing impact**: 限定结论，指出下一步。

## X. Speaker Notes Requirements

- **Filename**: match each SVG filename under `notes/`
- **Content**: 中文照读稿，计划 10 分钟内完成。
