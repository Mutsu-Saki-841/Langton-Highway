# 阅读和复核

[全书 PDF](../book/highway.pdf)　·　[可编辑 Word](../book/highway.docx)　·　[项目首页](../README.md)

| 要做的事 | 从这里开始 |
|---|---|
| 用几张棋盘复算 86 步和十万步的差别 | [首页实例](../README.md#核验证明) · [程序](check_examples.py) |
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

在仓库顶层执行以下命令。

```sh
python -B guide/supplement.py
```

程序先按预算合并最迟入轨表中的并列摆放，再在临时副本中执行 14 项专题核对。所选程序只用 Python 标准库，运行时请保留断言并给临时副本预留空间。部分程序也在旧版的 173 项检查中，两处数字有交集。核对通过表示列出的有限记录或实例与程序相符。数学论证仍应逐条对照定理的假设和证明。

附录 E 第二个算例需要编译 C++17 重放器。可在仓库顶层另行执行 `python -B research/review/check.py boards`。运行环境和编译器参数见[复现说明](reproduce.md)。

[本版实际运行的核对记录](supplement.txt) · [复核程序](supplement.py) · [旧版逐项记录](../research/review/receipts.tsv)
