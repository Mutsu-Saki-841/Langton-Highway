# Editorial and verification review, 15 December 2026

[Series](README.md) · [Source concordance](COVERAGE.md) · [Verification guide](VERIFICATION.md) · [62 段证明校勘](#proof-comparison)

This internal review compares the submitted English compilation (local snapshot `0097552`) with the Chinese book, the earlier English drafts and the accompanying calculations. It preserves the distinction between checking a translation and proving the underlying theorem. No general convergence claim follows from this review.

The identifiers `0097552` and `0c0a40e` refer to retained local editorial snapshots. Public links below point to the corrected texts. They support checking the final passages against the book, while reproducing the original draft differences would require those snapshots.

## Thirty entries revisited

The earlier comparison identified 29 entries for revision after the first correction to T110. Each ID below has a direct source link in the [concordance](COVERAGE.md). Some earlier repairs already matched the book. Additional changes concerned quantifiers, proofs, data or scope.

| Paper | Entries | What to check |
|---|---|---|
| [I](01-escape-times/verification.md) | T225, T226, T227, T230 | The two-row return hypothesis, the twelve possible peaks, uniform boundedness on height slabs and the allowed odd-order terms. |
| [II](02-local-legality/verification.md) | T044, T088 | Restart on a finite-support suffix. For the remote argument retain the last seven standard periods and the height hypothesis. A separate proof correction accounts for overlapping 21-letter windows. |
| [III](03-finite-templates/verification.md) | T179 | Distinguish the limit set in the ambient space from that in the eventually standard subspace. An optimal eventually standard witness exists for each budget. The claim does not extend to every optimizer. |
| [IV](04-formal-languages/verification.md) | T082, T104, T110, T114, T115, T118 | Restore the streaming assumptions, long-interval cutoffs and the separate budget regimes. For T110 distinguish the zero case from degree `d−1` on residue classes. The specified 10-by-10 minor in T118 has determinant −1. |
| [V](05-entropy-reconstruction/verification.md) | T182, T207, T208, T210 | Check allowed headings, shared observables, short-factor frequencies, phase and endpoint corrections. Bounds for the logarithm of an ambiguity class must be distinguished from bounds for its size. |
| [VI](06-spatial-growth/verification.md) | T219 | Keep the fixed shape and the two-sided limit on the translation ray. An unbounded sequence need not tend to infinity. |
| [VII](07-translation-classification/verification.md) | T006, T032, T038, T039 | The strip argument covers lengths 1 through 10. Keep the box and budget restrictions in recovery and transfer. A placement can be the unique maximizer while several of its cells tie in distance. |
| [VIII](08-inverse-problems/verification.md) | T139, T140, T142, T150, T155, T156, T162, T163 | Check endpoint corrections, exact domains, insertion hypotheses, ordering, both observation sets and the finite-entry assumption. The unsolved minimum can still be three or four. |

## Three additional numerical notes

The earlier comparison also marked three entries for numerical or evidence checks without requesting a statement change.

- T025. For each exact cost from 194 through 198 the listed placement gives the printed entry time. Five placements on the cost-199 ray give entry times 16,896 through 17,312 in steps of 104. For each example the read word, heading, shift and agreement on all future translated reads were checked. These witnesses alone do not prove the upper bounds.
- T218. Setting the number of return laps to one in the general formula gives the printed quadratic entry time and saturation width. The two consecutive window lengths give the stated difference of one. This checks the specialization of the formula.
- T221. The six wake rows agree with the archived logs on node counts, return types, unresolved cases and maximum depth. This review did not rerun those searches.

## Further corrections

- The [handbook](09-verification-handbook/main.pdf) now gives the window hypotheses for the plateau implication. In the 16-cell family, the bad nine-letter starts are 41, 49, 54 and `77 + 104n`. Only the last moves arbitrarily far into the future.
- The [Lean guide](VERIFICATION.md) distinguishes the 28 declarations in the reduced exclusion build from the 109 in the full audit. The four-family theorem is in `FourFamilies.lean`. Its finite tests are in `FourReplay.lean`.
- The [master bibliography](common/master.bib) was reconciled against project sources. Corrected references distinguish Ke's work on clocks and defect bounds, the imfinn sources, and the different profile-counting papers. This was a local source comparison. It did not verify every external publication record online.
- Four illustrations had Chinese labels. Two now use their existing English plates, and two were produced from the trajectory or plotting code. [Regeneration instructions](plates.py) preserve the separate Chinese originals.
- The build uses line breaks for long paths and PDF-safe section titles. The [summary](build-summary.txt) replaces the previous run's console transcripts. The PDFs rebuilt identically on a second run using the same local TeX cache.

## Scope of the checks

The structural check follows TeX inputs and verifies the primary source and English destination of every mapped entry. It also compares 100 triples in Appendix B with [long-law.csv](../research/data/long-law.csv). The 173 regular reproduction commands all exited successfully. All 173 output digests matched the [recorded receipts](../research/review/receipts.tsv). Twenty commands also include a numerical comparison.

The nine-letter suite was compiled with Lean 4.30.0 and replayed with `leanchecker --fresh`. The audit covered 95 distinct declarations across the import closure. The recorded census comparison covered all 29 units. Counting previously archived trajectories is separate from rerunning them.

The following four additional Lean 4.30.0 runs passed fresh replay. Each row counts declarations within its own build. The sets overlap.

| Build | Mode | Audited declarations | Distinct native computation dependencies |
|---|---|---:|---:|
| Exclusion | `kernel` | 28 | 0 |
| Radius | `kernel` | 125 | 0 |
| Joint bounds | `kernel` | 141 | 0 |
| Joint intervals | `intervals` | 57 | 0 |

The [base formalization](../research/formal/check.py) also compiled all 34 modules from source in an empty directory. Its axiom report must be read per declaration. This run used the base compiler script, without a separate fresh replay.

Follow the [commands and trust assumptions](VERIFICATION.md). The exclusion kernel theorem retains hypotheses for the full coverage computation.

The review did not independently reconstruct every mathematical argument, repeat the trillion-step census or rebuild the complete native-dependent exclusion and radius suites. See [verification by claim](VERIFICATION.md) for the applicable trust assumptions.

## Proof comparison

The comparison below covers all 62 proof passages in the submitted compilation that differ from the earlier English sources. Of these, 24 received corrections or clarifications in this pass. Seven had already been revised and 31 stood as submitted. The counts refer to proof passages. They do not count errors, new theorems or independent proofs.

**英文合卷证明校勘 · 2026 年 12 月 15 日**

由群星对照氖猫的英文合卷、[中文专著](../book/highway.pdf)、[早期英文稿](../research/advance/paper/README.md)及相应证明材料。这里核对陈述在证明中的使用、量词、分情形、数值、证书和引用。未将全书重新独立证明，未重跑万亿步普查或全部 Lean 工程。

**怎样确定这 62 段**

`0097552` 和 `0c0a40e` 是本地留存的校勘快照。公开仓库收录的是校订后的文本，可循下表核对原书与定稿。仅凭公开历史无法重算交稿时的差异。

在交稿版 `0097552` 的 `papers/*/sections/*.tex` 中按文件路径、再按出现次序提取完整的 `proof` 环境，包含可选标题。统一换行符后，与 `3df0d56` 的 `research/advance/paper/*.tex` 比较。208 处中有 146 处可在原英文素材中逐字找到，剩余 62 处依次编号 P01–P62。单改引用标签也会入选，例如 P31。正文中的非环境论证不参与这项计数。书中 [233 个编号条目](COVERAGE.md)有另一套编号。

**怎样读校勘结果**

以 `0c0a40e` 为本轮修订前版本。**本轮修订**包括补回推理、改正文字和消除歧义。**前次已修**表示证明正文前次已改，本轮保留。**核对一致**表示交稿的证明正文沿用至今。每段只计一次，两轮均有修改的计入本轮。另有两处随证明调整的前文，分别是 P32 的证书地址和 P46 的公式范围，均计入相应条目。原有 146 处证明本轮未动。

| 卷次与校勘入口 | 段数 | 本轮修订 | 前次已修 | 核对一致 |
|---|---:|---:|---:|---:|
| [第二卷　局部合法性与八位边界](#paper-ii) | 24 | 11 | 2 | 11 |
| [第三卷　有限模板与延迟阈值](#paper-iii) | 6 | 3 | 1 | 2 |
| [第四卷　形式语言与缺陷谱](#paper-iv) | 1 | 0 | 0 | 1 |
| [第五卷　熵与轨迹重构](#paper-v) | 2 | 1 | 0 | 1 |
| [第六卷　空间增长与回撤](#paper-vi) | 2 | 1 | 1 | 0 |
| [第七卷　平移分类与极值](#paper-vii) | 24 | 7 | 3 | 14 |
| [第八卷　逆问题与最少黑格](#paper-viii) | 3 | 1 | 0 | 2 |
| **合计** | **62** | **24** | **7** | **31** |

点击段号可直接查看修订后的英文证明。各段末尾标出依据所在行。代码链接指向对应行，Markdown 链接指向相应小节。第一卷与核验手册没有落入本清单的证明环境。

本轮另行运行了[长射线重放](../research/tools/longlaw.py)、[穿越次序枚举](../research/advance/strips/check_winding.py)、[三乘三掩码证书](../research/advance/compact-eight/check.py)和[有限余项见证](../research/advance/sharp/audit/finite.py)等针对性核验。各段中“核对”包括与既有记录比对，只有注明重跑、复跑或重放的计算才表示本轮执行。

### Paper II

**[第二卷　局部合法性与八位边界](02-local-legality/main.pdf)**　[返回汇总](#proof-comparison)

**[P01　有限黑格下的九位吸引](02-local-legality/sections/02-nine-potential.tex#L55-L57)**　核对一致

有限图的无限路径最终留在一个含环的强连通分量。入分量时势非负且有限，长段总变化的上界含 −63h 及有界余项，排除另两类，余下标准环。

依据见 [local.tex 82–105](../book/src/local.tex#L82-L105)。

**[P02　平移族中不同窗长的统一有界性](02-local-legality/sections/02-nine-potential.tex#L101-L103)**　核对一致

完整轨迹允许每个九位坏窗原位向右延长，故 N₉≤Nₖ。初始质量统一有界，再对每个固定窗长取界，常数可以依赖窗长。

依据见 [local-control.tex 18–50](../book/src/local-control.tex#L18-L50)。

**[P03　稀少缺陷下的词频与黑格增长率](02-local-legality/sections/02-nine-potential.tex#L108-L110)**　核对一致

异常位置和标准整周期块的边界合计占比趋零。每周期 58 个白读、46 个黑读，净增 12，故增长率为 12/104=3/26。

依据见 [local-control.tex 54–60](../book/src/local-control.tex#L54-L60)、[local-potential.tex 92–95](../research/advance/paper/local-potential.tex#L92-L95)。

**[P04　稀疏无限初态的径向条件](02-local-legality/sections/02b-compact-lean.tex#L90-L120)**　核对一致

核对 8,542 个情形的四朝向不等式、192 与 230 的截取范围，以及有限前缀的计费。常数 20,000/114,085=4,000/22,817，分母用半径，未对无限棋盘作势之差。

依据见 [local-compact.tex 75–115](../book/src/local-compact.tex#L75-L115)。

**[P05　十三位二分与有限支撑](02-local-legality/sections/02b-compact-lean.tex#L137-L141)**　本轮修订

核对坏十四位块编码 6678 与 14871 的排除和复现分支。U 每轮位移 (0,−4)，第 4 步首次读到相对格 (2,−2)，早先各轮最低只到 −1。

上轮校正定理名和全称量词，证明中仍把起点写成坏窗之后。明确一百个十三位起点从该坏窗的起点 0 数到 99。补上从 push 的相位 21 前进七步对齐 U，再用新黑格排除无限漂移。

依据见 [MainGuard.lean 8–18](../research/advance/lean/MainGuard.lean#L8-L18)、[Branches13.lean 55–57](../research/advance/lean13/Branches13.lean#L55-L57)、[Branches13.lean 104–119](../research/advance/lean13/Branches13.lean#L104-L119)、[Conflict13.lean 66–85](../research/advance/lean13/Conflict13.lean#L66-L85)、[Main13.lean 25–41](../research/advance/lean13/Main13.lean#L25-L41)、[Finite13.lean 151–164](../research/advance/lean13/Finite13.lean#L151-L164)、[Axis.lean 7–9](../research/advance/lean/Axis.lean#L7-L9)。

**[P06　固定质量的一致入轨界与八位反例](02-local-legality/sections/03b-trees-and-threshold.tex#L99-L135)**　前次已修

分别核对质量门槛、71 位前缀、两个拼接处和末七位重合。前三个九位坏起点固定，只有 77+104n 移动，E=78+104n。否定的是统一界。

上轮补出 9 至 12 位时质量至少为 11 才应用入轨界，更小质量下前提不成立。

依据见 [local-eight.tex 3–44](../book/src/local-eight.tex#L3-L44)。

**[P07　相邻转折的分数约束](02-local-legality/sections/04e-sharp-affine.tex#L123-L146)**　本轮修订

核对左端从第 79 位截取、右端分数、累计计数截至 7 与两个停边界。重跑得到 5,663 个状态及 34,971、24,220、406、255 个终止情形。

交稿用 cap 指代上界检查，容易被读成把超界的分数改小。明写超界状态或延伸直接舍去，不改变实际分数。

依据见 [sharp-affine.tex 113–143](../book/src/sharp-affine.tex#L113-L143)、[third.py 21–75](../research/advance/sharp/third.py#L21-L75)。

**[P08　三段长间隔的压缩排除](02-local-legality/sections/04e-sharp-affine.tex#L162-L172)**　核对一致

切片直径至多 7，把大间隔压到 8，故三个参数各至多 24。无限尾保留 c=b+8。重跑 3,127 组可行前缀，每组七种结尾共 21,889 次，均冲突。

依据见 [sharp-geometry.tex 5–23](../book/src/sharp-geometry.tex#L5-L23)、[third.py 81–122](../research/advance/sharp/third.py#L81-L122)。

**[P09　下降路径的剩余需求](02-local-legality/sections/04e-sharp-affine.tex#L182-L202)**　核对一致

回溯恢复遗留的末色。核对 716 个右停点、k≤2 及剩余量 6−2k。重跑 156,678 个下降状态均未到零，原稿另一个实现的 53,858 个状态按记录比对。

依据见 [sharp-geometry.tex 25–53](../book/src/sharp-geometry.tex#L25-L53)、[descent.py 20–129](../research/advance/sharp/descent.py#L20-L129)。

**[P10　有限缺陷下的次大比值](02-local-legality/sections/04e-sharp-affine.tex#L222-L224)**　核对一致

先用严格直线界排除 K≥20，再核 0 至 19 层和取等见证。最大值仅在 K=10，次大值在 d≤3 时为 d/11，在 d=4 时为 3/8。

依据见 [sharp-geometry.tex 69–75](../book/src/sharp-geometry.tex#L69-L75)、[affine.py 112–151](../research/advance/sharp/affine.py#L112-L151)。

**[P11　合法连续段的窗口换算](02-local-legality/sections/05a-ratio-main.tex#L127-L129)**　核对一致

区分 h=14、14≤j≤20 和 h=21、j≥21。每段只新增最后 min(j−h,g) 个坏起点，保留首段，排除没有后继坏起点的无限尾段。

依据见 [ratio-witness.tex 5–18](../book/src/ratio-witness.tex#L5-L18)、[local-conversion.tex 4–13](../research/advance/paper/local-conversion.tex#L4-L13)。

**[P12　反向图的逐边求和与严格不等式](02-local-legality/sections/05b-ratio-upper-short.tex#L77-L79)**　核对一致

由根势为零逐边累加。严格情形 p>q 且 0<Nₖ<∞，最后一条非零权边若为负就直接降到零下，若为正则用终点严格负势。

依据见 [ratio-upper.tex 66–86](../book/src/ratio-upper.tex#L66-L86)。

**[P13　七周期之后首次偏离的十一格代价](02-local-legality/sections/07a-delay-class.tex#L42-L67)**　本轮修订

对照七个可偏离相位和预算表。十格以内最长 230 步，十一格仅相位 14 的一条分支读满 416 步。最低查询高度 −16，未触及舍弃的前史。

交稿把原有前史一概写得比 −22 还低，未区分 k=0 的情形。分别给出舍弃周期的上界 −22 与原前史的严格界 −20−4k，并写明首次强制读黑已计入预算。

依据见 [delay.tex 30–61](../book/src/delay.tex#L30-L61)、[README.md 70–96](../research/advance/eight-general/README.md#3从标准周期偏离的局部证明)、[check.txt 5–16](../research/advance/eight-general/check.txt#L5-L16)。

**[P14　十六格全分类的叶子去重与参数延拓](02-local-legality/sections/07a-delay-class.tex#L71-L77)**　本轮修订

核对深度 1437、21626 个可延拓叶和唯一五格叶 PW⁷。剔除 n=0 至 6 的七个参数例后余 21619 项。n≥7 依赖七周期引理的平移不变性。

交稿写成检验 n=0 至 7 即确认所有 n≥7 的固定相对位置，略去推广依据。把有限检验与任意 n 的推论分开，并说明移动坐标下同一棵扰动树给出十一格，加上前缀五格恰为十六格。

依据见 [delay.tex 9–28](../book/src/delay.tex#L9-L28)、[delay.tex 63–73](../book/src/delay.tex#L63-L73)、[README.md 98–110](../research/advance/eight-general/README.md#4有限树与完整性)、[budget.txt 1–18](../research/advance/eight-general/budget.txt#L1-L18)、[check.txt 17–30](../research/advance/eight-general/check.txt#L17-L30)。

**[P15　迟到偏离的分级费用与取等族](02-local-legality/sections/07a-delay-class.tex#L107-L127)**　本轮修订

核对八档纪录高度、花第 q 格之前的查询下界及相邻计费区间不交。对 nᵢ≥6 的构造核对最小质量 5+11k、九位缺陷数 3+k 和入轨时刻 64+104Σnᵢ+14k。

交稿笼统称所有访问及颜色一致，未区分未访格，取等处略去资格与接缝计数细节。说明未访格可另取白来免费接尾，移动后的已访部分仍一致。补出 Y₁₁ 纪录条件、每个插入点的一次九位缺陷，以及末七位匹配而末八位不匹配所给的入轨偏移。

依据见 [delay.tex 75–120](../book/src/delay.tex#L75-L120)、[RECORDS.md 20–58](../research/advance/eight-general/RECORDS.md#1一次偏离要用多少个新黑格)、[check.txt 13–16](../research/advance/eight-general/check.txt#L13-L16)。

**[P16　最终标准子空间的导集与十六格唯一聚点](02-local-legality/sections/07a-delay-class.tex#L141-L143)**　本轮修订

核对前缀收敛下远处新增十一格的必要性与可达性、Uₘ 的迭代导集和阈值五。一般 Kₘ 的结论只涉及与 Uₘ 的交，十六格时才利用全分类。

交稿已有导集等式，证明末尾省去由五格阈值推出秩和唯一聚点的特化步骤。补出 Uⱼ 在 j<5 时为空、j≥5 时非空，以及 K₁₆=U₁₆ 和 K₁₆′=U₅={PW^∞}。

依据见 [delay.tex 122–135](../book/src/delay.tex#L122-L135)、[delay.tex 9–26](../book/src/delay.tex#L9-L26)、[RECORDS.md 60–75](../research/advance/eight-general/RECORDS.md#3删去孤立点的精确层数)。

**[P17　长重访与双切口分割](02-local-legality/sections/07b-delay-front-active.tex#L23-L37)**　核对一致

核对黑色长重访给出非法 117 位窗、长重访数不超过 N₁₁₇ 的对应。比对两处切口例外区间、间距 108 与各段至多 17 项的计数，有限段上界适用于可实现的有限词，一致有界的等价结论要求初始黑格数一致有界。

依据见 [delay-front.tex 3–32](../book/src/delay-front.tex#L3-L32)、[RETURNS.md 43–57](../research/advance/eight-general/RETURNS.md#2一般有限词的定量分割)、[check.txt 1–4](../research/advance/eight-general/check.txt#L1-L4)、[local-potential.tex 66–88](../research/advance/paper/local-potential.tex#L66-L88)。

**[P18　新纪录间的速度界与坏标记分组](02-local-legality/sections/07b-delay-front-active.tex#L69-L85)**　本轮修订

核对 T≤E 的有限前缀条件、相位 55 的排除、316 个其余候选头、相邻 U 与 U,V,U 的时间下界 118 和 208，以及 q≤13+15n、g≤3n+1。

交稿将相位 55 和其余候选混作筛选结果，省去三角形检验的适用条件及分组依据。上轮只在本段外修正纪录前的入格位置。补出纪录奇偶、三角形所在高度与合法前后缀、相位 55 的处理次序和局部高度 2 的首次到达条件。按时间和高度各至多删一个区间，再按间隙切分，解释组数上界。

依据见 [delay-front.tex 63–88](../book/src/delay-front.tex#L63-L88)、[SPEED.md 25–57](../research/advance/compact-eight/SPEED.md#2-a-test-between-consecutive-records)、[SPEED.md 67–85](../research/advance/compact-eight/SPEED.md#3-from-spacing-to-the-bound)、[front_check.py 172–189](../research/advance/compact-eight/front_check.py#L172-L189)。

**[P19　二十一位坏窗的起点分配与二次逃逸](02-local-legality/sections/07b-delay-front-active.tex#L112-L118)**　前次已修

对照失配前长度 L 的两种分配。L<20 取起点 a，L≥20 取 a+L−20。所需的是起点互异。末段允许被截断，长段另用 624 和 728 步界处理。

交稿把不同起点加强为坏窗互不重叠，并笼统限制末段长度。上轮已恢复原稿的分情形论证和末段处理。

依据见 [normal-time.tex 12–85](../book/src/normal-time.tex#L12-L85)、[normal-time.tex 96–105](../book/src/normal-time.tex#L96-L105)、[ESCAPE.md 30–65](../research/advance/compact-eight/ESCAPE.md#how-a-failed-standard-prediction-constrains-the-box)、[ESCAPE.md 75–97](../research/advance/compact-eight/ESCAPE.md#consequences-for-shorter-windows)。

**[P20　二十八个活动黑格的充分条件](02-local-legality/sections/07b-delay-front-active.tex#L128-L148)**　本轮修订

核对 μ₉=μ₀+4+k 给出的 24 格预算、262364 个外部掩码、7242 个初始头和筛余 316 个。原记录的 6449 个任务覆盖预算 24，独立不分片记录只到 23。

交稿只叙述外部掩码闭包，回溯时未明确实际检查的是按格点和朝向索引的读取前内部状态。补明晚期纪录满足局部检验条件，区分进出三角形与内部读取前两类掩码，并交代放宽不同平移的一致性为何不漏解，以及余量小于或等于 11 时的两种收叶理由。

依据见 [delay-active.tex 5–26](../book/src/delay-active.tex#L5-L26)、[FRONTIER.md 17–64](../research/advance/compact-eight/FRONTIER.md#1-the-record-section)、[FRONTIER.md 89–101](../research/advance/compact-eight/FRONTIER.md#4-reproduction)、[front_check.py 39–100](../research/advance/compact-eight/front_check.py#L39-L100)。

**[P21　六十一格以内向平移周期反例的归约](02-local-legality/sections/07b-delay-front-active.tex#L164-L196)**　本轮修订

对照每个固定切口的极限费用、双向标准段的 116 步前访、22+q 的计费、反向段 q≥15 与小反向段的 14 格。核对相邻连接段的计费条件、重叠带排除和最终 71>61。

交稿把平移近似窗口写成将原单向词移到其首个缺陷，且把双向标准词的前访性质直接用于单向射线。还把强制步合并写成分片，略去带重叠的若干前提。区分极限与近似窗口，补逐切口扣费、双向前访的适用范围、相邻缺陷簇抽取和两端延长。说明余量与反向掩码、强制步合并、中心奇偶及只有发生早期接触时才需要的三带共同内段。

依据见 [delay-active.tex 28–82](../book/src/delay-active.tex#L28-L82)、[ACTIVE.md 18–39](../research/advance/compact-eight/ACTIVE.md#1-late-defects-at-a-minimal-counterexample-budget)、[ACTIVE.md 50–100](../research/advance/compact-eight/ACTIVE.md#charges-for-several-connections)、[ACTIVE.md 121–158](../research/advance/compact-eight/ACTIVE.md#5-verification-of-finite-connections-through-19-imports)、[ACTIVE.md 161–174](../research/advance/compact-eight/ACTIVE.md#6-up-to-four-imports-left-after-a-reversal)、[turns.c 87–125](../research/advance/compact-eight/turns.c#L87-L125)。

**[P22　十步周期排除任意局部形状的统一下降](02-local-legality/sections/07c-add14-barriers.tex#L43-L61)**　核对一致

核对十步词 0111100001、位移 (1,1)、前后端场相差两行和第二起相对棋盘奇偶的反转。两相位的变化量互为相反数，每个 N 可另选有限棋盘，至少给出 N−1 个完整坏九位窗。

依据见 [add14.tex 19–63](../book/src/add14.tex#L19-L63)、[check.py 119–135](../research/advance/compact-eight/check.py#L119-L135)。

**[P23　三乘三方块增长障碍的整数证书](02-local-legality/sections/07c-add14-barriers.tex#L65-L112)**　本轮修订

核对四朝向平均、半转归并后 271 列、218 个图形类与 205 条带。按脚本对照 4a、−2a、a 的限制操作和逐列复核步骤，区分生成候选权重与验证恒等式。

交稿把保留角上的二乘二子块写成删角，省略了第一个代表元占最低位。上轮只修复证书路径。明确各删一条边行和一条边列得到二乘二角块，补未访类位序、四朝向和正九位缺陷条件，并区分候选权重计算和逐列核对。

依据见 [add14.tex 65–114](../book/src/add14.tex#L65-L114)、[check.py 73–108](../research/advance/compact-eight/check.py#L73-L108)、[check.py 138–205](../research/advance/compact-eight/check.py#L138-L205)。

**[P24　有限读词的最小加法余项](02-local-legality/sections/A02-endpoints.tex#L22-L55)**　本轮修订

区分完整坏段和无法向后计费的最后一段。重跑三条有限见证及十七格长族，核对余项峰值 50、尾部 3 和 E=104n+548。

上轮仅调整证据路径排版，交稿把 548 步的起点误放在短词 b 结束后。548 步含 b 的 23 位，记录结束后还剩 525 步。补回 c=0、末段计费、例外间距、14 至 20 位取等及远处周期不影响后续的高度界。

依据见 [sharp-finite.tex 34–84](../book/src/sharp-finite.tex#L34-L84)、[local-endpoints.tex 22–42](../research/advance/paper/local-endpoints.tex#L22-L42)、[finite.py 112–151](../research/advance/sharp/audit/finite.py#L112-L151)。


### Paper III

**[第三卷　有限模板与延迟阈值](03-finite-templates/main.pdf)**　[返回汇总](#proof-comparison)

**[P25　双向穿越的整周期增删](03-finite-templates/sections/02-cuts-gaps.tex#L50-L85)**　核对一致

截面两侧标记相隔至少 25 层，有限穿越至少 125 步，删一周仍有 21 步。核对正反向访问偏移 104q、104(j−q)、删减时两侧来源及端点界。无限段只需检查起点。跨缝窗口保留两端各 20 位，坏起点仍在标记前两步。

依据见 [normal.tex 48–84](../book/src/normal.tex#L48-L84)、[normal.tex 88–161](../book/src/normal.tex#L88-L161)。

**[P26　有限前缀的扩框量与二次时间界](03-finite-templates/sections/04-prefix-radius.tex#L15-L39)**　本轮修订

前 L 个匹配读位内的首访黑格与第 L 个偏移处的失配格分开计入 H。116 步回访界只用于前者。核对 624、728 的缩周期条件，八个频数与脚本断言逐项一致。每个未完成匹配可分到不同坏起点，亏额上界 237、580 与末端修正 624 一致。

交稿将“这 L 步中”译为整个段内，前文又将失配点包括在段内，后文的 116 步界容易误涵盖实际首读黑的远端失配点。限定首访黑格取自 L 个匹配读位，明确失配格在 H 中单列，恢复删去和加回末周期时两类格点的区别。

依据见 [normal-time.tex 8–86](../book/src/normal-time.tex#L8-L86)、[escape.py 43–102](../research/advance/compact-eight/escape.py#L43-L102)。

**[P27　成功初态的线性半径覆盖](03-finite-templates/sections/05-dichotomy.tex#L13-L24)**　本轮修订

加强截面上界 b−8 和外侧标记下界 c+18，缩短四层后仍满足原条件。正负两侧合计每组至多排除 35+r−l 个候选，l<7 时另用 2(r+2)。每轴至多 m 个间距，给出 18m+⌊35A/8⌋。

交稿把除法所得上界简写为比值 35/8，末句 filtered out 易解作删去目标集。写清比值不超过 (35+r−l)/(8+r−l)≤35/8，并明确 k>21 时保留满足 N_k≤B 的扩展初态。

依据见 [normal-clip.tex 7–46](../book/src/normal-clip.tex#L7-L46)、[normal.tex 187–197](../book/src/normal.tex#L187-L197)、[normal-time.tex 129–138](../book/src/normal-time.tex#L129-L138)。

**[P28　最大缺陷数的最终仿射性](03-finite-templates/sections/05-dichotomy.tex#L67-L79)**　核对一致

k>21 时先把参数拆成有限取值与 q≥k 的区间，吸收下端点后同时取 ⌈r/104⌉ 即饱和。核对斜率是受影响的有限极大匹配数，不能按物理间距计数。最大值见证半径及 k≤21 时略去 k 的条件齐全。

依据见 [normal-clip.tex 128–158](../book/src/normal-clip.tex#L128-L158)、[normal-form.tex 52–61](../book/src/normal-form.tex#L52-L61)、[normal-form.tex 73–94](../book/src/normal-form.tex#L73-L94)。

**[P29　仿射移动初态的射线二分](03-finite-templates/sections/05-dichotomy.tex#L90-L92)**　本轮修订

模四子列上秩序与余数最终固定。若某无界子列满足 N₉=o(n)，固定质量下 N₂₁=o(n)，每个增长间距终能留出截面。否则正线性下界由较长窗口继承。整图每步平移 (±2,±2) 时两轴余数不变。

交稿把可用截面阈值写成 15+C，未指明此处是随初态变化的截面排除数，与命题第二种情形的常数 C 同名。永久重合的点每组只保留一个。改用截面排除数的显式上界 ⌊31N₂₁/8⌋=o(n)，注明公式来源并恢复足够条件 ≥15+⌊31N₂₁/8⌋。

依据见 [normal-clip.tex 160–181](../book/src/normal-clip.tex#L160-L181)、[normal.tex 165–170](../book/src/normal.tex#L165-L170)、[normal.tex 199–202](../book/src/normal.tex#L199-L202)、[local-control.tex 18–24](../book/src/local-control.tex#L18-L24)、[normal-form.tex 73–85](../book/src/normal-form.tex#L73-L85)。

**[P30　最终标准词子空间中的导集预算](03-finite-templates/sections/06b-rank-finite-seams.tex#L53-L57)**　前次已修

首次偏离必须耗用新的首访黑格。沿子列固定 t=min(11,u_j) 得质量和窗口预算下界，反向利用远处桥构造聚点。导集对有限并可逐项迭代。保留最小预算只要求每档至少有一个最终标准见证，且 k=7、8 的迭代仍限于指定子空间。

交稿称所有达到 b_k 的见证都最终标准，量词过强。上轮已改为每档存在一个达到最小值的最终标准见证，明确桥成本及最多新增 t 格。

依据见 [rank.tex 80–109](../book/src/rank.tex#L80-L109)、[rank-seams.tex 23–31](../book/src/rank-seams.tex#L23-L31)、[rank-seams.tex 33–58](../book/src/rank-seams.tex#L33-L58)。


### Paper IV

**[第四卷　形式语言与缺陷谱](04-formal-languages/main.pdf)**　[返回汇总](#proof-comparison)

**[P31　长标准区间的首次偏离代价](04-formal-languages/sections/profiles-budget.tex#L15-L26)**　核对一致

原英文稿与合卷的差别为节标签重命名。14 至 21 位八行树规模与存档逐项一致，幸存分支为相位 14 和 256 位标准前缀。k>21 时增加 k−21 个更早的坏起点，等号区间为 t−k+1 至 t−8。L−19 足以分开各收费区间。

依据见 [profiles-budget.tex 5–26](../research/advance/paper/profiles-budget.tex#L5-L26)、[price.py 78–102](../research/advance/profiles/price.py#L78-L102)、[price.txt 4–11](../research/advance/profiles/price.txt#L4-L11)。


### Paper V

**[第五卷　熵与轨迹重构](05-entropy-reconstruction/main.pdf)**　[返回汇总](#proof-comparison)

**[P32　跨旧带返回周期的逐行检验](05-entropy-reconstruction/sections/05a-link-main.tex#L72-L92)**　本轮修订

表按 0、1≤i≤h、h+1、h+2 编号。h=1 时中间类只含 i=1，对应 91+12 至 91+23 行。核对按 F 模 24 分组、同格访问次序、五个短段行范围及额外 B₁、G₁ 的循环贡献 (1,5)、(0,5)。

原书“第二组”在零起始编号下为 i=1，交稿误作 group 2，实际落到 h+1 类。原始词和掩码文件目录也误指 research/advance/link/。改为 h=1 时第二组 i=1 并给出基准行 103 至 114，修正 seven-pieces.txt 所在目录为 research/advance/five-other/narrow/cycles/。

依据见 [link.tex 43–92](../book/src/link.tex#L43-L92)、[seven-pieces.txt 1–3](../research/advance/five-other/narrow/cycles/seven-pieces.txt#L1-L3)、[seven.py 67–96](../research/advance/five-other/narrow/cycles/seven.py#L67-L96)、[ten.py 61–87](../research/advance/five-other/narrow/cycles/ten.py#L61-L87)、[ten-check.txt 1–9](../research/advance/five-other/narrow/cycles/ten-check.txt#L1-L9)。

**[P33　等子词频数的弱分拆族](05-entropy-reconstruction/sections/05b-link-plan-words.tex#L148-L160)**　核对一致

两类三元组总和、位置加权和与逐项奇偶性相同，截断周也含全部逆向块。辅助弧编号差至少 12a+1，代入三段长度公式均达到 46a+2。两位伸缩只添各一相位的交替窗，总长 J 和可变连接词数固定，故带重叠的短词频数相同。

依据见 [link-words.tex 3–18](../book/src/link-words.tex#L3-L18)、[link-plan.tex 14–32](../book/src/link-plan.tex#L14-L32)、[link-plan.tex 39–49](../book/src/link-plan.tex#L39-L49)、[link-count.tex 23–30](../book/src/link-count.tex#L23-L30)、[link-count.tex 63–79](../book/src/link-count.tex#L63-L79)。


### Paper VI

**[第六卷　空间增长与回撤](06-spatial-growth/main.pdf)**　[返回汇总](#proof-comparison)

**[P34　刚性平移射线的两端局部极限三分](06-spatial-growth/sections/03a-wakes-cross-narrow.tex#L25-L43)**　前次已修

核对两端向内高度和 4n、11 行旧带实黑边界与首次失配 104n+γ。非标准端点沿任意长前缀使用原有限初态质量的九位控制。无限跨越时每次失配贡献不同的坏 21 位窗。五位预算子列只约束足够晚的转接及两侧各四位。

交稿末次失配与入轨的起算点不清。上轮已区分 k=0、从失配位立即标准及正偏移后入轨，补明回延至多 19 位且长度固定，定理明确三类互斥。

依据见 [wakes.tex 5–42](../book/src/wakes.tex#L5-L42)、[local-control.tex 18–24](../book/src/local-control.tex#L18-L24)、[turns-cycle.tex 5–17](../research/advance/paper/turns-cycle.tex#L5-L17)。

**[P35　旧带横宽与回撤的纪录闭合](06-spatial-growth/sections/03b-wakes-record.tex#L17-L33)**　本轮修订

核对正向周期尾条件、十二步反走、旧带行掩码可补全性和 b=min(B₀,S−h)。六组归档节点、W/V 命中数、深度与表格一致，保护深度 2048，未决和其他循环均为零。前三组为既往重跑、后三组为存档，本次只对照记录。

交稿写成比较全部已存数据，未说明旧纪录可能多存几层。另把扫描起点误作最左已观测行再向左十行。上轮只调整两处来源路径的排版。按 wake.cpp 第 233–240 行明确只比较后次纪录所需的 b 层、D 及高度模四。说明永久重复用于假定真实存在的周期尾。按 fits 的实际循环将行扫描起点改为固定下界 −H₀ 再往左十行，允许末带越过右界。

依据见 [wakes-record.tex 3–38](../book/src/wakes-record.tex#L3-L38)、[wake.cpp 100–174](../research/advance/wakes/wake.cpp#L100-L174)、[wake.cpp 227–250](../research/advance/wakes/wake.cpp#L227-L250)、[wake.cpp 294–302](../research/advance/wakes/wake.cpp#L294-L302)、[README.md 7–38](../research/advance/wakes/README.md#对照表)、[AUDIT.md 47–59](../research/review/AUDIT.md#四审计修订)。


### Paper VII

**[第七卷　平移分类与极值](07-translation-classification/main.pdf)**　[返回汇总](#proof-comparison)

**[P36　复制条带和最早入轨时刻](07-translation-classification/sections/01-core-translation.tex#L148-L184)**　核对一致

逐次按穿越序号接合。唯一从未标记到周期的过渡在带外，故最早入轨不提前。历史含实长，时刻零附近不计未满窗口，直接增量式仅到十位。

依据见 [proof.tex 114–132](../book/src/proof.tex#L114-L132)、[translation.tex 241–278](../research/advance/paper/translation.tex#L241-L278)。

**[P37　步幅十的必要性](07-translation-classification/sections/01-core-translation.tex#L412-L425)**　前次已修

同一长度 10p 上两种步进给出 10a=pL。五位用互素性，另两项比较余类 0 与 5 的差 1,228、−735，排除五的奇数倍。

上轮将固定表号改成指向十个余类数据表的交叉引用。

依据见 [families.tex 265–274](../book/src/families.tex#L265-L274)。

**[P38　长射线上的四段增长匹配](07-translation-classification/sections/01-core-translation.tex#L601-L626)**　核对一致

十个余类各七个摆放重放通过。以 t=5 为归纳起点。四段标准匹配每次各增 1,040 位，G 的 45 位阻断保留，j=2 另有固定 241 位。

依据见 [extrema.tex 89–105](../book/src/extrema.tex#L89-L105)、[longlaw.py 90–165](../research/tools/longlaw.py#L90-L165)、[longlaw.py 270–297](../research/tools/longlaw.py#L270-L297)。

**[P39　首次接触概率与依概率收敛](07-translation-classification/sections/01-core-translation.tex#L780-L790)**　本轮修订

未细分射线共 1,832,960 条，每条贡献 R/2+O(1)。分母为 57,856(2R+1)²，化简得主项 895/(226R)。

交稿说整个轨道与全白轨道重合，容易把从未读到的黑格也算在内。将重合对象限定为路径和读序列，足以得到 E=9977。

依据见 [random.tex 9–22](../book/src/random.tex#L9-L22)。

**[P40　入轨时间的各阶矩](07-translation-classification/sections/01-core-translation.tex#L826-L844)**　核对一致

长射线系数为 6912/10，十个余类只带来有界误差。幂和除以样本量后误差为 O(Rᵖ⁻²)，常数允许依赖固定的 p。一、二阶分母分别为 32M、96M，方差另扣有界的均值偏移平方。

依据见 [random.tex 32–58](../book/src/random.tex#L32-L58)。

**[P41　有限词的物理可行性](07-translation-classification/sections/01b-model-add3.tex#L115-L124)**　本轮修订

同格的相继读取因翻色而交替。按首读设色后，逐步归纳得到给定读词及所需转向。

交稿用所有到过的格子定义初色，末次移动到达的格子未必有读数。把赋色域明确为 0≤t<m 的读取位置。终点 pₘ 没有新的读色要求。

依据见 [model.tex 77–82](../book/src/model.tex#L77-L82)。

**[P42　唯一可实现的五位禁词](07-translation-classification/sections/01b-model-add3.tex#L130-L145)**　核对一致

逐相位核对 16 个四位词和五个缺失的五位词。四个闭方形读词首尾同色，违背翻色。01010 沿楼梯路径可实现，重叠出现分别计数。

依据见 [model.tex 84–96](../book/src/model.tex#L84-L96)。

**[P43　永久周期的同步延拓](07-translation-classification/sections/01b-model-add3.tex#L190-L204)**　核对一致

核对比较方向 A(z)=B(z+d)。块内即使重访也成对翻色。下一块所需区域 U+d 包含在 U 内，朝向与位移保持，故逐块延拓。

依据见 [proof.tex 9–29](../book/src/proof.tex#L9-L29)。

**[P44　平移族上缺陷有界的充要条件](07-translation-classification/sections/01b-model-add3.tex#L253-L263)**　核对一致

固定 r，正循环贡献使一支最终按正整数增长。反向必须合并所有分支的有限前段、最终常数、单独认证的摆放和未接触时的全白基准。

依据见 [proof.tex 175–181](../book/src/proof.tex#L175-L181)。

**[P45　按循环个数枚举穿越次序](07-translation-classification/sections/01b-model-add3.tex#L299-L331)**　核对一致

固定首段符号，广度优先树给出 T=x(1+T²)，相邻符号交替。核对递推边界、奇偶限制及二项差求和。重跑每侧 1 至 17 次穿越的 26,365 种时序。

依据见 [add3.tex 3–32](../book/src/add3.tex#L3-L32)。

**[P46　分支计数的统一插入公式](07-translation-classification/sections/03b-add6-budget-cutoff.tex#L47-L93)**　本轮修订

核对有序副本的完整区间、长支余类 7 的独立首点、余类 2 的固定 241 位匹配，以及普通支 4 个新高相位与 D≤3。0 至 5 级对比要跟踪同一组 p 个匹配，才能把有限核查接到插入归纳。

交稿说每步有 p 项增长，略去原书明确核对的固定下标及入轨增量。补回自第 0 级保持同一组下标和总增量 104p，明确接缝不共用匹配。把段首逐匹配扣除限定于 r≥20，较短窗口仍按原证明另查。

依据见 [budget.tex 36–79](../book/src/budget.tex#L36-L79)、[STRIPS.md 77–92](../research/advance/strips/STRIPS.md#matching-intervals-and-exact-formulas)。

**[P47　十位计数的两个永久阈值](07-translation-classification/sections/03b-add6-budget-cutoff.tex#L161-L169)**　本轮修订

对照阻碍区间及并列检验。成本 279 的 BD9F 在预算 280 得 7701，超过 7697。复跑 verify.py、exact.py，预算上限和等式约束阈值分别为 281、280。

交稿把正增量分支之外的最大成本写成了“最大非正成本 8630”。改为正增量分支以外的最大成本 8630，并保留以上只剩正增量分支的推论。

依据见 [budget.tex 19–32](../book/src/budget.tex#L19-L32)、[budget-rest.tex 78–112](../book/src/budget-rest.tex#L78-L112)、[exact.py 38–61](../research/advance/budget/exact.py#L38-L61)。

**[P48　入轨时间从有限到无界的预算分界](07-translation-classification/sections/03b-add6-budget-cutoff.tex#L245-L291)**　核对一致

从 counts.csv.gz 重计低于 199 的孤立点 48,515,337 个、成本 199 的普通支 9,713 条。由 onset-bins.csv.gz 和 onset-frontier.csv 核对末六组、91 个新纪录及唯一最优 1413。E19E 的增量为 104，成本不变。

依据见 [add6.tex 5–52](../book/src/add6.tex#L5-L52)、[onset-thresholds.json 1–13](../research/advance/budget/data/onset-thresholds.json#L1-L13)。

**[P49　删除首名后的次优摆放](07-translation-classification/sections/03b-add6-budget-cutoff.tex#L336-L373)**　本轮修订

核对沿本支退一级与 1437 的逐项损失，长支差额随级数增长。复跑 stability.py，稳定分差为 3、15、11、36、47，BD9F 的三次例外为 (7,282)、(9,284)、(10,281)，并列数均为 1。

交稿把前三类有限分值对手简称作“非正竞争者”，易误解成分值非正。将界的适用对象直接指回刚列明的孤立点、普通支和全白轨迹。

依据见 [add6.tex 54–100](../book/src/add6.tex#L54-L100)、[stability.py 29–115](../research/advance/budget/stability.py#L29-L115)、[stability.csv 1–9](../research/advance/budget/data/stability.csv#L1-L9)。

**[P50　固定窗长的最小斜率和最小截距](07-translation-classification/sections/04-envelope.tex#L20-L39)**　核对一致

旧英文把两条结果合在一段，此处提取前半。核对 X_B 强制斜率、按成本保留上界的方向与 p=0 至 6 的截距。复跑 support.py，实数交点 (982+21103)/3 排除了斜率 1、2 和正增量支的候选。

依据见 [budget-affine.tex 5–40](../book/src/budget-affine.tex#L5-L40)、[tr-envelope.tex 6–44](../research/advance/paper/tr-envelope.tex#L6-L44)、[support.py 79–109](../research/advance/global/support.py#L79-L109)。

**[P51　统一线性不等式及唯一等号](07-translation-classification/sections/04-envelope.tex#L50-L66)**　核对一致

核对 Γ_r−6r 在 41 至 46 位达到 559，100 位以后至多 382，CEEB 的六项计数逐一满足等号。support.py 验证成本至少 4 的保留记录至少落后 156。另核低成本枚举与两条极限射线分别锁定系数。

依据见 [budget-affine.tex 42–74](../book/src/budget-affine.tex#L42-L74)、[tr-envelope.tex 46–53](../research/advance/paper/tr-envelope.tex#L46-L53)、[support.py 110–123](../research/advance/global/support.py#L110-L123)。

**[P52　逐窗上侧误差与两次换位](07-translation-classification/sections/05c-addD-per-window.tex#L48-L72)**　本轮修订

复跑 check_remainder.py，确认 0CA3 与 B2F3 在 16/17、3291/3292 位换位。核对两个半径、206 个活跃锚点排并列的范围，以及 R 增加时长支项严格上升。

交稿沿用原书的单调性论证，未展开为什么半径固定后所有更大的预算仍取等。补明 R=ρ、B≥f 时 a=ρ/2、b*=ρ/20、p_B=6，因而 F 不变，原最优摆放仍可行。

依据见 [addD.tex 5–40](../book/src/addD.tex#L5-L40)、[joint.tex 92–104](../book/src/joint.tex#L92-L104)、[joint.tex 115–124](../book/src/joint.tex#L115-L124)、[check_remainder.py 65–149](../research/advance/remainder/check_remainder.py#L65-L149)。

**[P53　最大下侧损失的全部取等参数](07-translation-classification/sections/05c-addD-per-window.tex#L405-L434)**　核对一致

核对 b*−q=2594/63 排除半径截断，五、六循环排除 K<432，预算先截断时短支两项均高于 H_K。用 check_remainder.py 核对 (27227,8644,449462) 及两类并列。模 6 与 Y>P 排除了同时并列。

依据见 [addD.tex 245–274](../book/src/addD.tex#L245-L274)、[joint.tex 126–145](../book/src/joint.tex#L126-L145)、[check_remainder.py 150–191](../research/advance/remainder/check_remainder.py#L150-L191)。

**[P54　高成本反演与十八位半射线](07-translation-classification/sections/06-inverse.tex#L36-L113)**　前次已修

复跑 high.py、lanes.py。3795 处四摆放给出六对同词例外。八个成本共 16 对同入轨时间，其余十对由 N6 区分。核对 139 条普通支吸收 3063 个前置点、18 位最短性和 11 位永久碰撞。

交稿以 3795 起列清单时误称已在证明该处的充分性。上轮区分纳入检查的 3795 和结论起点 3796，改用动态图号及普通支命题引用。

依据见 [inverse.tex 13–65](../book/src/inverse.tex#L13-L65)、[inverse.tex 86–100](../book/src/inverse.tex#L86-L100)、[HIGH.md 97–106](../research/advance/budget/HIGH.md#why-length-18-suffices-up-to-a-half-ray)、[lane-laws.csv 1–15](../research/advance/budget/data/lane-laws.csv#L1-L15)。

**[P55　三类图形并集的四项极值与反演](07-translation-classification/sections/07-exact.tex#L131-L185)**　前次已修

核对新增 06D9 只在成本 8255 出现，余数 2 排除长支，短支第 12 位最低分 521864 已超过该点 E=292744。核对 453A 的锚点及偏移、六个例外、长支距离上界和 8011 处的无界性。

交稿把最优摆放唯一写成各距离的最佳格子也唯一。上轮补明 (0,2) 与 (0,1) 同取无穷范数最大值，(1,0) 与 (0,1) 同取一范数最大值，并补长支显式上界。

依据见 [extension-tests.tex 15–45](../book/src/extension-tests.tex#L15-L45)、[inverse.tex 71–100](../book/src/inverse.tex#L71-L100)、[add7.tex 15–41](../book/src/add7.tex#L15-L41)。

**[P56　下侧等号的半径区间](07-translation-classification/sections/07b-joint-add7-random.tex#L98-L139)**　核对一致

核对 K≥432、上取整 1040K+182 和六项有序前缀和。两种分支将 Y 或 U 的条件化为半径上界，分别由 n、m 的奇偶取整产生 141、142。令窗长趋于无穷所得模 8 余数 4 与 0 排除入轨时间并列。

依据见 [joint-interval.tex 1–54](../book/src/joint-interval.tex#L1-L54)、[addD.tex 247–270](../book/src/addD.tex#L247-L270)。

**[P57　并列窗长数的最小最终步长](07-translation-classification/sections/07b-joint-add7-random.tex#L159-L204)**　核对一致

核对半径成对出现，按六个折点排除四种模数情况与 j=4。对 K=432 至 872 代入两条模 624 方程和短支模 116 条件，核得 457 处跃升 365、从 458 起跃升 364。检查最小性分别由 29 和 13 的整除条件给出。

依据见 [joint-interval.tex 52–89](../book/src/joint-interval.tex#L52-L89)。

**[P58　二十八个端点的最小适用范围](07-translation-classification/sections/07b-joint-add7-random.tex#L243-L291)**　本轮修订

复跑 check_corners.py，27,032 条代表记录、两个阻碍摆放和各起始对通过。核对 T=72588 的两侧估计、预算 3822、半径 1663 以及 8884/8886、15448 处阻碍。区分仅恢复值与恢复全部并列者。

交稿中 6E3E 的半径只列在括号内，“非正最大值”未指明比较集合。低预算交点比较与 22 至 103 位共用上界略写。显式限定 8885、8887 两个半径门槛和比较集合。说明固定预算 3823 作交点比较，另从普通支到 672 位计数不变推出 320197 上界，低于 324017。

依据见 [joint-rest.tex 26–64](../book/src/joint-rest.tex#L26-L64)、[budget-rest.tex 12–50](../book/src/budget-rest.tex#L12-L50)、[budget.tex 83–105](../book/src/budget.tex#L83-L105)、[check_corners.py 49–94](../research/advance/strips/check_corners.py#L49-L94)。

**[P59　十七条短支的完整排名](07-translation-classification/sections/07b-joint-add7-random.tex#L385-L415)**　核对一致

复跑 inverse.py。逐窗核对 99 列的两次局部换序、成本 8110 的最小领先 21436、8605 的六位反超 353。第 13、14 行在两个折点 −47292 与 −46010 之间相交于 −47114，有限成本纤维最终与按 E 排序一致。

依据见 [add7.tex 1–55](../book/src/add7.tex#L1-L55)、[inverse.tex 71–100](../book/src/inverse.tex#L71-L100)、[inverse.py 325–386](../research/advance/budget/inverse.py#L325-L386)。


### Paper VIII

**[第八卷　逆问题与最少黑格](08-inverse-problems/main.pdf)**　[返回汇总](#proof-comparison)

**[P60　已定位置历史的唯一来源分解](08-inverse-problems/sections/03-cascade-full.tex#L639-L641)**　核对一致

逐项核对从空场归纳、强制供应者、其余分量避开访问域与 W 无黑输入的特例。交稿补引已有的 ca:forced 逆向结论，适用于指定位置且子先于父的顺序。旧稿已列 23 棵树共 158 种合法次序。

依据见 [cascade.tex 343–361](../book/src/cascade.tex#L343-L361)、[cascade.tex 631–658](../research/advance/paper/cascade.tex#L631-L658)。

**[P61　二十二个观测与整数核歧义界](08-inverse-problems/sections/03-cascade-full.tex#L963-L971)**　核对一致

核对三组模行列式、扣除 18720n 的条件及少于 22 个有理线性观测时的整数核。ca:kernel 仅使用前文已证的第二组矩阵非奇异性，故交叉引用不循环。正负两侧消耗 4698 和 4709 个标准叶子，给出可达的 1+⌊n/4709⌋ 上界。

依据见 [cascade.tex 469–493](../book/src/cascade.tex#L469-L493)、[cascade.tex 969–984](../research/advance/paper/cascade.tex#L969-L984)、[cascade.tex 988–1013](../research/advance/paper/cascade.tex#L988-L1013)。

**[P62　二格初态正比例与无穷多的分界](08-inverse-problems/sections/few-radius.tex#L38-L46)**　本轮修订

核对 506 个象限的计数权重 2/(484+2×22)=1/264、唯一优胜射线贡献 R/2+O_r(1)。复跑 pair-theory/verify.py，核对 94046/94047 换位、两组门槛与分段比较。

原书 cu:profile 同时含匹配扣除和增量式。交稿拆成两式后，首句仍对所有窗长引用仅适用于 r≥20 的扣除式，还可能被读作换位前后共用一条凹包络。明确 5 至 19 位直接比较基点并用增量式说明数值不变。20 位起在 D、F 各自区间使用凹性，分别比较有限端点和无界段斜率。

依据见 [few-radius.tex 27–45](../book/src/few-radius.tex#L27-L45)、[few.tex 80–88](../book/src/few.tex#L80-L88)、[few-partition.tex 64–70](../book/src/few-partition.tex#L64-L70)、[DENSITY.md 52–109](../research/advance/pair-theory/DENSITY.md#3无限多与正比例的两级最大目标)。
