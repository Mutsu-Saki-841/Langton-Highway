# 阅读和复核

[项目首页](../README.md) · [两卷读法](roadmap.md) · [结论对照](progress.md) · [未决问题](open-problems.md) · [数学方法](methods.md)

若第一次读本系列，可以从[一张三格棋盘](roadmap.md#跟着一张棋盘读证明)开始。若在第一卷读到“尚未解决”，先查[结论对照](progress.md)。第二卷解决了精确反演中三格与四格的取舍，也把八位合法条件下的活动上限从 28 提到 30。

## 第二卷

[中文 PDF](../volume-ii/output/pdf/volume-II.pdf) · [三格英文论文](../volume-ii/output/pdf/three-black-cells.pdf) · [离线阅读页](../volume-ii/guide/read.html)

| 要做的事 | 从这里开始 |
|---|---|
| 核查任意三格的全平面覆盖与证书 | [中英文证明对照](../volume-ii/guide/three.md) · [分支与统计](../volume-ii/triples/all/RESULTS.md) |
| 按编号找定理、证明和原稿 | [第二卷条目索引](../volume-ii/guide/claims.md) |
| 查随机初态、速度、活动黑格或计算能力 | [第二卷专题](../volume-ii/guide/topics.md) |
| 从一个给定目标复算最少格数 | [反演程序与审计](../volume-ii/triples/spectrum/RUN.md) |

## 第一卷

[中文 PDF](../book/highway.pdf) · [可编辑 Word](../book/highway.docx) · [八篇英文论文及核验手册](../papers/README.md)

| 要做的事 | 从这里开始 |
|---|---|
| 用几张棋盘复算 86 步和十万步的差别 | [复现说明](reproduce.md) · [程序](check_examples.py) |
| 核对自然语言、Lean 声明与计算的适用范围 | [核心定理对照](claims.md) · [233 条中英文对照](../papers/COVERAGE.md) |
| 比较已有工作和本书结论 | [九位、有限模板与逃逸上界](related.md) |
| 了解证明思路，按方法找推导、论文和检查程序 | [数学方法与证明技术](methods.md) |
| 读一章，并找到它的证明、程序或英文稿 | [章节索引](chapters.md) |
| 查看本书补回的九项成果和三个实验 | [书稿增补与复现实例](additions.md) |
| 按研究主题找原始材料 | [专题目录](topics.md) |
| 检查数据、计算日志和形式证明 | [分级复现](reproduce.md) |
| 比较旧稿、早期独立实现及勘误记录 | [版本与档案](history.md) |
| 重新排版或修改图版 | [构建说明](../book/README.md) |

## 复查本版增补

在仓库顶层执行以下命令，复查第一卷及其附录。

```sh
python -B guide/supplement.py
```

程序先按预算合并最迟入轨表中的并列摆放，再在临时副本中执行 14 项专题核对。所选程序只用 Python 标准库，运行时请保留断言并给临时副本预留空间。部分程序也在旧版的 173 项检查中，两处数字有交集。核对通过表示列出的有限记录或实例与程序相符。数学论证仍应逐条对照定理的假设和证明。

附录 E 第二个算例需要编译 C++17 重放器。可在仓库顶层另行执行 `python -B research/review/check.py boards`。运行环境和编译器参数见[复现说明](reproduce.md)。

[本版实际运行的核对记录](supplement.txt) · [复核程序](supplement.py) · [旧版逐项记录](../research/review/receipts.tsv)
