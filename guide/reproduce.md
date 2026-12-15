# 核验与复现

[首页](../README.md) · [证明审计](../research/review/AUDIT.md) · [全套命令](../research/review/checks.txt) · [原始运行记录](../research/review/receipts.tsv)

## 从一张棋盘开始

在仓库根目录执行。Python 至少 3.10，保留断言，不加 `-O`。

```sh
python -B guide/check_examples.py
```

[实例程序](check_examples.py)从全白棋盘求出标准词。它检查一个周期后，今后所有平移足迹上的颜色能否按同一位移对应，再用入轨前一位开始的非法窗口排除更早的时刻。若在很远处的必经格子上预先放一个黑格，局部仍可重复，整条足迹的检验却会拒绝它。

输出中应有 `E=86`、`E=104078`，半径 1,663 和 1,664 的六位缺陷差依次为 `-1` 和 `+249`，最后有 `PASS`。这些是具体摆放。核对上界和唯一性，请看[定理与 Lean 声明](claims.md)。

## 复查两张图

```sh
python -B guide/make_highway.py
python -B guide/make_atlas.py
```

两条命令默认只检查。要从源数据重新绘制，在相应命令末尾加 `--write`。

- [全白棋盘轨迹](highway.svg)把西南方向旋转到右侧。程序走到第 16,425 步，逐步比较第 9,977 步以后 62 轮的读色、朝向与位移。右上图把一轮路径放大四倍。中间由左到右的短线对应第 9,977 至 10,080 位，浅色表示读到白格，深色表示读到黑格。永久入轨的依据见[实例验证程序](check_examples.py)。
- [十八类图谱](atlas.svg)从[书中表格](../book/src/families.tex#L97-L123)读取掩码、格数和暂态类型，与 [Lean 的 cases18](../research/advance/lean-exclusion/ExBoxKernel.lean#L27-L40) 逐一比较。每幅图左下角为原点，第 `x + 4y` 位为 1 就画成亮格。脚本核对图形的身份。名单穷尽性的依据见[分类证明](../research/advance/lean-exclusion/PROOF.md)。

## 选择要核对的内容

以下命令分别从根目录运行，均只需 Python 标准库。成功时退出码为 `0`。

| 命令 | 能核对什么 |
|---|---|
| `python -B verify.py` | [顶层清单](../SHA256SUMS)中每个文件的字节，不含清单自身。散列吻合只说明文件一致。 |
| `python -B license_inventory.py --check` | [许可清单](../LICENSE-MAP.csv)与目录中的文件、压缩包成员以及共用图是否一致。额外放入未忽略的文件也会引起差异。 |
| `python -B guide/check_markdown.py` | 检查 Markdown 中几种常见的标签、公式编号及表格问题，另查中英文首页、定理对照和文献比较的本地链接。此程序不渲染公式。 |
| `python -B papers/check.py` | [英文审阅稿](../papers/README.md)的中英文对照、引用、插图、文件清单等。 |
| `python -B research/review/check.py` | [研究目录清单](../research/REVIEW-SHA256SUMS)中的 2,413 项、173 条存档命令和配套日志，并重跑 12 个短例。 |

首页的[五条核验命令](../README.md#核验证明)另查九位语言证书、八位局部势和逃逸界的有限计算，以及两套 Lean 存档。要重建形式证明，请用同节的 Lean 命令。保留根目录的 `.gitattributes`，以免检出时自动改变换行符。

此页其余命令均从 `research` 执行。Windows 和类 Unix 系统使用各自安装的解释器，必要时以 `python3` 替代 `python`。

## 选择要重复的计算

| 目标 | 命令 | 覆盖范围 |
|---|---|---|
| 查询组名 | `python -B review/check.py --list` | 列出 13 组常规核验 |
| 比较全域重放记录 | `python -B review/census.py` | 核对两份存档，未重新走棋 |
| 复核精确目标 | `python -B advance/prescribe/total.py 463 381969 --uniform --replay` | 重放四格见证。最低质量三或四仍未决 |
| 全部常规检查 | `python -B review/check.py all --jobs 4 --log run-all` | 173 项，含短例、部分长棋盘、记录比对和错误输入 |
| 重放指定小组 | `python -B review/census.py --prepare control-run` | 还原输入，测试 3×5 组 |
| 重新走完几何域 | `python -B review/census.py --rebuild replay-run --jobs 4` | 29 单元，约 1.73 万亿次棋盘更新，另需较长时间及临时空间 |

常规全组和重放需要支持 C++17 的编译器及 Node.js 18 或更高版本。没有 `c++` 命令时可传 `--cxx` 或 `--zig` 与可执行文件路径。日志和重放输出目录须为新目录。原始普查与独立重放分别见 [REPRODUCE](../research/REPRODUCE.md) 和 [audit](../research/audit/README.md)。

## 证明和程序各自检查了什么

- [九位判据](../research/advance/lean-nine/README.md)中主声明可按记录核对标准公理。另见[分类排除](../research/advance/lean-exclusion/README.md)和[半径、预算、并列](../research/advance/lean-radius/README.md)。形式化环境为 Lean 4.30.0。使用 `native_decide` 的部分需要信任编译器和原生运行环境。
- `review/check.py all` 不重新编译所有 Lean 模块，也不重做每次大型枚举。173 项中 20 项另有独立数值比较，其余依赖各程序列明的检查。重新执行原生计算需要从源码重建相应模块。
- 近端原始存档按图形汇总，不能据此宣称已对照每个位置的旧轨迹。原检查逐个位置重新走棋，再比较可用的汇总和极值见证。旧带六组中有三组沿用原存档。详见[逐项审计](../research/review/AUDIT.md)。
- 新书中 186 与 236 步的条件、预算上限和精确成本、单圈增量与全程总数分别在[增补索引](additions.md)列出。本次编书重新运行了常规核验和选定实例，没有新增探索性搜索。

## 提交反例或复核结果

欢迎在[GitHub Issues](https://github.com/Mutsu-Saki-841/Langton-Highway/issues)注明所用提交号、章节或声明名、运行命令、预期值和实际输出。若报告具体轨迹，请给出初始朝向、黑格坐标、窗长、计数起点和运行步数。有限模拟能指出某个候选时刻为何不成立，单靠等待很久不能证明永不入轨。

## 重新排版

[书稿构建说明](../book/README.md)与数学复现相互独立。仅阅读本书不需要安装编译器。
