# 第 11 讲：欠拟合与过拟合的识别

- [提交版 Word 工作单](homework/lesson11-overfitting-worksheet.docx)：Q1–Q8、七张图、九张结果/概念表和一张数据来源表。
- [实测结果及图](outputs/reproduced/)：E1–E7、单变量扩展 E4（`k=5`），输入哈希与软件版本见 [results.json](outputs/reproduced/results.json)。
- [数据来源](data/README.md)和[结论边界](reflection.md)。教师参考、课件与输入 ZIP 未在此处转载。

## 复现

需要课程文件 `Over-fitting.zip`（SHA-256 见 `results.json`）与 Python 3.12。由仓库根目录执行：

```console
python -m pip install -r lessons/11-overfitting/requirements.txt
python lessons/11-overfitting/src/analyze.py --archive path/to/Over-fitting.zip
python lessons/11-overfitting/src/make_figures.py --font path/to/cjk-font.ttf
python lessons/11-overfitting/src/build_worksheet.py
```

`analyze.py` 只提取三个 CSV、数据清单与本课实验代码到临时目录，不读取教师参考；执行后检查记录数、AUC 值域、分组重叠、候选阶梯单调性。它不改原 ZIP。图和表直接读取结果 CSV，四位小数仅用于报告；需查看精确值时使用原表。`--font` 应指向可用中文字体（Windows 可使用 `C:/Windows/Fonts/msyh.ttc`）。
