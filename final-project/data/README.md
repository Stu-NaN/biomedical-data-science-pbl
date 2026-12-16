# 数据来源、变量与核验方法

本目录只保存任务、运行或重抽样层面的统计量。`dataset` 为任务代号，`seed` 为训练种子 0–6。标签 0 指本任务的参照类，1 指异常类；每张图仅在本任务内参与比较。所有训练数是图像条数，不能相加解释为患者数。

## 数据入口及本地实际划分

| 代号 | 获取入口 | 归档所用划分 |
|---|---|---|
| `zhanglab` | [SQUID](https://github.com/tiangexiang/SQUID) 的 ZhangLab | `train/normal_256` 训练；`test` 的正常与肺炎胸片评估。 |
| `chexpert` | [SQUID](https://github.com/tiangexiang/SQUID) 的 CheXpert | `train_256_pa` 的正常后前位胸片；`our_test_256_pa` 正常与异常。 |
| `sarscov2` | [SARS-CoV-2 CT-scan dataset](https://www.kaggle.com/datasets/plameneduardo/sarscov2-ctscan-dataset) | 图像级随机划分，种子 2026，非新冠 1,000 张训练；两类各 229 张评估，不使用其余阳性图。 |
| `isic` | [ISIC 2018 Task 3](https://challenge.isic-archive.com/data/#2018) | 训练集仅 NV（黑素细胞痣）；验证集 NV 对其他六类，不按良恶性二分。 |
| `br35h` | [Br35H](https://www.kaggle.com/datasets/ahmedhamada0/brain-tumor-detection) | `no` 文件名数值小于 1,000 用于训练，其余 `no` 对 `yes` 评估。 |
| `aptos` | [APTOS 2019 标签镜像](https://www.kaggle.com/datasets/mariaherrerot/aptos2019) | 三个标签表合并按 `id_code` 排序，打乱零级（种子 1），取前 1,000 张训练。剩余零级对 1–4 级。排序决定划分，不是竞赛隐藏测试集。 |
| `oct` | [本次使用的 OCT2017 镜像](https://www.kaggle.com/datasets/paultimothymooney/kermany2018)；[原始数据说明](https://data.mendeley.com/datasets/rscbjbr9sj/3) | 从排序后的 26,315 张训练 NORMAL 图中抽取 4,000 张（种子 2026）。测试 NORMAL 对 CNV、DME、DRUSEN。镜像中出现跨集同码，不将它等同于原站 V3 的独立划分。 |

各数据集按原发布平台条件获取。复核方法的起点是双视图项目既有的训练输出；基础论文实现见 [E2AD](https://github.com/TumCCC/E2AD)。项目内部训练不等同于官方脚本默认配置，仅下载公开数据不能逐字节重建旧模型。输入为 RGB，缩放至 256×256 后中心裁剪至 224×224，按 ImageNet 通道常数归一化。眼底照相先基于通道和大于 30 的最大连通区域，以其重心取正方形视野、边缘留 5 个像素，缩放到 512×512 后再作共同预处理。

## 公开文件：按哪个分母计算

- `image_audit.csv`（7 行）：`train` 参照类训练图，`train_repeat` 训练中的多余副本；`n0,n1` 为未清理评估两类图数，`clean_n0,clean_n1` 为清理后图数。`overlap` 为与训练像素相同的评估记录数，`test_repeat` 为评估数减独特哈希数，`conflicting_hashes` 为同时有两种标签的哈希组数。三种标记不可相加，实际剔除数从前后样本数相减得到。仅在各任务内部判重，不宣称跨任务患者无重叠。
- `concordance.csv`（49 行）：`run` 是同配置原运行 `base` 或有完整误差图的复跑 `base_r`。`*_wins2` 保存两倍胜对数加并列对数，分母为 `2*n0*n1`；`clean_` 前缀改用清理后分母。`raw` 为原始均值，`global` 全库逐位置标准差，`near16/32/64` 近邻逐位置标准差，`random32` 随机 32 张，`scalar32` 为 32 个近邻的逐位置标准差在各视图内再作空间平均。`changed_up2` 和 `changed_down2` 只在清理集上统计近邻 32 相对全库的正、负变化绝对量，单位均为半分。
- `paired_moments.csv`（14 行）：令每对图像的近邻与全库之差为双倍计分之差。按图像对所有异类图和七个种子求和为 `a`。分别按阳性侧 `pos` 和阴性侧 `neg` 保存本侧图数 `n`、`sum2=Σa`、`sum_sq=Σa²`。`a/(2×7×异类图数)` 是图像投影。两侧的 `sum2` 必须与该任务七次双倍得分之差合计一致。用样本方差除本侧图数后相加，开方并乘 100 得百分点单位的标准误。
- `crosscheck.csv`（49 行）：均为**未清理** AUROC 的复算值减去比较值，单位为百分点。前三个差值依次核对同次运行元数据的原始分数、历史全库评分和历史近邻评分。末列对比旧表中的原始基线，存在同种子不同运行先平均的情况，不作为主对照。
- `oct_groups.csv`（7 行）：排除跨集同码后的每种子类数及三种双倍得分。`oct_bootstrap.json` 给出分组规模、交叉数和计算时的结果，`oct_replicates.csv`（2,000 行）仅为各次重抽样的两项整组汇总差值，`draw` 是重抽样序号，不是图像或人。`analyze.py` 从前者的计数复算点估计，并从重抽样分布计算分位数，分别与 JSON 交叉核对。

## 受控阶段：只在已有同一研究归档时运行

`src/extract.py` 和 `src/oct_audit.py` 不依赖历史项目的代码导入。输入约定如下，其中 `<task>` 取上表七个代号，`<s>` 为 0–6。所有引用均为相对目录约定，不含真实个体文件名。

```text
ARCHIVE/
  cache/<task>.npz                     train,test: uint8 [N,224,224,3]; test_labels: [N_test]
  cache/imagenet_r50_gap/<task>.npz    train,test: 单位化向量 [N,2048]
  runs/<task>/<base_r或base>/seed_<s>/
    scores.npz                         y, test_score_mean, test_maps, pixtrain_maps
    run_meta.json                      dataset, seed, protocol, config, final.AUROC
  results/generality_1210.json         每任务/种子旧表 e2ad_global,e2ad_retrieval,e2ad_official（%）
OCT_SPLIT/
  train/NORMAL/                        已抽取的 4,000 张镜像文件
  test/NORMAL/                         242 张
  test/ABNORMAL/                       726 张
```

`test_maps` 为 `[N_test,2,56,56]`，`pixtrain_maps` 为 `[512,2,56,56]`。同任务图像、特征、分数沿用一致的归档顺序。检查标签与长度不等价于确认所有同类记录的身份。OCT 额外将每张源图按文件名小写排序、重做预处理，对缓存像素逐项校验。其余任务的行序依赖原归档。

```bash
# 单独环境，实测 Python 3.10.14，CPU 即可处理归档图
python -m pip install -r requirements-archive.txt
python src/extract.py --source ARCHIVE --out audit-copy
python src/oct_audit.py --source ARCHIVE --split OCT_SPLIT --out audit-copy
```

提取时用 PyTorch `randperm`（种子 `1000+s`）恢复参照顺序，随机对照用 NumPy `default_rng(20261216+s)` 对每张查询无放回抽 32 张，先完成评分再应用同一清理掩码。均值来自全库，标准差 `ddof=0`，加 `1e-4`。OCT 按文件名中段编码剔除与训练侧重合的组，在其余 408 组上用 `default_rng(20261216)` 多项抽取组频次，整组保留；第 2.5 和第 97.5 百分位数用线性插值。仅输出组级统计，不对外输出编号、影像、逐图特征、逐图分数或权重。可将 `audit-copy` 的七份汇总与此目录逐列比较；浮点运算和相似度并列排序可能受环境影响。
