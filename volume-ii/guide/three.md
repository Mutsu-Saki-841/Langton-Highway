# 怎样从一个三格摆放查到全平面证明

[首页](../README.md) · [中文第二卷](../output/pdf/volume-II.pdf) · [English paper](../output/pdf/three-black-cells.pdf) · [English reproduction guide](../paper/README.md) · [三格证明包](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/download/v2.0.0/three-proof.zip)

先读一个分支，再看全部分支怎样合起来。页数从 PDF 封面算起。下文使用原点、朝北和切比雪夫半径。初黑只要求互异，可以相隔任意远。

## 先跟一条射线走

打开 [inner/0720.txt](../triples/all/inner/0720.txt)。只数以 `U ` 开头的移交行，从零编号。第 12 号如下。

~~~text
U 74448 3221 64 -1 3 -77 -58 -56 -67 -21 38 1
~~~

74,448 是双格父项编号，3,221 是其中一条内射线的编号。第 64 级交给后续树。方向 −1 和掩码 3 指定前两格每级都向西南移 $`(-2,-2)`$，第三格固定。把起始坐标代入，便得到仍需覆盖的摆放

$$
(-205-2j,-186-2j),\quad (-184-2j,-195-2j),\quad (-21,38),\qquad j\ge 0.
$$

末尾的 1 表示在移交处已经找到了该点的尾，它不能单独证明后面整条射线。对照 [移交树](../triples/all/deferred/inner-0720.txt) 与 [重放输出](../triples/all/case.txt)。沿 $`D=-x-y`$ 的高度，一份宽 92 的带使参数增加 23。于是同一张带证书能覆盖一条公差 23 的等差数列。

| $`j`$ 的范围 | 证书如何覆盖 | 读表时注意 |
|---|---|---|
| $`0+23k`$ | 以 0 为起点的带证书 | 其余 22 个余数仍需覆盖 |
| $`5`$ | 单独的点证书 | 截点 371,730，最早入轨 370,066 |
| $`28+23k`$ | 余数仍为 5，从 28 向后延长 | 截点 405,310，最早入轨 403,646 是基点的两个数字 |
| 其余 21 个余数 | 每个余数各一张带证书 | 合计 23 条等差数列和一个例外点，$`k`$ 均为非负整数 |

在第二卷根目录执行 `python -B triples/all/case.py` 即可核对这一支。例外点和延长支的分界可在[中文第 4 章](../output/pdf/volume-II.pdf#page=32)和[英文第 7 节](../output/pdf/three-black-cells.pdf#page=14)逐行对照。

**同一条射线还给出斜率 730。** 取 $`j=97+23n`$。半径是 $`399+46n`$。再用[外侧后缀的接合与最后一次失配](../output/pdf/three-black-cells.pdf#page=15)，可把最早入轨时刻精确写成 $`504386+33580n`$。由于 $`33580=730\times46`$，再小的斜率无法给出统一上界。证明这族在方框内何时最慢，需要[第 10 章的全局比较](../output/pdf/volume-II.pdf#page=55)。

## 中英文对照

| 需要核对的命题 | 中文章号与编号 | English manuscript | 可复算的材料 |
|---|---|---|---|
| 任意至多三格永久入轨 | [定理 1.2](../output/pdf/volume-II.pdf#page=12) | [Theorem 1](../output/pdf/three-black-cells.pdf#page=1) | [汇总与限制](../triples/all/RESULTS.md) |
| 永久周期的净空条件 | [引理 1.7、1.8](../output/pdf/volume-II.pdf#page=15) | [Lemma 5](../output/pdf/three-black-cells.pdf#page=3) | [标准词与方向](../triples/all/word.py) |
| 空带复制和首访顺序 | [引理 2.1、定理 2.2](../output/pdf/volume-II.pdf#page=17) | [Lemmas 6–7](../output/pdf/three-black-cells.pdf#page=4) | [原始分割与覆盖](../triples/all/COVER.md) |
| 双格表能反查回所有原始族 | [有限核验 2.3、引理 2.4](../output/pdf/volume-II.pdf#page=21) | [Section 4.2](../output/pdf/three-black-cells.pdf#page=7) | [三张终表的反查](../triples/replay/pair/README.md) |
| 第三个初黑的全部可能 | [定理 2.7](../output/pdf/volume-II.pdf#page=23) | [Proposition 10](../output/pdf/three-black-cells.pdf#page=8) | [第三次接触检查](../triples/all/CONTACT_CHECK.md) |
| 两半平面接合、插入后高度 | [定理 3.1](../output/pdf/volume-II.pdf#page=25) · [引理 3.5](../output/pdf/volume-II.pdf#page=29) | [Lemma 11](../output/pdf/three-black-cells.pdf#page=9) · [Lemma 12](../output/pdf/three-black-cells.pdf#page=11) | [穿越表与几何条件](../triples/all/CERT.md) |
| 余数树的覆盖与验收 | [命题 4.1](../output/pdf/volume-II.pdf#page=32) · [有限核验 4.2](../output/pdf/volume-II.pdf#page=34) | [Proposition 13](../output/pdf/three-black-cells.pdf#page=13) · [Section 7](../output/pdf/three-black-cells.pdf#page=14) | [划分检查](../triples/all/complete.py) · [末端重放](../triples/all/witness.cpp) |
| 最优斜率和第四次首访 | [核验 5.1](../output/pdf/volume-II.pdf#page=36) · [定理 5.5](../output/pdf/volume-II.pdf#page=38) | [Theorem 2](../output/pdf/three-black-cells.pdf#page=2) · [Section 8](../output/pdf/three-black-cells.pdf#page=17) | [坐标重建与等号下界](../triples/all/fourth.py) |
| 逐时活动量与有限时间检验 | [推论 5.4](../output/pdf/volume-II.pdf#page=38) · [推论 5.6](../output/pdf/volume-II.pdf#page=40) | [Corollary 3](../output/pdf/three-black-cells.pdf#page=2) | [量词与观察窗口](../triples/all/ACTIVE.md) |
| 复核的范围 | [第 50 章](../output/pdf/volume-II.pdf#page=298) | [Section 9](../output/pdf/three-black-cells.pdf#page=18) | [编译与重建](../triples/all/REBUILD.md) · [直接验收区](../triples/replay/README.md) |

## 三种时间，三种不同的问题

- **最早入轨时刻 $`E`$** 需要从已知永久尾向前倒查。若前一位和 104 步后的读色不等，任何更早的永久起点都不可能成立。
- **证书截点 $`T_0`$** 可以晚于 $`E`$。移交树的重放器还会越过截点核对永久性，零相位和高度下界在记录的截点核验。英文定理给 $`E\le971194+730R`$。中文第 10 章进一步把常数项降至 631,910。两者的论证范围不同。
- **第四次首访 $`\tau_4`$** 从任意一刻重新计时，固定当时的黑格集合，从当前格开始数。若第四个不同的旧黑格会被读到，前三个最远为 $`r`$、第四个距离为 $`s`$ 时，有 $`\tau_4<971194+730r+52s`$。设所有旧黑格距蚂蚁至多 $`R`$，只需观察相对时刻 $`0\le t<971194+782R`$。最优入轨截距不能直接替换这里的常数。

## 复算时如何对账

1. [双格反查](../triples/replay/pair/full.txt) 与 [接触检查](../triples/all/contact_check.txt) 使用相同的 2,357,748 行有序父项。接触检查额外核对一个周期。逐表合计的步数差恰为 $`60824302360-60579096568=104\times2357748`$。这是一项汇总一致性检查。
2. 五类[主表](../triples/all/results.txt)中，近点和外射线共用无自由参数的双格输入，内射线和二维组共用一维输入。核对父项总数时只取近点、二维、三维三组。移交根属于互不重叠的区域，应计全部五组。
3. [分区清单](../triples/all/inventory.txt)区分 2,424,241,268 个原始根、2,997,580,092 个直接收下的区域和 228,310 个移交末端区域。根会分裂，所以不能把两类末端相加当作根数。移交树中有 21,639 个点和 206,671 个带区域。
4. [另写的直接验收程序](../triples/replay/README.md)重做对应的几何判断。它和主程序共享数学划分及输入，并与接触核验器共用部分实现。不同算法可能在不同时间确认永久尾。内部复算不能替代外部复核或 Lean 全证明。

## 按分片复核

打开[逐片对照表](../output/audit/shards.tsv)，用 `family` 和 `shard` 两列定位同一批参数。例如，`inner` 的 `0720` 对应[主表](../triples/all/inner/0720.txt)、[直接核验](../triples/replay/direct/inner/0720.txt)和[后续证明树](../triples/all/deferred/inner-0720.txt)。这一片有 114,072 个根。两套程序都在第一层收下 88,203 个点和 114,059 个带区域。余下 13 个根交给后续树，再分成 16 个点和 211 个带区域。

可以先核对两条算式。射线的最后一次尝试要么接上整带，要么移交，故 $`114059+13=114072`$。其余尝试留下单点，故 $`202275-114072=88203`$。两套程序对这些区域的计数相同，但主表的 `worst=417262` 与直接记录的 `base=417070` 不同。它们在不同的时刻确认永久尾，这两个数都不能直接拿来当最早入轨时间。

表中 `roots` 是原始根数，`handoffs` 是移交根数。`primary` 和 `direct` 两组列分别列出主程序与另一套程序在第一层验收的点和带，`leaf` 两列列出后续树的末端。最后三列是各文件将 CRLF 统一为 LF 之后的 SHA-256。没有移交根时，树的摘要记作 `-`。

在第二卷工作目录中运行 `python -B distribution/shards.py --verify output/audit/shards.tsv` 可以重建索引并逐项比较。若已单独完成两次全量复算，还可以附加 `--rebuilt 主表工作目录 --replayed 直接复核工作目录`，把新生成的文件也逐一比对。索引只核对记录，几何推理请沿上面的证明路线阅读。

## 两次触及步数上限的分支去了哪里

[直接核验汇总](../triples/replay/full.txt)的 `spaces` 行留着 `stopped=2`。这两个例子恰好能说明，为什么主表以外还要读补证树。直接程序把单次模拟限制在 800,000 步。两个基点到此都尚未入轨。程序把各自剩下的整条射线交给补证树，后者继续分割和验证。

这两次移交都在 [spaces/0000 的记录](../triples/replay/direct/spaces/0000.txt#L3)里。表里的编号只数[主表](../triples/all/spaces/0000.txt)的 `U` 行，从 0 开始。每条射线在参数 $`j=0`$ 时的初黑列在第二栏。要取其他非负整数 $`j`$，给前两格各加 $`(-2j,-2j)`$，第三格固定。

| 移交号 | 三个初黑 | 基点最早入轨 E | 基点证书截点 T | 后续树的划分 |
|---|---|---:|---:|---|
| [1](../triples/all/spaces/0000.txt#L2) | (−239, −214)、(−382, −58)、(−206, 107) | 819,111 | 820,750 | [先核 20 个单点，再覆盖 j ≥ 20](../triples/all/deferred/spaces-0000.txt#L277-L317) |
| [66](../triples/all/spaces/0000.txt#L67) | (−231, −206)、(−374, −50)、(−201, 114) | 852,059 | 854,219 | [先核 24 个单点，再覆盖 j ≥ 24](../triples/all/deferred/spaces-0000.txt#L6596-L6644) |

**余下的每条无限射线只需一条带。** 令 $`D=-x-y`$。在起始参数 20 和 24 处，带 $`200\le D<204`$ 中均没有初黑。把低侧的穿越边平移 $`(-2,-2)`$，按穿越的先后次序比较，两例各有 174 对边逐一重合。每条带内恰有 832 次出发读数，永久尾留在带外。用[单带接合](../output/pdf/volume-II.pdf#page=25)重复插入，得到下列可用截点。

- 第 1 号在 $`j=20+n`$ 时可取 $`T=633758+832n`$。
- 第 66 号在 $`j=24+n`$ 时可取 $`T=670715+832n`$。

这里 $`n\ge0`$。截点可以晚于入轨。比如第 1 号取 $`j=20`$ 时，回查所得 $`E=632327`$，早于上述截点 1,431 步。

在本地第二卷根目录执行 [`python -B distribution/guards.py`](../distribution/guards.py)。它用普通整数坐标从头走完 44 个单点和两个带代表，检查永久尾和有序穿越表。[逐项输出](../output/audit/guards.txt)也列出了两例在上限以前走到的最远距离。想核实直接程序本身在哪儿停，可用 [`python -B distribution/trace_guards.py --plans bin/all`](../distribution/trace_guards.py)。它用 GCC 编译临时副本，只增加诊断输出，然后逐行比较整片记录。[两条停止记录](../output/audit/guardtrace.txt)与上述两行的父项和坐标完全对应。
