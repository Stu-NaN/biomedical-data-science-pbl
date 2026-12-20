<!-- ppt-master-schema: design-spec/v1 -->
# scientific-redesign - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | scientific-redesign |
| Canvas Format | PPT 16:9 (1280×720) |
| Page Count | 12 |
| Target Audience | 初学异常检测的本科课堂与任课老师 |
| Communication Intent | 讲清问题、方法、代码与证据边界 |
| Desired Audience Outcome | 能复述改了哪个分母及结果支持什么 |
| Core Message / Ask / Action | 相似参照比全库平均高1.12个百分点，OCT仍低于原始分数 |
| Delivery Context | 中文投屏约9分50秒 |
| Artifact Afterlife | 可编辑PPT与口语稿 |
| Reading Mode | presentation |
| Content Strategy | 按用户要求重构表达，数据保持原样，示意数字明确标注 |
| Design Style | editorial / instructional |
| Created Date | 2026-12-20 |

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
| P08 | no-template-match | no-template-match | delta与lo/hi | 森林图，x0–4 |
| P09 | no-template-match | no-template-match | 七种宏平均AUROC | 水平点图，x83.5–86.5 |
| P10 | no-template-match | no-template-match | OCT原始、全库、近邻 | 水平点图，x90–93 |

## VIII. Image Resource List

| Filename | Dimensions | Ratio | Purpose | Type | Layout pattern | Acquire Via | Status | Reference | text_policy | page_role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

全部可视元素用原生SVG绘制，不使用外部图片。公式text-only。

## IX. Content Outline

### Part 1: 从问题到证据

#### Slide 01 - 相似参照能让异常图排得更靠前吗？

- **Audience move**: 用512与32的选择关系建立问题
- **Layout**: 题目和参照选择示意
- **Title**: 相似参照能让异常图排得更靠前吗？
- **Core message**: 固定模型输出，比全库与相似32张的尺度
- **Content**: 七任务49组，回顾性比较。全部512还是最像32，哪种更利于排序？
- **Cover impact**: 用512→32建立主视觉，题目占上半幅，底部白话问题。

#### Slide 02 - 先有误差图，再给整张图打异常分

- **Audience move**: 理解误差图和排序
- **Layout**: 全宽流程图
- **Title**: 先有误差图，再给整张图打异常分
- **Core message**: 本作业只改变误差图转分数的一步
- **Content**: 图像→既有双视图模型→2×56×56误差图→分数→排序。标签只用于评价。颜色格为教学示意。
- **Data class**: scenario，示意格与教学数字不代表实验结果。

#### Slide 03 - 同样多出的10，含义可以不同

- **Audience move**: 理解标准差与位置权重
- **Layout**: 开放数字演算
- **Title**: 同样多出的10，含义可以不同
- **Core message**: 尺度就是标准差，稳定位置的偏离会更显眼
- **Content**: 两处超出全库均值10；全库标准差都是10，贡献均1；近邻标准差2与20，贡献约5与0.5。教学示意，忽略epsilon，非实验数据。
- **Data class**: scenario，示意格与教学数字不代表实验结果。

#### Slide 04 - 已有模型固定，只重算评分

- **Audience move**: 区分两个特征支路
- **Layout**: 全宽双支路架构
- **Title**: 已有模型固定，只重算评分
- **Core message**: 既有模型产生误差图，ResNet-50只负责检索
- **Content**: 查询与参照→冻结ResNet-50→2048维单位向量→余弦相似度→32近邻→对应误差图std。保留2×56×56。

#### Slide 05 - 两种评分，共用分子，只换分母

- **Audience move**: 能读公式并解释均值固定
- **Layout**: 平行分式和符号说明
- **Title**: 两种评分，共用分子，只换分母
- **Core message**: mu固定全库均值，sigma换全库或近邻
- **Content**: S_G=mean[(e−mu_G)/(sigma_G+epsilon)]，S_R=mean[(e−mu_G)/(sigma_R+epsilon)]。epsilon=0.0001，2×56×56取平均。无绝对值，允许负偏离抵消。

#### Slide 06 - 四行代码完成近邻评分

- **Audience move**: 理解代码每行与张量维度
- **Layout**: 代码与行对齐注释
- **Title**: 四行代码完成近邻评分
- **Core message**: axis=0沿参照图像维计算标准差
- **Content**: idx=np.argsort(-(q@bank.T))[:32]；nn=maps[idx]；sd=nn.std(axis=0)+1e-4；score=((x_map-mu)/sd).mean()。mu固定。q2048，bank512×2048，maps512×2×56×56。

#### Slide 07 - 用同一批图，比较排序是否改善

- **Audience move**: 理解配对及AUROC
- **Layout**: 研究设计与真实配对演算
- **Title**: 用同一批图，比较排序是否改善
- **Core message**: AUROC检查异常图排在参照图前面的比例
- **Content**: 7任务×7次训练，7261图；任务等权。CheXpert种子0，250×250=62500对，1596/2−860/2=368等效对数，+0.5888个百分点，非患者数。

#### Slide 08 - 七项任务平均提高1.12个百分点

- **Audience move**: 读出效果及异质性
- **Layout**: 主导森林图
- **Title**: 七项任务平均提高1.12个百分点
- **Core message**: 全库84.79%→近邻85.91%
- **Content**: 七项delta与lo/hi来自dataset_summary.csv。条件95%区间固定模型，未校正多重比较。

#### Slide 09 - 两个对照分别检验数量和空间位置

- **Audience move**: 理解对照排除哪些解释
- **Layout**: 点图与简短问题
- **Title**: 两个对照分别检验数量和空间位置
- **Core message**: 近邻对随机+1.10，对单尺度+1.77个百分点
- **Content**: 逐视图单尺度84.14，全库84.79，随机32为84.81，相似32为85.91。47/49组正，剔除眼底+0.83，再剔除OCT+0.79。共用图像。

#### Slide 10 - OCT的原始分数仍然更高

- **Audience move**: 保留反例并理解区间
- **Layout**: 三方法点图与分组核查
- **Title**: OCT的原始分数仍然更高
- **Core message**: 近邻比全库+1.06，比原始−0.19个百分点
- **Content**: 原始92.06，全库90.81，近邻91.87。956→排除264→692图408组。2000次分组重抽样，对原始−0.47，95%区间[−1.41,0.49]。

#### Slide 11 - 结果能复算，研究边界也要写清

- **Audience move**: 理解统计验证边界
- **Layout**: 复算链和局限开放排版
- **Title**: 结果能复算，研究边界也要写清
- **Core message**: 纠正12/49旧基线混配，最大0.517个百分点
- **Content**: 同次运行→双倍计数→独立AUROC→汇总表。数据曾查看，分组码为代理，固定模型区间不含重训或跨中心。AI分工如实披露。

#### Slide 12 - 在这七项任务中，相似参照有帮助

- **Audience move**: 准确复述研究贡献与边界
- **Layout**: 大结论与下一轮实验链
- **Title**: 在这七项任务中，相似参照有帮助
- **Core message**: 回顾性评分比较，均值提高，保留OCT反例
- **Content**: 相似32逐位置标准差相对全库平均+1.12。下一步患者划分→冻结规则→外部中心→相同审核名额。
- **Closing impact**: 主结果与OCT反例同时呈现，留下准确定位。

## X. Speaker Notes Requirements

- **Filename**: match each SVG filename under `notes/`
- **Content**: 自然口语，可照读，讲清术语、公式与代码。约9分50秒为计划，未真人计时。
