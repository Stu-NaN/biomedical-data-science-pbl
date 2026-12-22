# 重建误差大，就该排在前面吗？

课堂用 [14 页主讲版](../问题驱动版/医学图像异常排序_问题驱动版.pptx) · [逐页稿](../问题驱动版/逐页口语稿_含投影片.docx) · [两分钟稿](../问题驱动版/两分钟主题介绍.docx) · [答辩手册](../问题驱动版/答辩手册_研究问题与代码.docx) · [离线提词页](../问题驱动版/离线提词与试讲.html)

本版保留论文主分析。补充内容来自同一模型归档的事后描述，没有重新训练、增加样本或改选参数。主问题是冻结模型及均值后，近邻估计逐位置波动能否提高相对全库法的图像排序表现。初始分数会排错是动机，个体差异导致排错仍是假设。AUROC 评价整批图像的相对排序，不能直接换算成给定名额能排进多少异常图。

## 新增数据的口径

`chest_checks.csv` 仅含 CheXpert 的 7 行运行级汇总。沿用原有胸片演算案例，不事后挑选有利种子。每行重复使用相同的 250 张参照类评估图和 250 张异常评估图，未发现与训练像素完全相同的条目。每次从训练侧独立构建参照库。评估标签不参与评分。结果不能视为 7 次独立人群验证。

- 第 2、8 页：`*_loss` 是异常图得分更低的配对数，`*_ties` 为平分对数。种子 0 的原始、全库和近邻排反数分别为 14,697、13,475、13,107，三者均无平手。三种评分 × 七次运行的双倍排序得分均与 `data/concordance.csv` 一致。主结果及对照仍位于 `results/`。
- 第 7 页：只用参照类评估图。对每个视图的每个格子，根据该张评估图的训练近邻标准差对 250 张图稳定排序，按秩分为各 125 张的低、高组。再在各组内对评估图本身的该格误差计算标准差（ddof=0），跨 6,272 格等权平均，记为 `low_sd`、`high_sd`。两列再跨 7 次训练等权平均为 0.0426733 和 0.0524566。`higher_cells` 为实测高组大于低组的位置数，`cells` 为总位置数。组别随格子变化。此检查说明两组的波动有描述性差异，未比较波动估计的绝对误差，也未识别差异的原因。位置之间相关，不作独立样本推断。
- 第 11 页：`*_top50` 是 500 张图中按各自分数从高到低取前 50 张后，异常标签的计数。第 50、51 名均无并列。50 是为了给出前 10% 的课堂模拟名额，未用于模型选择。原始、全库和近邻分别为 311/7、317/7、329/7 张，近邻减全库为 12/7 张。单一任务、异常图占一半的模拟不等于临床工作量或检出率变化。

## 复核和重排

从 `final-project` 运行。前两个命令用标准库交叉核验原归档、补充计数和图表，检查备注与 Word 页面图。公开汇总可以复算平均数和差值，无法从汇总反推逐图分数和原图。

```powershell
python src/verify_paper_revised.py
python talk/problem-study/verify_study.py
```

只有具备原受控归档时才执行下行。归档结构见 `data/README.md`，环境见 `requirements-archive.txt`。用子进程生成 PyTorch 的训练参照编号，隔离 Windows 上两套 OpenMP 运行时。用不同结果路径复算，避免覆盖原表。比较浮点数时允许末位差异。

```powershell
python talk/problem-study/check_chest.py --source ARCHIVE --out chest_checks_copy.csv
```

页面源为 `svg_output/`，备注源为 `materials/notes.json` 和 `notes/total.md`。保留此前版式，使用 ppt-master 导出并用项目保存的 nature-paper2ppt 脚本检查结构。Claude 审阅前版表达和本轮论文节选，建议分开报告整体排序与前 50 张，复查纠错是否改变方向。由 Codex 补算并同步到论文和讲稿。约 2,169 个照读汉字，按 9 分 25 秒编排，未真人计时。离线 HTML 单独打开，和 PowerPoint 分别翻页。以下可选排版命令请在副本运行，需 ppt-master、LibreOffice、Poppler、Windows 字体和 `requirements.txt` 中的 Python 依赖。

```powershell
$env:PYTHONUTF8='1'
$p='talk/problem-study'
$sk="$HOME/.codex/skills/ppt-master/scripts"
$d='talk/问题驱动版'
$deck='医学图像异常排序_问题驱动版'
python "$sk/svg_quality_checker.py" $p --stage final
python "$sk/total_md_split.py" $p
python "$sk/finalize_svg.py" $p
python "$sk/svg_to_pptx.py" $p -o "$d/$deck.pptx" -t none
python "$p/format_slides.py"
soffice --headless --convert-to pdf --outdir $d "$d/$deck.pptx"
pdftoppm -scale-to 1280 -png "$d/$deck.pdf" "$p/render/slide"
python "$p/build_docs.py"
soffice --headless --convert-to pdf --outdir $d (Get-ChildItem $d/*.docx).FullName
python "$p/verify_study.py"
```
