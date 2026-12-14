# 兰顿蚂蚁的九位判据、最迟入轨与八位反例

本目录是 AI 辅助研究稿的 Lean 4.30.0 复核材料。[数学证明](PROOF.md) 从短词到真实棋盘推导结论，[MainNine.lean](MainNine.lean) 是形式化入口。[原始模型](../../formal/Ant.lean) 在整个整数平面上运行，不设裁剪边界。白格读 0 右转，黑格读 1 左转，翻色后移动。

## 核心结论

$W$ 为 [104 位标准周期](../../formal/Standard.lean)。 $N_r=0$ 表示从**每个**非负起点读出的 $r$ 位都在 $W^\infty$ 中出现。精确入轨时间 $E$ 是第一个从此一直读出某个标准相位的时刻。

**任意有限初始黑格集，只要 $N_9=0$，就必有有限的 $E$。** 这一步不假设存在标准后缀，也不依赖有限平移分类数据或九位大图。

对每个 $r\ge9$，给定初始黑格数 $m$，符合 $N_r=0$ 的初态存在当且仅当 $m\ge11$。最大入轨时间为

| 窗口长度 | 初始黑格数 | 最大 $E$ |
| --- | --- | ---: |
| $9\le r\le12$ | $11+2k$ | $35+24k$ |
| $9\le r\le12$ | $12+2k$ | $38+24k$ |
| $r\ge13$ | 任意 $m\ge11$ | 0 |

表中 $k\ge0$。前两行在原点朝北的归一位姿下，每个质量恰有一个达到上界的初始黑格集。第三行的所有可行初态都已标准。

九至十二位的最后违规起点完全相同。存在一个 13 黑格的标准化例子，读数为 $00W^\infty$，八位全合法，只有第 0 个九位起点违规， $E=1$。另一个 5 黑格例子有 $E=71$。更强地，[第 7 节的十六格族](PROOF.md)对每个 $n\ge0$ 都有 $N_8=0$、恰四个坏九位起点和 $E=78+104n$。因此对每个固定质量给出统一入轨时间上界的最小窗口长度恰为 9。

## 快速复算

从本目录执行，使用 Python 3.10 或更新版本的标准库。无需联网。

~~~text
python -B make_language.py
python -B check_examples.py --n 17
python -B ../compact-nine/verify.py
python -B ../compact-nine/make_lean.py
python -B ../lean-entry/three_trees.py --check-lean
~~~

1. [语言证书生成器](make_language.py) 复算 111 个状态、120 条边、四种左史、五个返回块、三轮筛选以及碰撞提示，与 Lean 数据比对。输出见 [language-check.txt](language-check.txt)。
2. [例子检查器](check_examples.py) 从初始黑格直接重放接缝，打印短例及指定 $n$ 的十六格族坐标。参考输出见 [example-check.txt](example-check.txt)。有限重放用于检查约定和坐标，任意 $n$ 的归纳证明在 Lean 中。
3. [评分验证器](../compact-nine/verify.py) 独立检验局部整数上界，并执行稀疏性所用的附加数值检查。[整数表生成器](../compact-nine/make_lean.py) 将打包消息和评分表与 Lean 源码逐一比对。
4. [逆推检查器](../lean-entry/three_trees.py) 复算达到最值的词形、300 个逆推结点和全部 104 个标准相位的首访证据。

两个生成器默认只比较。确实需要重新生成数据源码时，对相应命令加 `--write`。它们只提供候选数据，Lean 证明不要求信任这些 Python 程序。

## 从源码核验

使用完整的 Lean 4.30.0 发行版。以下命令相互独立。第一行只列项目源码及 SHA-256，无需 Lean。第二行执行干净编译和公理审计。第三行在编译后另做内核重放。第四行使用原始字典源码再编译一次。

~~~text
python -B check.py --list
python -B check.py
python -B check.py --replay --log kernel-check.txt
python -B check.py --original-standard --log original-check.txt
~~~

[构建脚本](check.py) 按 `MainNine` 的实际导入关系，收集本目录及 `../lean-entry/`、`../lean13/`、`../lean/`、`../../formal/` 下合计 72 个项目模块。在全新的临时目录、单工作线程下逐个编译，不读取项目里的旧编译产物。无需外部 Lean 数学库、Lake 项目或求解器。可传入以下选项。

| 选项 | 作用 |
| --- | --- |
| `--lean /path/to/lean` | 指定 Lean 可执行文件 |
| `--tmp-root DIR` | 在给定的已有目录内创建独立临时子目录 |
| `--memory 2400` | 单个编译进程的 Lean 内存选项，默认值为 2400 |
| `--timings FILE` | 逐个模块记录耗时 |
| `--replay` | 运行 `leanchecker --fresh -v MainNine`，从空环境重放最终模块及全部导入项 |
| `--replay-each` | 每个项目模块单独重放，依赖由已完成的干净编译提供。与上一项二选一 |

默认构建仅在临时副本内，将 `Standard.lean` 的一处字典大小证明由 `native_decide` 改为普通内核 `decide`。原文件不变。`--original-standard` 模式直接使用原文件。两条路线都审计所打印的 96 行公理报告，覆盖 95 个不同的声明。`Boundary` 与 `MainGuard` 各自打印 `Langton.Guard.sharpForward`，脚本只允许这一项重复，并检查两行依赖集合一致。脚本要求本目录 49 项指定报告齐全，13 个主定理均只依赖 `propext, Classical.choice, Quot.sound`。`allReturns` 不需要任何公理。额外重放仍由 Lean 自身内核完成。

本次 [内核重放记录](kernel-check.txt) 与 [原样标准字典重编记录](original-check.txt) 均通过，公理报告逐行一致。单线程参考耗时为默认冷编约 17 分 36 秒，随后全部导入项从空环境重放约 16 分 48 秒。原样标准字典的另一轮冷编约 17 分 29 秒。实际耗时随硬件和同时运行的计算而变。

## 定理入口

命名空间主要为 `Langton.Nine`。精确时间、质量、标准读数及违规的定义沿用 `Langton.Entry`。`Quiet s r` 断言每个有限起点区间的坏窗口总数为零，`LastBad s r i` 断言起点 $i$ 违规且所有更晚起点合法。`Admissible s m r` 只包含归一位姿、质量和全程合法性。

| 主要定理 | 数学意义 |
| --- | --- |
| `attraction, zeroNine` | 从九位合法性推出最终入轨与首个标准时刻的存在 |
| `quietIffNine, sameLast` | 九至十二位无违规等价，最后违规起点相同 |
| `sharpZeroRange, sharpLastRange` | 与九位同判据的长度恰为 9 到 12 |
| `lastIsEntry` | $r\ge13$ 时最后违规起点为 $i$ 当且仅当 $E=i+1$ |
| `bound` | 无须归一位姿的上界及等号词型 |
| `admissibleIff, allLengths` | 任意 $r\ge9$ 的存在阈值与分段最值 |
| `exactMaximum, uniqueMaximum` | $9\le r\le12$ 时显式最优初态及其唯一性 |
| `shortSharp, singleNine, fiveSharp` | 13 格和 5 格的八位反例 |
| `familyEight, familySites, familyCount, exactlyFour` | 十六格族的质量、全部窗口起点和精确计数 |
| `noUniformEight, uniformEntryIff` | 统一时间上界的精确窗口阈值 |

## 证明分工与边界

- [NineAlphabet](NineAlphabet.lean) 定义五词及严格下降接口。[NineLangPrune](NineLangPrune.lean) 把无标记、最长返回块和四字母分支合并为 `viaDescent`。
- [NineScore](NineScore.lean) 证明 33 个三词的整数证书。每个未知格只有一个布尔变量，重叠的方块共享同一取值。核验器逐项证明替换表给出上界。即使某张表没有取到精确最大值，只要通过这些不等式，结论仍成立。
- [NinePotential](NinePotential.lean) 证明这一局部结果用于整张真实棋盘时给出严格下降的自然数。归一位姿到整张棋盘的变换、有限求和及边界项消除都有证明。
- [NineEntryBridge](NineEntryBridge.lean) 把吸引接到[逆推形式化](../lean-entry/README.md)。[NineEntryStandard](NineEntryStandard.lean) 补上长窗口的存在与最值。[NineEntryDelay](NineEntryDelay.lean) 与 [NineEntryCount](NineEntryCount.lean) 证明任意长延迟。

本目录不证明任意有限初态都能入轨，也不解决八位始终合法时必然入轨的问题。十六格族只移动其中十一格，不能直接用作固定整体平移族的反例。至多 16 个初始黑格时八位合法读数的完整分类见[单独核验](../eight-general/README.md)，无限稀疏初态推论见[紧凑证明](../compact-nine/README.md)。这两项超出本目录的 Lean 覆盖范围。
