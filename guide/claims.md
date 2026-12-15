# 核心定理与 Lean 声明对照

[项目首页](../README.md) · [全书章节](chapters.md) · [分级复现](reproduce.md)

读一条声明，先看它固定了什么，再看哪些量可以变化。例如，第 4 章的十八种图形在每个位置都会入轨，五位缺陷数却能随位置变化而无上界。

## 按同一编号核对中文、英文和形式化声明

下列编号沿用[中英文逐项对照表](../papers/COVERAGE.md)。每行选出该条目中的一个具体结论。最后一栏链接到对应声明，完整的假设和计算依赖见下文。

| 对照号 | 要核对的结论 | 中文 | 英文 | Lean 声明 |
|---|---|---|---|---|
| [T044](../papers/COVERAGE.md#L74) | 九位合法后缀保证入轨 | [第 9 章](../book/src/local.tex#L9) | [Paper II](../papers/02-local-legality/sections/01-intro.tex#L18) | [`attraction`](../research/advance/lean-nine/MainNine.lean#L17-L21) |
| [T045](../papers/COVERAGE.md#L75) | 最晚入轨时间和唯一性 | [第 9 章](../book/src/local.tex#L17) | [Paper II](../papers/02-local-legality/sections/01-intro.tex#L26) | [`exactMaximum`](../research/advance/lean-nine/MainNine.lean#L46-L50) |
| [T056](../papers/COVERAGE.md#L86) | 统一时间上界的最短窗长为 9 | [第 9 章](../book/src/local-eight.tex#L3) | [Paper II](../papers/02-local-legality/sections/03b-trees-and-threshold.tex#L95) | [`uniformEntryIff`](../research/advance/lean-nine/MainNine.lean#L63-L67) |
| [T011](../papers/COVERAGE.md#L41) | 三个几何域的十八类分类 | [第 4 章](../book/src/families.tex#L79) | [Paper VII](../papers/07-translation-classification/sections/01-core-translation.tex#L31) | [`classification`](../research/advance/lean-exclusion/MainExclusion.lean#L17-L23) |
| [T015](../papers/COVERAGE.md#L45) | 半径达到 1,664 后的共同极值 | [第 5 章](../book/src/extrema.tex#L29) | [Paper VII](../papers/07-translation-classification/sections/01-core-translation.tex#L543) | [`joint`](../research/advance/lean-radius/MainRadius.lean#L21-L24) |
| [T025](../papers/COVERAGE.md#L55) | 五位预算 199 起等待时间无上界 | [第 6 章](../book/src/add6.tex#L11) | [Paper VII](../papers/07-translation-classification/sections/03b-add6-budget-cutoff.tex#L237) | [`growing`](../research/advance/lean-radius/MainJointBounds.lean#L50-L55) |

## 入轨和缺陷怎样计量

| 第 2 章的定义 | Lean 中的含义 |
| --- | --- |
| [永久入轨时间 E](../book/src/model.tex#L51-L59) | [`StandardAt`](../research/advance/lean-entry/EntryBasic.lean#L120-L122) 和 [`StandardFrom`](../research/formal/Seven.lean#L19-L21) 都要求从指定时刻起，后续读数永远与标准词的某个循环移位一致。[`Exact`](../research/advance/lean-entry/EntryBasic.lean#L124-L125) 与 [`Onset`](../research/advance/lean-radius/RadiusResults.lean#L11-L12) 再要求这个时刻[最早](../research/advance/lean-exclusion/ExCostClock.lean#L14-L15)。 |
| [长度 r 的缺陷数](../book/src/model.tex#L63-L73) | [`number`](../research/advance/lean/MainGuard.lean#L85-L90) 和 [`defects`](../research/formal/MotifCore.lean#L22-L30) 的末参数 n 表示检查起点 0 到 n−1，各窗口可以重叠，最后一窗也要读满 r 位。[`Count`](../research/advance/lean-radius/RadiusResults.lean#L14-L23) 取这个计数最终稳定的值。 |

## 九位为什么够，八位差在哪里

**[第 9 章，九位吸引](../book/src/local.tex#L5-L15)**　[`attraction`](../research/advance/lean-nine/MainNine.lean#L17-L21) 证明最终必入标准高速公路。条件只有[黑格有限 `FiniteInk`](../research/advance/lean13/Finite13.lean#L12-L14)和[每个起点都九位合法](../research/advance/lean-entry/EntryBasic.lean#L124-L127)。若从某时刻才开始全程合法，就在当时的棋盘上应用定理。只观察有限前缀，无法保证后续每个窗口都合法。

**[最晚入轨时间](../book/src/local.tex#L17-L28)**　[`Admissible`](../research/advance/lean-nine/NineEntryBridge.lean#L12-L13) 固定[原点朝北](../research/formal/Ant.lean#L21-L25)、[恰有 m 个黑格](../research/advance/lean-entry/EntryBasic.lean#L171-L174)及[全程 r 位合法](../research/advance/lean-entry/EntryWindows.lean#L11-L19)。

- r ≥ 9 时，[有可行初态当且仅当 m ≥ 11](../research/advance/lean-nine/MainNine.lean#L41-L42)。
- 9 ≤ r ≤ 12 且 m ≥ 11 时，[`exactMaximum`](../research/advance/lean-nine/MainNine.lean#L44-L55) 给出[最迟时刻](../research/advance/lean-entry/EntryBasic.lean#L171-L174)，奇数 m 取 12m−97，偶数 m 取 12m−106。达到最大值的初态唯一，连同未访格一起由 [`Entry.seed m`](../research/advance/lean-entry/EntrySeed.lean#L111-L113) 确定。
- r ≥ 13 且 m ≥ 11 时，[`allLengths`](../research/advance/lean-nine/MainNine.lean#L57-L61) 给出的[最大值为 0](../research/advance/lean-nine/NineEntryStandard.lean#L105-L108)。上面的唯一性结论仅覆盖 9 至 12 位。

**[第 9 章的十六格族](../book/src/local-eight.tex#L10-L17)**　[`sixteen n`](../research/advance/lean-nine/NineEntryFamily.lean#L12-L27) 固定五格、平移十一格。对每个整数 n ≥ 0，[`familyEight`](../research/advance/lean-nine/NineEntryDelay.lean#L127-L135) 给出全程八位合法且 E = 78 + 104n，[`familyCount`](../research/advance/lean-nine/NineEntryCount.lean#L36-L43) 给出[恰好四个九位缺陷起点](../book/src/local-eight.tex#L39-L46)，分别为 41、49、54 和 77 + 104n。每一例都入轨，但固定黑格数也无法给出统一时间界。[`uniformEntryIff`](../research/advance/lean-nine/MainNine.lean#L63-L67) 把[这一统一上界](../research/advance/lean-nine/NineEntryCount.lean#L45-L49)成立的最短窗长定在九位。

[第 14 章的完整分类](../book/src/delay.tex#L7-L14) 涵盖至多十六个初始黑格的所有全程八位合法读词，除这个族外还有 21,619 条。这一步依靠[有限树与续接论证](../book/src/delay.tex#L63-L73)，本仓库的 Lean 证明尚未覆盖这项穷尽性结论。

## 三个几何域与十八类

[第 4 章](../book/src/families.tex#L9-L14) 的 [`Domain`](../research/advance/lean-exclusion/ExBoxes.lean#L7-L13) 取并集。黑格能放进 4×4 方框、能放进面积至多 12 的矩形，或至多七格且共边连通，满足其一即可。只按平移合并图形。

- **每一次摆放**　[`all_enter`](../research/advance/lean-exclusion/MainExclusion.lean#L8-L15) 对从原点朝北出发的每个域内初态证明入轨。[`SpecialState`](../research/advance/lean-exclusion/ExConditional.lean#L13-L14) 表示[名单图形](../research/advance/lean-exclusion/ExBoxKernel.lean#L30-L41)的任意平移。对名单外的图形，固定窗长后还有统一缺陷上界。
- **固定图形，改变摆放**　[`Unbounded`](../research/advance/lean-exclusion/ExAbstract.lean#L65-L66) 允许随上界改变位置和计数截止点。[`classification`](../research/advance/lean-exclusion/MainExclusion.lean#L17-L23) 证明[平移族无界](../book/src/families.tex#L79-L86)当且仅当 r ≥ 5 且图形与名单中某项平移等价。名单[有 18 项](../research/advance/lean-exclusion/ExIdentity.lean#L8-L12)，[互不平移等价](../research/advance/lean-exclusion/ExIdentity.lean#L56-L64)。

[67,766 是非空规范图形数](../research/advance/lean-exclusion/ExTotals.lean#L14-L22)。从有限清单到任意整数位置，还要用[近处检验与射线检验](../research/advance/lean-exclusion/ExConditional.lean#L9-L11)及[覆盖任意位置的推理](../research/advance/lean-exclusion/ExConditional.lean#L25-L39)。

## 方框内的两种约束

以下只取[能放进 4×4 方框的非空图形](../book/src/extrema.tex#L7-L16)，即 [`shapes4`](../research/advance/lean-radius/RadiusNearKernel.lean#L97-L99)。

**[第 5 章，限制半径](../book/src/extrema.tex#L29-L42)**　[`Placement`](../research/advance/lean-radius/RadiusGeometry.lean#L9-L15) 要求[锚点](../research/advance/lean-exclusion/ExSpace.lean#L115-L118)的两个坐标绝对值均不超过 R。锚点取横、纵坐标各自的最小值，可以是白格。[`UniqueAt`](../research/advance/lean-radius/RadiusResults.lean#L41-L45) 要求其他每个图形与锚点组合的值都严格更小。

下列两条都取 q = ⌊(R−164)/20⌋，[`0x4238` 的锚点](../research/advance/lean-radius/RadiusGeometry.lean#L71-L75) 为 (−164−20q, −135−20q)。

- R ≥ 864 时，[`onset`](../research/advance/lean-radius/MainRadius.lean#L17-L19) 证明它唯一最大化 E，[最大值](../research/advance/lean-radius/RadiusFormula.lean#L65-L69)为 180588 + 6912q。[`time_threshold`](../research/advance/lean-radius/MainRadius.lean#L26-L28) 给出公式从此一直成立的最小半径。
- R ≥ 1664 时，[`joint`](../research/advance/lean-radius/MainRadius.lean#L21-L24) 证明同一摆放还对每个 r ≥ 5 唯一最大化缺陷数。[这两个目标同时达到](../research/advance/lean-radius/RadiusThresholds.lean#L99-L103)的[统一门槛](../research/advance/lean-radius/MainRadius.lean#L42-L48)不能再降。R = 1663 时，它的[六位缺陷数恰少一次](../research/advance/lean-radius/MainRadius.lean#L50-L56)。

**[第 6 章，限制五位缺陷预算](../book/src/add6.tex#L5-L15)**　撤去半径限制。[`Joint.Unbounded`](../research/advance/lean-radius/JointRates.lean#L96-L98) 问在五位缺陷数至多 B 的条件下，E 能否超过任意给定值。[`growing`](../research/advance/lean-radius/MainJointBounds.lean#L50-L55) 给出的充要条件是 B ≥ 199。要求缺陷数恰等于 B 属于[另一种约束](../book/src/budget.tex#L5-L12)。

## 计算依赖

[九位主定理](../research/advance/lean-nine/kernel-check.txt#L159-L175)、[十六格族](../research/advance/lean-nine/kernel-check.txt#L95-L99)和[计数](../research/advance/lean-nine/kernel-check.txt#L130-L132)的记录只列 Lean 标准公理。[分类](../research/advance/lean-exclusion/AXIOMS.tsv#L89-L91)、[半径](../research/advance/lean-radius/FULL-AXIOMS.tsv#L220-L227)和[预算](../research/advance/lean-radius/FULL-AXIOMS.tsv#L563-L564)的完整证明还用到 `native_decide`，需要信任编译器和运行时。只重放证明项不会重做原生计算。要重算，请按[分类](../research/advance/lean-exclusion/README.md#L24-L25)或[极值](../research/advance/lean-radius/README.md#L36-L51)说明从源码完整构建。
