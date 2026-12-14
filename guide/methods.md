# 数学方法与证明技术

[项目首页](../README.md) · [全书 PDF](../book/highway.pdf) · [39 章对照](chapters.md) · [21 篇英文专题稿](../research/advance/paper/README.md) · [复现指南](reproduce.md)

把七个黑格沿对角线挪远两格，蚂蚁就要多走 220 步。再挪一次，还是多走 220 步。**怎样证明这个规律对任意多次平移都成立？** 从下面第一种方法读起，可以看到一段有限轨迹怎样给出整个无穷族的证明。

| 想解决的问题 | 从这里读起 | 书中位置 |
|---|---|---|
| 一条轨迹怎样代表无限多个位置？ | [条带复制与穿越记录](#条带复制与穿越记录) | 第 3 章 |
| 九位坏窗能否控制其他窗长的坏窗？ | [奇偶局部势函数与访问分组](#奇偶局部势函数与访问分组) | 第 9 章 |
| 如何用小证书证明九位合法必入轨？ | [五种返回词与三块局部检验](#五种返回词与三块局部检验) | 第 9、38 章 |
| 轨道来回折返时，哪些访问历史可以删？ | [折返访问次序](#折返访问次序) | 第 11 章 |
| 棋盘上的哪些黑格还会影响未来？ | [活动黑格](#活动黑格) | 第 14 章 |
| 初始坐标极大时，能否先缩小间距？ | [空截面与有限模板](#空截面与有限模板) | 第 15 章 |
| 多次穿越的周期各不相同，怎样一起延长？ | [多周期同步延长](#多周期同步延长) | 第 22 章 |
| 只知道缺陷总数，能否恢复入轨时间？ | [从缺陷总数反演入轨时刻](#从缺陷总数反演入轨时刻) | 第 23 章 |

**记号。** 把白、黑记为 0、1。连续 $r$ 位读数若不出现在循环重复的[标准 104 位词](../research/formal/Standard.lean)中，便记一次缺陷。 $N_r$ 计全程缺陷， $N_r(T)$ 只计完整落在前 $T$ 步内的窗口，重叠的起点分别计算。 $E$ 是从此永久读出标准周期某一相位的最早时刻，永不入轨时记作无穷。

下列标题按证明中的关键操作归纳。各节分别链接数学论证、有限计算和适用的 Lean 声明。英文稿与中文各章覆盖范围有差异，前人结果见[文献对照](../research/literature.md)。一般有限初态是否必然入轨仍未解决。

## 条带复制与穿越记录

在蚂蚁和远处的黑格之间，选一条起初全白的带。每次穿越都记录蚂蚁在边界处的位置、朝向以及沿途对棋盘的修改。第二次穿越时，它可能读到第一次留下的黑格。因此，复制一段路径之前，还要证明下一次穿越看到的颜色依旧正确。

[第 3 章](../book/highway.pdf#page=28)沿用 imfinn 的穿越记录思路，对能通过拼接检验的轨迹，逐段计算新增的时间和坏窗。以七格图形 `0x1176` 为例，从锚点 $(-42,-15)$ 起，每次沿 $(-2,-2)$ 平移，插入 104 步去程和 116 步返回段。对每个整数 $n\ge0$ 都有

```math
E(n)=22875+220n,\qquad N_5(n)=466+n,\qquad N_{10}(n)=10308+47n.
```

**怎样复核。** 先[重放两个位置](../README.md#七格实验)，再看[拼接条件](../book/src/proof.tex#L66-L90)和[窗口增量](../book/src/proof.tex#L134-L170)。Lean 中的 [`pump`](../research/formal/Pump.lean#L14) 给出一般拼接步骤，[七格实例](../research/formal/Seven.lean#L40-L87)给出读数、首入与十位计数。五位增量另见[条带计数](../research/advance/strips/STRIPS.md)。

[英文稿 · Translation](../research/output/pdf/companions/translation.pdf) · [英文证明原文](../research/advance/paper/translation.tex#L227-L260) · [穿越次序与有序树](../research/advance/strips/WINDING.md)

## 奇偶局部势函数与访问分组

一次翻色可能让局部评分升高。要控制总变化，[第 9 章](../book/highway.pdf#page=101)给每个 4×4 方块按左下角的棋盘奇偶性选择一张非负整数评分表，再把分数加起来。全白块得零分，因此有限黑格集的总分有限。

对同一个方块，把相邻访问间隔不超过 20 步的访问连成一组，在组末一次记入净变化。这样每组内部的涨落会抵消。对有限前缀的端点和九位坏窗附近分别估计，得到对任意初始黑格数 $m$、任意前缀和任意 $r\ge1$ 都成立的界

```math
N_r(T)\le217m+(351000+r-1)\bigl(N_9(T)+1\bigr).
```

这条不等式允许前缀中出现坏窗。结合[二次逃逸界](../research/advance/compact-eight/ESCAPE.md#consequences-for-shorter-windows)，可知固定有限初态若永不入轨，九位坏窗数至少按平方根量级增长。把假设放宽到八位合法时，某些局部加和势会遇到[第 14.6 节的两项障碍](../book/src/add14.tex)。

[分组规则](../book/src/local.tex#L66-L106) · [线性界证明](../research/advance/local/NINE-LINEAR.md) · [整数评分表](../research/advance/local/nine-linear-scores.txt) · [证书检查器](../research/advance/local/nine_linear.py) · [英文稿 · Local](../research/output/pdf/companions/local.pdf)

## 五种返回词与三块局部检验

若只问全程九位合法能否保证入轨，可以把证明缩小。选取标记词 `01000010`，在每次出现的末尾切开读数。先处理以后再也看不到标记的情形，再分析相邻标记之间可能出现的五种返回词。

检查连续三块时，同一格反复出现必须共享同一个初始颜色。把这些约束写入只含 12 个状态、33 条边的图，逐项验证局部评分变化，再对整张棋盘求和。由此证明有限初态在九位全程合法时必有标准后缀。随后从标准后缀逆推，才能求出最晚入轨时间。

**证明范围。** Lean 的 [`attraction`](../research/advance/lean-nine/MainNine.lean#L17-L21) 走这条路线。[上一节的有限前缀估计](#奇偶局部势函数与访问分组)有独立的证明与检查器。[第 38 章](../book/src/audit-new.tex#L74-L80)解释两条路线和逆推各自承担的工作。

[第 9 章第二种证明](../book/src/local-compact.tex#L1-L72) · [短证书与推导](../research/advance/lean-nine/PROOF.md) · [语言表检查](../research/advance/lean-nine/make_language.py) · [Lean 公理报告](../research/advance/lean-nine/kernel-check.txt#L162-L175) · [相关英文稿中的有限图证明](../research/advance/paper/local-potential.tex)

## 折返访问次序

[第 11 章](../book/highway.pdf#page=148)要把十位或十一位缺陷换算成十二位缺陷。一段词在局部看似可行，折返时却可能要求同一格连续两次读出相同颜色，违反翻色规则。

从折返点向外逐段恢复两条或三条折返臂。只要后面仍可能碰到某格，就保留它的访问历史。证明确实不会再碰到后，才删去低处的记录。这样可以处理起始高度无上界的折返，再沿有限图逐边求和。对最终具有标准尾的真实读数，得到

```math
5N_{12}\le16N_{10},\qquad 5N_{12}\le9N_{11}.
```

这里已经假设标准尾存在，不能据此推出一般入轨。

[两臂与三臂的证明](../book/src/ratio-folds.tex) · [折返专题](../research/advance/area/ratio/FOLDS.md) · [主检查器](../research/advance/area/ratio/folds.py) · [交叉检查](../research/advance/area/ratio/audit/fold.py) · [第 11 章证书清单](../book/src/ratio-audit.tex)

## 活动黑格

在某个时刻暂停，把当前为黑、从此刻起还会被读到的格子数记作 $\mu(t)$。删去此后再也不会读到的黑格，不会改变未来读数。这个量描述剩下的轨道还需要多少黑格。它依赖未来的访问情况，单凭暂停时的棋盘截图无法直接数出。

[第 14 章](../book/highway.pdf#page=187)对最终八位合法的有限初态给出两种不同的结论。

- **充分条件。** 若所有充分晚的时刻都有 $\mu(t)\le28$，则必入轨。28 是已验证的充分上限，最优性未知。
- **归约。** 对每个固定上限 $M\le61$，若在最终满足这个上限的轨道中存在反例，就存在同一上限下的非标准八位合法平移周期。要把充分条件推到 61，还须排除相应周期。

[活动黑格与周期归约](../book/src/delay-active.tex) · [28 格证明](../research/advance/compact-eight/FRONTIER.md) · [纪录位置检查](../research/advance/compact-eight/frontier.c) · [61 格归约证明](../research/advance/compact-eight/ACTIVE.md)

## 空截面与有限模板

[第 15 章](../book/highway.pdf#page=203)考虑任意分散的黑格。沿对角线找出没有初始黑格、又满足穿越条件的截面。在这样的截面处，间距可按四格为单位缩短或恢复。每次有限穿越随之删去或补入完整的 104 步周期。

固定初始黑格数上限、窗长 $k\ge9$ 和预算 $N_k\le B$ 后，可以用有限个模板描述合格初态，保留长间距作为整数参数。入轨时间和完整缺陷谱都可在 Presburger 算术中定义。这里必须保留预算假设。

**试一次远距离压缩。** 在仓库根目录用 Python 3.10 或更高版本运行

```sh
python -B research/advance/normal/gaps.py "[[-20000000000000145,-20000000000000117]]" 21 100000 5 9 14 21 104 3000000000000000000
```

输出中，代表初态 `base` 只有一个黑格 $(-143,-115)$，其入轨时间为 28,938。原问题只需补回 10,000,000,000,000,001 个周期。核对 `entry` 即可验证

```math
28938+104\times10000000000000001=1040000000000029042.
```

[可逆间距变换](../book/src/normal.tex#L86-L162) · [从代表恢复全部窗长](../book/src/normal-form.tex) · [模板定理与射线二分](../research/advance/normal/NORMAL.md) · [算例程序](../research/advance/normal/gaps.py)

## 多周期同步延长

[第 22 章](../book/highway.pdf#page=324)给出两个只差一个黑格位置的三格初态。一个初态先有三次标准穿越，后四次穿越的本原周期分别为 1,780、1,204、3,032 和 5,664 步。把近端黑格向西挪一格，第二次穿越后轨迹便走向另一条路。

要让七段一起变长，先检查每一段对入口颜色的要求，以及它给后一次穿越留下的颜色。再沿同一空间方向延长条带，让各段分别补入自己的完整周期，保持段间连接词和永久尾相位。仅凭七段各自有周期，无法推出它们可以拼在一起。

[两个初态与结论](../book/src/cascade.tex#L3-L33) · [同步延长证明](../book/src/cascade.tex#L90-L115) · [穿越历史](../research/advance/prices/triples/PASSAGES.md) · [轨迹检查](../research/advance/prices/triples/waves.py) · [英文稿 · Cascade](../research/output/pdf/companions/cascade.pdf) · [英文证明](../research/advance/paper/cascade.tex#L209-L243)

## 从缺陷总数反演入轨时刻

已知会入轨时，所有从 $E$ 起的窗口都合法，因此 $N_r\le E$。但在真正入轨之前，也可能短暂读到合法窗口。要从一次测量反推 $E$，关键在于这些窗口至多能遮住多少步。

[第 23 章](../book/highway.pdf#page=341)取入轨前首、末两个合法窗口，分别估计两端必有的坏起点数，再构造恰好达到界限的轨道。对任意目标 $n\ge0$，使所有已入轨轨道从此窗长起都满足 $N_r=n\iff E=n$ 的最小门槛为

```math
h(n)=1+\mathrm{median}(n+8,58,n+12).
```

其中 $\mathrm{median}$ 取三个数的中值。例如 $n=954$ 时，门槛是 963。若只问实现这两种目标所需的最少黑格数是否相等，门槛却是 610。两个最小值相等时，达到它们的初态集合仍可能不同。

[恢复定理与例子](../book/src/diagonal.tex#L3-L31) · [合法窗口的遮蔽范围](../book/src/diagonal.tex#L47-L106) · [证明笔记](../research/advance/prices/tiny/DIAGONAL.md) · [边界检查](../research/advance/prices/tiny/diagonal.py) · [英文稿 · Diagonal](../research/output/pdf/companions/diagonal.pdf)

---

[返回方法目录](#数学方法与证明技术) · [按定理查看 Lean 声明与计算依赖](../README.md#核心定理与证明入口) · [按专题浏览原始材料](topics.md)
