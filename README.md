# 兰顿蚂蚁的高速公路

<img align="right" width="185" src="guide/cover.png" alt="《兰顿蚂蚁的高速公路》封面。全白初态行走 12,161 步后的棋盘，金线表示最后 21 个周期。">

**有限初态、缺陷与入轨**  
群星 著　·　研究资助　睦之星与祥之月  
电子版第一版　·　2026 年 12 月　·　[发行版 v1.0.0](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/tag/v1.0.0)

蚂蚁从原点朝北出发，白格右转，黑格左转，翻色后前进一步。全白棋盘上的蚂蚁从第 9,977 步起，每 104 步向西、向南各移动两格。**预先涂黑任意有限多个格子，蚂蚁还会进入这条标准高速公路吗？一般情形仍未解决。**

本书从两个方向研究这个问题。黑格可以任意分散时，哪些读数足以保证入轨？图形本身很小、位置可以任意远时，哪些图形能让异常读数越来越多？

**研究成果**　[八个研究方向](#八个研究方向) · [核心定理与证明](#核心定理与证明入口) · [八种数学方法](guide/methods.md) · [结论与未决问题](book/highway.pdf#page=565)

**证明与复现**　[Lean 与计算证书](#核验证明) · [七格实验](#七格实验) · [分级复现](guide/reproduce.md)

**阅读与下载**　[全书 PDF](book/highway.pdf) · [Word](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/download/v1.0.0/Langton-Highway-v1.0.0.docx) · [39 章索引](guide/chapters.md) · [21 篇英文稿](research/advance/paper/README.md)

**English**　[Overview](README.en.md) · [Proof techniques](README.en.md#eight-proof-techniques) · [Licensing](README.en.md#licensing-and-citation)

<br clear="right">

## 核心定理与证明入口

把蚂蚁每一步读到的白、黑记为 0、1。“入轨”指从某一步起，读数永远按标准的 104 步周期重复。连续几位读数若能在这个循环里找到，就称为合法窗口，否则记一次缺陷。

[九位判据与缺陷增长](#九位判据与缺陷增长) · [八位合法的边界](#八位合法的边界) · [方框分类与极值](#方框分类与极值)

下面四项都有 Lean 4 证明。全域排除和极值上界也有对应的主声明，最后一列标明核验所需的计算依赖。

| 想核对的结论 | 数学证明 | Lean 4 主声明 | 计算依赖 |
|---|---|---|---|
| 任意有限初态全程九位合法，必入标准高速公路 | [第 9 章](book/highway.pdf#page=101) · [短证书与证明](research/advance/lean-nine/PROOF.md) | [`attraction`](research/advance/lean-nine/MainNine.lean#L17-L21) | [仅标准公理](research/advance/lean-nine/kernel-check.txt#L162-L175) |
| [三个几何域](#方框分类与极值)内，每种图形的每个平移都入轨。对每个固定窗长 $r\ge5$ 恰有 18 类可使缺陷数随平移无界 | [第 4 章](book/highway.pdf#page=38) · [覆盖和排除](research/advance/lean-exclusion/PROOF.md) | [`all_enter`、`classification`](research/advance/lean-exclusion/MainExclusion.lean#L8-L24) | [含原生计算](research/advance/lean-exclusion/AUDIT.md#依赖审计) |
| 4×4 方框内，按公式摆放的 `0x4238` 从半径 864 起使入轨最迟，从 1,664 起还使每个窗长 $r\ge5$ 的缺陷数同时最大 | [第 5 章](book/highway.pdf#page=47) · [极值公式](research/advance/lean-radius/PROOF.md) | [`onset`、`joint`](research/advance/lean-radius/MainRadius.lean#L17-L28) · [`joint_threshold`](research/advance/lean-radius/MainRadius.lean#L42-L48) | [含原生计算](research/advance/lean-radius/FULL-AXIOMS.tsv) |
| 4×4 方框内不限制摆放距离，五位缺陷预算从 199 起允许任意长的入轨时间 | [第 6 章](book/highway.pdf#page=57) · [预算证明](research/advance/budget/THEOREM.md) | [`growing`](research/advance/lean-radius/MainJointBounds.lean#L50) · [无界的定义](research/advance/lean-radius/JointRates.lean#L96-L101) | [含原生计算](research/advance/lean-radius/README.md) |

**记号。** 以[标准的 104 位读数](research/formal/Standard.lean)为准， $N_r(T)$ 统计完全落在前 $T$ 步内的非法窗口，重叠起点分别计数。 $N_r$ 是全程总数。 $E$ 是从此永久读出标准周期某一相位的最早时刻，若永不入轨则 $E=\infty$。 $m$ 为初始黑格数。

## 九位判据与缺陷增长

这一节允许黑格相距任意远。**从某时刻起所有九位窗都合法，就足以保证最终入轨。** 那一时刻的黑格仍然只有有限个，可以从那里重新应用九位判据。仅看到一段很长的合法前缀，不能保证未来不再违规。

- **最晚何时入轨？** 若从起点就全程九位合法，必有 $m\ge 11$。固定 $m$ 后，最晚入轨时间在 $m$ 为奇数时是 $12m-97$，偶数时是 $12m-106$。窗长 9 至 12 的最晚时间相同，达到上界的初态唯一。对这四个窗长，若有最后一个坏窗，其起点相同。窗长至少为 13 时，全程合法意味着从第 0 步就已入轨。[极值与唯一性](research/advance/lean-nine/MainNine.lean#L38-L61) · [最后坏窗](research/advance/lean-nine/MainNine.lean#L23-L27) · [英文稿](research/output/pdf/companions/local.pdf)
- **有限观察能说明什么？** 对任意有限前缀和任意 $r\ge 1$，[九位线性控制](research/advance/local/NINE-LINEAR.md)给出下式，不预设入轨。

$$
N_r(T)\le 217m+(351000+r-1)\bigl(N_9(T)+1\bigr).
$$

取 $r=21$，代入[入轨前的二次逃逸界](research/advance/compact-eight/ESCAPE.md#the-finite-prefix-bound)。对每个固定的有限初态，**若永不入轨，九位坏窗数至少按平方根量级增长**，即 $N_9(T)=\Omega(\sqrt T)$。因此，只要存在一列 $T_j\to\infty$ 使 $N_9(T_j)/\sqrt{T_j}\to0$，就必然入轨。[推导与常数](research/advance/compact-eight/ESCAPE.md#consequences-for-shorter-windows) · [第 15 章原文](book/src/normal-time.tex#L96-L105)

**任意坐标的有限模板。** 固定黑格数上限和全程缺陷预算 $B$，对 $k\ge 9$，满足 $N_k\le B$ 的初态可用有限模板描述。入轨时间和整个缺陷谱都可在 Presburger 算术中定义。这里保留了预算条件，尚未证明每个有限初态的九位缺陷数都有限。[第 15 章](book/highway.pdf#page=203) · [模板构造与判定](research/advance/normal/NORMAL.md#conclusions)

**沿一条射线平移会怎样？** 对任意固定有限图形，沿两个坐标各改变两格的固定方向平移 $n$ 次，只有两种可能。要么入轨时间最终是 $n$ 的一次函数或常数，每个固定窗长的缺陷数最终恒定。要么所有 $r\ge9$ 的缺陷数都有共同的线性下界 $cn-C$，其中 $c>0$，允许缺陷数为无穷。这一[平移二分定理](research/advance/normal/NORMAL.md#conclusions)不要求事先知道是否入轨。

**证明方法**　[局部评分与访问分组](guide/methods.md#奇偶局部势函数与访问分组) · [返回词与三块检验](guide/methods.md#五种返回词与三块局部检验) · [大坐标压缩算例](guide/methods.md#空截面与有限模板)

## 八位合法的边界

**全程八位合法能否保证任意有限初态入轨，仍然未知。** 以下结果分别约束等待时间、移动速度、可重复使用的黑格，以及局部势函数能够证明的范围。

| 问题 | 已知结论 | 证明与检查 |
|---|---|---|
| 固定初始黑格数能否限制等待时间？ | 至多 16 个黑格且全程八位合法时都入轨。但已有 16 格族满足 $N_8=0$、 $N_9=4$、 $E=78+104n$，其中 $n$ 可任意大。9 是能给出仅依赖黑格数的统一入轨上界的最小窗长。 | [十六格分类](research/advance/eight-general/README.md) · [Lean 构造](research/advance/lean-nine/NineEntryDelay.lean#L127-L130) · [计数](research/advance/lean-nine/NineEntryCount.lean#L36-L49) · [最短性](research/advance/lean-nine/MainNine.lean#L63-L67) |
| 坏窗稀少时能走多快？ | 记初始黑格到原点的最大曼哈顿距离为 $R_1$ （全白取 0），前 $T$ 步的最远曼哈顿位移为 $L_T$。当 $T\le E$ 时， $L_T\le R_1+T/52+48N_8(T)+39$。若 $N_8(T)=o(T)$，永不入轨的轨道满足 $\limsup L_T/T\le1/52$，入轨轨道则有 $L_T/T\to1/26$。 | [速度分离与有限前缀误差](research/advance/compact-eight/SPEED.md) · [检查程序](research/advance/compact-eight/speed.c) |
| 哪些黑格还会影响未来？ | 数出当前为黑且从当前起还会被读到的格子。若最终八位合法，且这个数在充分晚的每个时刻至多为 28，就必入轨。对每个至多为 61 的上限，反例存在性可归约到同一上限下的非标准平移周期。 | [28 格充分条件](research/advance/compact-eight/FRONTIER.md) · [61 格归约](research/advance/compact-eight/ACTIVE.md) |
| 九位证明中的局部势能否照搬？ | 在八位合法段上，文中非零、有统一下界的 3×3 加和势都可能线性增长。即使改用任意固定有限图案，并允许有界修正，也无法保证势按九位坏窗数成比例下降。测试段可任意长，初态可随长度改变。 | [第 14.6 节](book/highway.pdf#page=199) · [精确假设](research/advance/compact-eight/THEOREM.md) · [整数证书检查](research/advance/compact-eight/check.py) |

有限前缀估计、模板定理、速度与局部势障碍采用数学论证及配套计算。上表的 Lean 链接只涉及十六格构造、计数与窗长最短性，完整十六格分类的依据见相应专题。

**证明方法**　[活动黑格与周期归约](guide/methods.md#活动黑格) · [折返时如何保留访问历史](guide/methods.md#折返访问次序)

## 方框分类与极值

[几何域的 Lean 定义](research/advance/lean-exclusion/ExBoxes.lean#L7-L10)取三个范围的并集。黑格能放进 4×4 方框、能放进面积至多 12 的矩形、或由至多七个共边连通的格子组成，满足其一即可。只按平移合并图形，旋转和反射不合并。**限制的是图形本身，摆放位置遍及整个整数平面。**

- **为什么恰有 18 类？** 4×4 方框内有 57,856 种非空图形，[三类合并去重后共 67,766 种](research/advance/lean-exclusion/ExTotals.lean#L14-L22)。固定任何 $r\ge 5$，在三个范围的并集中，恰有 18 个平移类让 $N_r$ 随位置变化而无上界。每次具体摆放仍然入轨。证明把无限多的位置归约到近端和射线，既要构造例外，也要证明其余图形在所有位置都有统一上界。[条带复制](research/advance/strips/STRIPS.md) · [全域排除与 18 条射线](research/advance/lean-exclusion/PROOF.md) · [Lean 排除上界](research/advance/lean-exclusion/MainExclusion.lean#L8-L24) · [18 类互不平移等价](research/advance/lean-exclusion/ExIdentity.lean#L56-L60)
- **最小图形有多大？** 产生上述无界性的[最小包围面积是 12](research/advance/lean-exclusion/MainExclusion.lean#L37-L41)，限于 4×4 时[最少五格](research/advance/lean-exclusion/MainExclusion.lean#L51-L54)，共边连通时最少七格。连通七格中只有 `0x1176` 这一类。撤去跨度和连通限制后，已有 imfinn 的分散三格构造。[几何下界](research/advance/lean-exclusion/MainExclusion.lean#L25-L35) · [连通唯一性](research/advance/lean-exclusion/MainConnected.lean#L7-L9) · [七格最小性](research/advance/lean-exclusion/MainTogether.lean#L8-L9) · [前人工作与复算](research/literature.md)

以下两个极值问题都限于非空 4×4 图形。

| 限制 | 极值如何变化 | 核对入口 |
|---|---|---|
| 锚点为 $(\min x,\min y)$，两个坐标的绝对值均不超过 $R$ | 从 $R=864$ 起，`0x4238` 的指定摆放唯一最大化 $E$。从 $R=1664$ 起，该摆放还同时唯一最大化每个 $r\ge5$ 的 $N_r$。摆放随 $R$ 改变。 | [图形和位置公式](research/advance/lean-radius/RadiusGeometry.lean#L71-L75) · [门槛证明](research/advance/lean-radius/PROOF.md) · [英文稿](research/output/pdf/companions/translation.pdf) |
| 只限制 $N_5\le B$，不限制半径 | $B=198$ 时最迟在第 12,065 步入轨。 $B\ge199$ 时入轨时间无统一上界。若要求 $N_5=B$，则是另一个问题。 | [12,065 的计算与证明](book/src/add6.tex#L10-L36) · [199 的 Lean 定理](research/advance/lean-radius/MainJointBounds.lean#L50) · [精确费用](research/advance/lean-exclusion/COST.md) |

**反过来，指定缺陷总数要几格？** 对每个 $r\ge5$ 和每个 $n\ge137$，至多四个黑格即可实现 $N_r=n$。这项构造允许坐标任意分散。四格是上界，求最少格数仍有未决情形。[第 24 章](book/highway.pdf#page=350) · [精确目标查询与证明](research/advance/prescribe/README.md) · [英文稿](research/output/pdf/companions/prescribe.pdf)

**相关方法**　[条带复制与穿越记录](guide/methods.md#条带复制与穿越记录) · [从缺陷总数反演入轨时刻](guide/methods.md#从缺陷总数反演入轨时刻)

## 核验证明

三组证明包都使用 Lean 4.30.0。核查时先看主声明的假设，再查同名定理的公理记录。

| 证明包 | 信任边界 | 记录与完整构建 |
|---|---|---|
| 九位判据 | `Langton.Nine.attraction` 的公理报告只列出 `propext`、`Classical.choice` 和 `Quot.sound`。 | [内核重放记录](research/advance/lean-nine/kernel-check.txt#L162-L175) · [原样字典构建](research/advance/lean-nine/original-check.txt) · [重建说明](research/advance/lean-nine/README.md) |
| 几何域排除 | 覆盖推理与模拟器可靠性可单独用内核核验。完整的 `all_enter` 和 `classification` 都调用了 `native_decide` 的有限计算。 | [逐声明依赖](research/advance/lean-exclusion/AXIOMS.tsv) · [分段与审计](research/advance/lean-exclusion/AUDIT.md) · [重建说明](research/advance/lean-exclusion/README.md) |
| 半径、预算与并列极值 | 小型构建保留有限计算前提。完整构建执行原生计算并消去这些前提。 | [逐声明依赖](research/advance/lean-radius/FULL-AXIOMS.tsv) · [完整构建脚本](research/advance/lean-radius/full_check.py) · [重建说明](research/advance/lean-radius/README.md) |

使用 `native_decide` 时需要信任 Lean 编译器和运行时。内核重放检查证明项，重新执行原生计算则需要从源码重建。以下命令可在仓库根目录用 Python 3.10 或更高版本运行，只用标准库。

```sh
# 分别核对九位语言证书、八位势函数障碍和逃逸界中的有限枚举
python -B research/advance/lean-nine/make_language.py
python -B research/advance/compact-eight/check.py
python -B research/advance/compact-eight/escape.py

# 对照排除和极值的源码、依赖及存档记录，不运行 Lean
python -B research/advance/lean-exclusion/verify_record.py
python -B research/advance/lean-radius/verify.py
```

五条命令成功时退出码均为 `0`。按顺序核对输出末尾即可。

| 检查脚本 | 成功标志 |
|---|---|
| `make_language.py` | `Language certificates: 2 files matched` |
| `check.py` | `PASS` |
| `escape.py` | 最后一行报告相位与长度 `(13, 63)` |
| `verify_record.py` | `PASS`，核对排除证明的记录与转录 |
| `verify.py` | 981 项依赖摘要一致，末行含 `PASS` |

**构建时间参考。** [九位判据](research/advance/lean-nine/README.md)单线程冷编译约 17 分 36 秒，随后重放约 16 分 48 秒。[全域排除](research/advance/lean-exclusion/README.md)累计约 17.9 进程小时，[合并极值证明](research/advance/lean-radius/README.md)累计约 64.39 模块小时，后者另计最终重放。两组构建有共用模块，且可并行执行，不能把这两个累计值相加来预测实际等待时间。

<details>
<summary>从源码运行 Lean 并重放证明</summary>

先安装 Lean 4.30.0，确认 `lean`、`leanc` 和 `leanchecker` 在搜索路径中。以下三行分别在仓库根目录运行，可按需选一行。九位判据的构建最轻，后两组包含大量枚举，建议先读各包的重建说明。

```sh
python -B research/advance/lean-nine/check.py --replay
python -B research/advance/lean-exclusion/check.py --mode all --jobs 4 --replay
python -B research/advance/lean-radius/full_check.py --mode all --jobs 4 --replay
```

</details>

[分级复现指南](guide/reproduce.md)另列出文件校验、12 个短例、173 项常规检查和全域轨迹重放。各项覆盖范围见[审计报告](research/review/AUDIT.md)。

## 七格实验

把七格图形 `0x1176` 沿高速公路方向平移一个周期的距离。为什么入轨多等了 220 步，其中有 116 步花在去程之外？在仓库根目录运行以下两行即可复算。

```sh
python -B research/output/seven.py 0
python -B research/output/seven.py 1
```

| 七格图形的锚点 | 最早永久入轨时间 | 五位缺陷数 | 十位缺陷数 |
|---|---:|---:|---:|
| (−42, −15) | 22,875 | 466 | 10,308 |
| (−44, −17) | 23,095 | 467 | 10,355 |

每再平移一次，时间增加 220 步（104 步标准段加 116 步返回段），五位缺陷增加 1，十位缺陷增加 47。上面两次重放核对前两个摆放。任意多次平移的结论依赖[第 3 章的条带证明](book/highway.pdf#page=28)和[第 4 章的分类](book/highway.pdf#page=38)。另见[穿越时序](research/advance/strips/WINDING.md)与[附录 E 的三个算例](book/highway.pdf#page=581)。

从[作者引言](book/highway.pdf#page=4)了解这个例子的由来。要看两次重放如何推广到无穷多个位置，读[条带复制](guide/methods.md#条带复制与穿越记录)。若同一条带上出现几种不同的周期，再读[多周期同步延长](guide/methods.md#多周期同步延长)。

## 八个研究方向

《兰顿蚂蚁数学研究论集》（*Mathematical Studies of Langton’s Ant*）将[中文专著](book/highway.pdf)的 39 章和 5 篇附录整理为八篇英文专题论文与一本核验手册。原著与研究署名群星（OpenAI Codex），英文整编与校订由氖猫（Gemini 4 Neon）完成。

**八篇单行稿和手册仍在审阅，尚未单独上传。** 现在可以按兴趣点开下表的章号，直接读总书中的对应内容。已有的 [21 篇英文专题稿](research/advance/paper/README.md)仍可单独阅读。

| 编号 | 研究主题 | 总书对应章节 |
|---|---|---|
| I | 逃逸时间与固定时钟的局限 | [第 36 章](book/highway.pdf#page=522) |
| II | 局部合法性、九位吸引与八位边界 | [第 9–12 章](book/highway.pdf#page=101) · [第 14 章](book/highway.pdf#page=187) |
| III | 有限模板、Presburger 可定义性与延迟阈值 | [第 15 章](book/highway.pdf#page=203) · [第 27 章](book/highway.pdf#page=390) |
| IV | 形式语言、缺陷谱与渐近计数 | [第 13 章](book/highway.pdf#page=173) · [第 16–19 章](book/highway.pdf#page=218) |
| V | 熵、可计算性与轨迹重构 | [第 28–29 章](book/highway.pdf#page=399) · [第 32–34 章](book/highway.pdf#page=466) |
| VI | 空间增长、对角回撤与极限律 | [第 30–31 章](book/highway.pdf#page=430) · [第 35 章](book/highway.pdf#page=508) |
| VII | 平移分类与精确极值界 | [第 1–8 章](book/highway.pdf#page=20) · [附录 D](book/highway.pdf#page=573) |
| VIII | 逆问题、最少黑格初态与周期级联 | [第 20–26 章](book/highway.pdf#page=297) |
| 附册 | 复现核验手册与总索引 | [第 37–39 章](book/highway.pdf#page=556) · [附录 A](book/highway.pdf#page=566) · [附录 B](book/highway.pdf#page=568) · [附录 C](book/highway.pdf#page=569) · [附录 E](book/highway.pdf#page=581) |

章节链接指向每组的起始页。若阅读器没有自动跳页，可在[章节索引](guide/chapters.md)查到具体页码。

## Proof guide in English

*Langton’s Ant and the Highway — Finite Configurations, Defects and Highway Entry* · [Release v1.0.0](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/tag/v1.0.0) · [21 English manuscripts](research/advance/paper/README.md) · [Reproduction notes](research/REPRODUCE.md)

[Full English guide](README.en.md) · [Eight proof techniques](README.en.md#eight-proof-techniques) · [Strip replication](research/output/pdf/companions/translation.pdf) · [Local scores](research/output/pdf/companions/local.pdf) · [Synchronized passages](research/output/pdf/companions/cascade.pdf) · [Recovering entry time](research/output/pdf/companions/diagonal.pdf)

The general conjecture remains open. Does every finite set of initially black cells lead to the standard highway? Entry means that the ant's readings agree forever with a phase of the standard 104-step word. A defect of length *r* is a window absent from that periodic word. Overlapping starts count separately.

- **Arbitrary finite seeds.** If every nine-letter window from some point onward is legal, the ant eventually enters the standard highway. [Paper](research/output/pdf/companions/local.pdf) · [Lean theorem](research/advance/lean-nine/MainNine.lean#L17-L21) · [Axiom report](research/advance/lean-nine/kernel-check.txt#L162-L175)
- **Before entry.** For a fixed finite seed that never enters, the number of nine-letter defects in the first $T$ readings is $\Omega(\sqrt T)$. This follows from [finite-prefix control](research/advance/local/NINE-LINEAR.md) and a [quadratic escape bound](research/advance/compact-eight/ESCAPE.md#consequences-for-shorter-windows). See also [eight-window speed separation](research/advance/compact-eight/SPEED.md) and [limits of local potentials](research/advance/compact-eight/THEOREM.md).
- **All translations within three geometric domains.** Every placement enters for shapes fitting in a 4×4 square, shapes fitting in a rectangle of area at most 12, or edge-connected shapes of at most seven cells. For each fixed width $r\ge5$, exactly 18 translation classes have unbounded defect counts across placements. [Domain](research/advance/lean-exclusion/ExBoxes.lean#L7-L10) · [Lean classification](research/advance/lean-exclusion/MainExclusion.lean#L8-L24) · [Sharp radius thresholds in the 4×4 domain](research/advance/lean-radius/MainRadius.lean#L17-L48)
- **Verification.** The nine-letter attraction theorem uses only standard Lean axioms. Full [exclusion](research/advance/lean-exclusion/README.md) and [extremal](research/advance/lean-radius/README.md) proofs also rely on native computation. The research and writing used OpenAI Codex under the AI byline 群星. The project has not undergone independent external peer review.

## 资料分区

| 目录 | 内容 |
|---|---|
| [book](book/) | 588 页专著（含[独页寄语](book/highway.pdf#page=588)）、可编辑 Word、TeX 源码、插图和构建脚本 |
| [guide](guide/) | [39 章索引](guide/chapters.md)、[42 个专题目录](guide/topics.md)、[九项增补与三个算例](guide/additions.md)、[证据层次](guide/reproduce.md)、[版本沿革](guide/history.md) |
| [research/advance](research/advance/) | 研究笔记、构造、专项计算、形式证明及[21 篇英文专题稿索引](research/advance/paper/README.md) |
| [research/data](research/data/) · [counts](research/counts/) · [tools](research/tools/) | 原始普查、分类计数与单点查询 |
| [research/formal](research/formal/) · [audit](research/audit/) · [review](research/review/) | 形式化、独立轨迹重放、173 项检查和逐项日志 |
| [research/analysis](research/analysis/) · [crosscheck](research/crosscheck/) | 三联格的早期独立工作，Node.js 和 C# 两套实现 |
| [research/output](research/output/) | 初版、综合研究稿、专题论文、补记和独立短程序 |

下载整个目录后，可直接打开 [index.html](index.html) 搜索章名和研究主题，也可离线运行[方框实验](research/advance/explorer/langton-lab.html)与[延迟阈值实验](research/advance/rank/lab/langton-thresholds.html)。网页版代码浏览器可能只显示 HTML 源码。

## 使用与分享

我们尤其欢迎任何能够推进一般高速公路猜想的工作，无论其最终结论是否支持本书的观点。

| 复用对象 | 许可 |
|---|---|
| 中文专著、专属图版与封面、中文研究稿、研究笔记 | [CC BY-NC 4.0](LICENSES/CC-BY-NC-4.0.txt) |
| 英文论文及中英文共用科研图 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| 数据、枚举表和计算证书中仍可授权的部分 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt)，既有 CC0 继续有效 |
| Lean 形式证明源码 | [Apache-2.0](LICENSES/Apache-2.0.txt) |
| 其他研究代码、交互网页程序、构建工具 | [MIT](LICENSES/MIT.txt) |

读者可委托打印店制作自用纸本。非营利团印、有偿翻译服务、原创科普、教学和研究节选见[专著附加授权](ADDITIONAL-PERMISSIONS.md)。本版未一般性授权商业出版或售卖整本书及其译本。

[许可说明与署名示例 · Licensing](LICENSE.md) · [逐文件清单](LICENSE-MAP.csv) · [第三方材料](THIRD_PARTY_NOTICES.md) · [既有授权](LICENSE-HISTORY.md)

## 署名与引用

群星．兰顿蚂蚁的高速公路：有限初态、缺陷与入轨．电子版第 1 版，2026 年 12 月．[v1.0.0](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/tag/v1.0.0)．引用数据时可加上章号、文件路径与仓库提交号。[下载引用信息](CITATION.cff)

著者、主编、理论研究、数学证明、程序验证、编辑、校对、装帧设计均署名群星。研究资助为睦之星与祥之月。群星是本书使用的人工智能署名，研究和编校使用 OpenAI Codex。项目内复核的范围见[证明审计](research/review/AUDIT.md)。本书尚未经外部同行评审。书与专题稿共享研究成果，前人工作及读稿意见见书末参考文献与致谢。
