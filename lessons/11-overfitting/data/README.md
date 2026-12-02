# 数据来源

- WDBC：W. Wolberg、N. Street 与 O. Mangasarian，*Breast Cancer Wisconsin (Diagnostic)*，UCI Machine Learning Repository，DOI [10.24432/C5DW2B](https://doi.org/10.24432/C5DW2B)，CC BY 4.0。使用课程提供的 sklearn 版本衍生 CSV，保留课程 `split`，标签转换为恶性 = 1。未将行 ID 纳入模型。公开归档只含聚合结果和课程实验生成的索引，不转载输入行。
- `null-omics.csv`、`repeated-patients.csv` 是课堂模拟，不含真实组学或患者记录；E6、E7 直接用固定种子生成随机分数及模拟中心。输入来源仍是课程归档，不从工作单倒推。
