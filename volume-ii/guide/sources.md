# 第二卷的 319 份研究说明

[回到首页](../README.md) · [专题导读](topics.md) · [编号结果](claims.md) · [本地检索](read.html)

本地修订稿收录了 16 个研究目录的 Markdown 说明，含证明、工作笔记、旧推导、指南与英文稿说明。另列 133 个由书稿点名的技术文件。第一卷、工作日志、排版规范和临时文件均不计入。

## 如何查找

“书中”指第二卷正文、前后页或附录用 `\source` 明列的 150 份说明。“导读”指首页和专题导读另外直达的 34 份。“间接”指沿这些说明的相对链接继续可达的 135 份。可从“上游入口”逆向追溯。下表按文件去重，路径可达性不代表证明等级。

检索早期条件推导时请一并看后续结论。例如[每列九格的条件分析](../contact/BORDER.md)与[白板条改进界](../contact/STRIP.md)使用同一问题的不同阶段记录。

| 主题 | 合计 | 书中 | 导读 | 间接 |
|---|---:|---:|---:|---:|
| [任意三格、极值与精确反演](#dir-triples) | 28 | 19 | 4 | 5 |
| [英文三格稿与重放说明](#dir-paper) | 1 | 1 | 0 | 0 |
| [四格全接触主项及条件分布](#dir-quartets) | 4 | 4 | 0 | 0 |
| [随机撒点、到达与折返](#dir-contact) | 23 | 16 | 1 | 6 |
| [新列与活动预算](#dir-ingress) | 19 | 11 | 3 | 5 |
| [纪录树与八位合法性](#dir-record) | 3 | 3 | 0 | 0 |
| [有限前缀和活动下界](#dir-pressure) | 2 | 2 | 0 | 0 |
| [接合、判定与旧带](#dir-connections) | 73 | 22 | 9 | 42 |
| [Lean 有限重放与公理核验](#dir-kernel) | 1 | 1 | 0 | 0 |
| [首封闭和折返核验](#dir-verify) | 2 | 2 | 0 | 0 |
| [周期、速度和局部排除](#dir-periods) | 82 | 39 | 9 | 34 |
| [回读费用与长期位移](#dir-feedback) | 68 | 20 | 5 | 43 |
| [高速公路上的额外黑格](#dir-perturb) | 1 | 0 | 1 | 0 |
| [移动转角的几何限制](#dir-corners) | 1 | 0 | 1 | 0 |
| [跳步与有限压缩](#dir-jumps) | 2 | 2 | 0 | 0 |
| [计数器、秩与算术张量](#dir-tensors) | 9 | 8 | 1 | 0 |
| **合计** | 319 | 150 | 34 | 135 |

[书中直接提及的其他 133 个文件](#other)

<a id="dir-triples"></a>

## 任意三格、极值与精确反演 · triples

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [第四个旧黑格最迟何时会被读到](../triples/all/ACTIVE.md) | all/ACTIVE.md | [第 5 章](../book/fourth.tex#L153)、[附录 A](../book/atlas.tex#L22) |
| [如何用一条真实轨迹证明整片无穷参数区入轨](../triples/all/CERT.md) | all/CERT.md | [第 3 章](../book/gluing.tex#L129)、[附录 A](../book/atlas.tex#L16) |
| [独立核对双格父轨迹和第三个初黑的首次接触](../triples/all/CONTACT_CHECK.md) | all/CONTACT_CHECK.md | [第 2 章](../book/pairs.tex#L227)、[附录 A](../book/atlas.tex#L113) |
| [从任意三个初黑到有限多种带参数的初态](../triples/all/COVER.md) | all/COVER.md | [第 2 章](../book/pairs.tex#L227)、[附录 A](../book/atlas.tex#L10) |
| [三格全平面的复核路线](../triples/all/REBUILD.md) | all/REBUILD.md | [第 4 章](../book/tree.tex#L195)、[第 50 章](../book/checks.tex#L104)、[附录 A](../book/atlas.tex#L110) |
| [任意三格高速公路定理](../triples/all/RESULTS.md) | all/RESULTS.md | [第 16 章](../book/random.tex#L335) |
| [一生只遇到一格时，它更可能在原点附近还是在远方](../triples/contacts/RARE.md) | contacts/RARE.md | [第 15 章](../book/random.tex#L212) |
| [恰有一、二、三个初黑时，多少摆放会被全部读到](../triples/contacts/README.md) | contacts/README.md | [第 15 章](../book/random.tex#L118) |
| [从未碰到、只碰到一格、碰到全部](../triples/contacts/TOUCH.md) | contacts/TOUCH.md | [第 15 章](../book/random.tex#L212)、[附录 A](../book/atlas.tex#L41) |
| [从三枚初黑的坐标逐张核对极值公式](../triples/peaks/cartcheck/README.md) | peaks/cartcheck/README.md | [第 50 章](../book/checks.tex#L104) |
| [逐个半径的换位及 22 组相同的长窗计数](../triples/peaks/MIDDLE.md) | peaks/MIDDLE.md | [第 12 章](../book/extrema.tex#L861)、[附录 A](../book/atlas.tex#L30) |
| [三格的最迟入轨时间怎样按半径求出](../triples/peaks/PEAKS.md) | peaks/PEAKS.md | [第 10 章](../book/extrema.tex#L545) |
| [三个黑格，两个极值构造，一条随半径移动的窗长分界](../triples/peaks/SHARP.md) | peaks/SHARP.md | [第 11 章](../book/extrema.tex#L759)、[附录 A](../book/atlas.tex#L30) |
| [从三张终表反向核验任意双格输入](../triples/replay/pair/README.md) | replay/pair/README.md | [第 2 章](../book/pairs.tex#L227)、[附录 A](../book/atlas.tex#L113) |
| [不借用搜索器的“已经入轨”判定](../triples/replay/README.md) | replay/README.md | [第 50 章](../book/checks.tex#L104)、[附录 A](../book/atlas.tex#L113) |
| [一个旧缺口的三格解与五次穿越](../triples/spectrum/8760.md) | spectrum/8760.md | [第 13 章](../book/inverse.tex#L193) |
| [把一整族入轨读词写成有限张公式](../triples/spectrum/POWER.md) | spectrum/POWER.md | [第 7 章](../book/extrema.tex#L195)、[附录 A](../book/atlas.tex#L30) |
| [从一个三格解到全体最少格数的核验](../triples/spectrum/RUN.md) | spectrum/RUN.md | [第 13 章](../book/inverse.tex#L193)、[第 14 章](../book/inverse.tex#L322)、[附录 A](../book/atlas.tex#L36) |
| [任意三黑格的主项分类、入轨与缺陷分布](../triples/THREE.md) | THREE.md | [第 16 章](../book/random.tex#L335)、[附录 A](../book/atlas.tex#L48) |
| [一条每格增加 710 步的三黑格射线](../triples/peaks/710.md) | peaks/710.md | [专题导读](topics.md) |
| [半径每增 46 格，暂态精确延长 33,580 步](../triples/peaks/730.md) | peaks/730.md | [专题导读](topics.md) |
| [三格初态能维持任意多轮的另一种 104 步周期](../triples/peaks/MIMIC.md) | peaks/MIMIC.md | [专题导读](topics.md) |
| [哪些缺陷总数必须用四个黑格](../triples/spectrum/INVERSE.md) | spectrum/INVERSE.md | [本地首页](../README.md) |
| [任意三格中还剩多少种位置需要单独处理](../triples/faces/FACES.md) | faces/FACES.md | [quartets/FOUR.md](../quartets/FOUR.md) |
| [三格极值的复算](../triples/peaks/RUN.md) | peaks/RUN.md | [triples/all/REBUILD.md](../triples/all/REBUILD.md) |
| [一维主循环的独立重放](../triples/replay/lines/README.md) | replay/lines/README.md | [triples/replay/README.md](../triples/replay/README.md) |
| [第三格在低处，如何核验二十多亿个点](../triples/replay/near/README.md) | replay/near/README.md | [triples/replay/README.md](../triples/replay/README.md) |
| [二维和三维主证明的独立重放](../triples/replay/surface/README.md) | replay/surface/README.md | [triples/replay/README.md](../triples/replay/README.md) |

<a id="dir-paper"></a>

## 英文三格稿与重放说明 · paper

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [Langton’s Ant with Three Arbitrarily Placed Black Cells](../paper/README.md) | README.md | [导读](../book/guide.tex#L3) |

<a id="dir-quartets"></a>

## 四格全接触主项及条件分布 · quartets

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [任意四黑格摆放的四次主项与缺陷分布](../quartets/FOUR.md) | FOUR.md | [第 17 章](../book/random.tex#L511)、[附录 A](../book/atlas.tex#L51) |
| [四格入轨时间和九位缺陷的联合极限](../quartets/JOINT.md) | JOINT.md | [第 17 章](../book/random.tex#L511)、[附录 A](../book/atlas.tex#L51) |
| [四格主项的分级复核](../quartets/RUN.md) | RUN.md | [第 17 章](../book/random.tex#L511) |
| [两个缺陷数能看见什么](../quartets/SPECTRA.md) | SPECTRA.md | [第 17 章](../book/random.tex#L505)、[第 49 章](../book/counter.tex#L1124) |

<a id="dir-contact"></a>

## 随机撒点、到达与折返 · contact

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [第五次接触发生在第几个不同格点](../contact/ARRIVAL.md) | ARRIVAL.md | [第 18 章](../book/random.tex#L677) |
| [从固定密度到稀有事件](../contact/DENSE.md) | DENSE.md | [第 20 章](../book/random.tex#L830) |
| [穿过一段全白列至少要读多少个不同格子](../contact/FRONT.md) | FRONT.md | [第 20 章](../book/random.tex#L803) |
| [允许平行折返，严格改善简单折线的入轨概率指数](../contact/GAIN.md) | GAIN.md | [第 20 章](../book/random.tex#L913)、[附录 A](../book/atlas.tex#L57) |
| [第 72 号初黑与平行折返](../contact/HAIRPIN.md) | HAIRPIN.md | [第 19 章](../book/random.tex#L783) |
| [蚂蚁横穿自己铺过的公路](../contact/JUNCTION.md) | JUNCTION.md | [第 19 章](../book/random.tex#L749) |
| [一格改变公路，任意多格连接转向](../contact/MONOTONE.md) | MONOTONE.md | [第 19 章](../book/random.tex#L783) |
| [蚂蚁一生会遇到几颗初始黑格](../contact/README.md) | README.md | [第 18 章](../book/random.tex#L677)、[附录 A](../book/atlas.tex#L54) |
| [简单折线与短折返的桥分解](../contact/RENEWAL.md) | RENEWAL.md | [第 21 章](../book/random.tex#L1243)、[附录 A](../book/atlas.tex#L57) |
| [一次折返值多少，长路中会插入几次](../contact/RESPONSE.md) | RESPONSE.md | [第 21 章](../book/random.tex#L1243)、[附录 A](../book/atlas.tex#L57) |
| [不同格点与接触数的复核次序](../contact/RUN.md) | RUN.md | [第 19 章](../book/random.tex#L783) |
| [不撞旧路的全部转向怎样决定一个逃逸指数](../contact/SAW.md) | SAW.md | [第 20 章](../book/random.tex#L996)、[来源](../book/sources.tex#L46) |
| [四腿与六腿交叉的标量递推](../contact/SHORT-LOOPS.md) | SHORT-LOOPS.md | [第 20 章](../book/random.tex#L882)、[第 21 章](../book/random.tex#L1048) |
| [四个方向上的转弯、避交与入轨概率](../contact/SIMPLE.md) | SIMPLE.md | [第 19 章](../book/random.tex#L783) |
| [两个切口之间的全部简单折线](../contact/SLAB.md) | SLAB.md | [第 20 章](../book/random.tex#L884) |
| [白板条每向前一列至少付出 37/4 格的平均代价](../contact/STRIP.md) | STRIP.md | [第 20 章](../book/random.tex#L801) |
| [每列九格这条界怎样才可能取到渐近等号](../contact/BORDER.md) | BORDER.md | [专题导读](topics.md) |
| [在旧带端点内侧折返的四方向公路](../contact/BRIDGE.md) | BRIDGE.md | [contact/RUN.md](../contact/RUN.md) |
| [三方向转向的精确积分与少接触轨迹的几何形状](../contact/DIRECTED.md) | DIRECTED.md | [contact/RUN.md](../contact/RUN.md) |
| [从稀疏摆放到三方向的随机飞行](../contact/FLIGHT.md) | FLIGHT.md | [contact/RUN.md](../contact/RUN.md) |
| [22 个首访位置，为什么有一个特别长](../contact/ONE.md) | ONE.md | [contact/README.md](../contact/README.md) |
| [用十六条直段给全体简单折线的指数作下界](../contact/PIECES.md) | PIECES.md | [contact/RUN.md](../contact/RUN.md) |
| [允许横向回撤的嵌套折线](../contact/REVERSED.md) | REVERSED.md | [contact/SAW.md](../contact/SAW.md) |

<a id="dir-ingress"></a>

## 新列与活动预算 · ingress

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [走得多远，要为黑格等多久](../ingress/average.md) | average.md | [第 24 章](../book/active.tex#L423) |
| [用双黑格极值和有限等待上限改善指数](../ingress/bases.md) | bases.md | [第 24 章](../book/active.tex#L423) |
| [删去完整的绕行，给新纪录定价](../ingress/CYCLE-BOUND.md) | CYCLE-BOUND.md | [第 23 章](../book/active.tex#L263) |
| [同一列的每一次远处进入至多把信息量翻倍](../ingress/doubling.md) | doubling.md | [第 33 章](../book/speed.tex#L509)、[附录 A](../book/atlas.tex#L85) |
| [对任意穿越宽度的显式减速不等式](../ingress/finite-rate.md) | finite-rate.md | [第 33 章](../book/speed.tex#L509) |
| [进入全白新列后的第二个黑格](../ingress/first.md) | first.md | [第 23 章](../book/active.tex#L263)、[第 48 章](../book/counter.tex#L948) |
| [白色半面入口处的五次初黑接触](../ingress/five/FIVE.md) | five/FIVE.md | [第 30 章](../book/records.tex#L199)、[附录 A](../book/atlas.tex#L122) |
| [新列上的四格判据](../ingress/four/FOUR.md) | four/FOUR.md | [第 23 章](../book/active.tex#L263)、[第 24 章](../book/active.tex#L423)、[附录 A](../book/atlas.tex#L62) |
| [在新列上，少量未来首黑迫使幂次减速](../ingress/power.md) | power.md | [第 24 章](../book/active.tex#L423)、[附录 A](../book/atlas.tex#L65) |
| [任意有理方向的截线与长平移片段](../ingress/projection.md) | projection.md | [第 33 章](../book/speed.tex#L469) |
| [回程为下一次新纪录预付了距离](../ingress/RETURN-CREDIT.md) | RETURN-CREDIT.md | [第 23 章](../book/active.tex#L263) |
| [远处还要回读的黑格与轨迹减速](../ingress/depth.md) | depth.md | [专题导读](topics.md) |
| [从上次退出的位置开始编码](../ingress/entry.md) | entry.md | [专题导读](topics.md) |
| [把减速系数交给长段的实际位移](../ingress/renewal.md) | renewal.md | [专题导读](topics.md) |
| [非平移运动必须反复进入局部空白区](../ingress/empty.md) | empty.md | [ingress/average.md](../ingress/average.md) |
| [四格新纪录的显式常数](../ingress/four/CAP.md) | four/CAP.md | [ingress/four/FOUR.md](../ingress/four/FOUR.md) |
| [最快穿越的严格排除](../ingress/gap.md) | gap.md | [feedback/README.md](../feedback/README.md) |
| [用平移速度控制非平移轨迹的双对数减速](../ingress/speed.md) | speed.md | [feedback/README.md](../feedback/README.md) |
| [长周期片段限制整个轨迹的极限形状](../ingress/zonotope.md) | zonotope.md | [ingress/doubling.md](../ingress/doubling.md) |

<a id="dir-record"></a>

## 纪录树与八位合法性 · record

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [八位坏窗何时也必须长到平方根量级](../record/finite.md) | finite.md | [第 26 章](../book/active.tex#L769)、[附录 A](../book/atlas.tex#L65) |
| [第一个新纪录要带多少个仍会回读的黑格](../record/RECORD.md) | RECORD.md | [第 26 章](../book/active.tex#L769) |
| [只补缺片，保留原搜索的全部层号](../record/replay/README.md) | replay/README.md | [第 30 章](../book/records.tex#L90) |

<a id="dir-pressure"></a>

## 有限前缀和活动下界 · pressure

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [任意 485 步都能看到十二个同时等待的黑格](../pressure/PRESSURE.md) | PRESSURE.md | [第 22 章](../book/active.tex#L130)、[附录 A](../book/atlas.tex#L62) |
| [从活动量低点出发的有限搜索](../pressure/range/RANGE.md) | range/RANGE.md | [第 22 章](../book/active.tex#L130) |

<a id="dir-connections"></a>

## 接合、判定与旧带 · connections

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [任意活动预算下，未被周期解释的反例须有仿射变化的长段](../connections/affine.md) | affine.md | [第 27 章](../book/active.tex#L883) |
| [固定位移和一周内的首黑预算，全部平移周期的有限模板](../connections/all_drift.md) | all_drift.md | [第 29 章](../book/active.tex#L1351) |
| [给定任意活动预算，可以判定有限词的缺陷数是否无界](../connections/arbitrary.md) | arbitrary.md | [第 27 章](../book/active.tex#L883)、[附录 A](../book/atlas.tex#L73) |
| [从单轴连接的横向增量到六十九格与九十二格判定](../connections/arm_extension.md) | arm_extension.md | [第 30 章](../book/records.tex#L134)、[附录 A](../book/atlas.tex#L122) |
| [用极端行奇偶放宽单轴连接的两向上界](../connections/arm_parity.md) | arm_parity.md | [第 30 章](../book/records.tex#L195) |
| [用两次到达的费用控制投影跳跃](../connections/axis_limit.md) | axis_limit.md | [第 28 章](../book/active.tex#L1137)、[附录 A](../book/atlas.tex#L73) |
| [七十三格以内的双向链只能在两端折返](../connections/branches.md) | branches.md | [第 28 章](../book/active.tex#L1067) |
| [同一混合角的前两次到达](../connections/corner_pairs.md) | corner_pairs.md | [第 28 章](../book/active.tex#L1013) |
| [一次远处偏离需要十一格](../connections/fresh.md) | fresh.md | [第 28 章](../book/active.tex#L1007) |
| [二十一位缺陷的位置与横切黑边的代价](../connections/locality.md) | locality.md | [第 25 章](../book/active.tex#L455)、[第 28 章](../book/active.tex#L991) |
| [平稳观测中的活动量只能整条上移](../connections/measure.md) | measure.md | [第 26 章](../book/active.tex#L769) |
| [从多位置仿射片段到一条真实无限轨道](../connections/monotone_axes.md) | monotone_axes.md | [第 28 章](../book/active.tex#L1137) |
| [固定位移和活动预算下，足够长的重复只需查有限张周期表](../connections/palette.md) | palette.md | [第 29 章](../book/active.tex#L1351) |
| [低活动切口有多少，取决于永久黑格增加几次](../connections/permanent.md) | permanent.md | [第 29 章](../book/active.tex#L1351) |
| [空带穿越的置换环只能绕一周](../connections/seam_cycles.md) | seam_cycles.md | [第 6 章](../book/extrema.tex#L102)、[第 23 章](../book/active.tex#L252)、[附录 A](../book/atlas.tex#L30) |
| [交叉空带族的完整读词、入轨与缺陷谱](../connections/seam_words.md) | seam_words.md | [第 43 章](../book/jumps.tex#L757)、[附录 A](../book/atlas.tex#L99) |
| [两半平面的接合与另一轴穿越表的有限判定](../connections/seams.md) | seams.md | [第 3 章](../book/gluing.tex#L129)、[第 43 章](../book/jumps.tex#L757)、[附录 A](../book/atlas.tex#L16) |
| [二十二格连接表与第六十七档的唯一余项](../connections/sixtyseven.md) | sixtyseven.md | [第 28 章](../book/active.tex#L1039)、[附录 A](../book/atlas.tex#L73) |
| [不预设局部饱和的缺陷平稳极限](../connections/stationary.md) | stationary.md | [第 28 章](../book/active.tex#L1031) |
| [无局部合法性前提的三十格归约](../connections/thirty.md) | thirty.md | [第 28 章](../book/active.tex#L1137) |
| [两个位置类时，真实无限轨道最终按仿射长度往返](../connections/two.md) | two.md | [第 28 章](../book/active.tex#L1137) |
| [连接段的二十至二十二格计算核验](../connections/verification.md) | verification.md | [第 26 章](../book/active.tex#L769) |
| [横向越界与一千步以上的折返](../connections/delay.md) | delay.md | [专题导读](topics.md) |
| [同时限制初始黑格、活动黑格和坏窗总数时的精确增长次数](../connections/dimension.md) | dimension.md | [专题导读](topics.md) |
| [八位合法有限词的活动预算与周期反例](../connections/finite.md) | finite.md | [专题导读](topics.md) |
| [总位移四格时，绝大多数相位在一周内已经看到许多首黑](../connections/folded.md) | folded.md | [专题导读](topics.md) |
| [活动黑格、标准长段与平移周期](../connections/README.md) | README.md | [专题导读](topics.md) |
| [周期近似中的整段等待和联合观测](../connections/reserves.md) | reserves.md | [专题导读](topics.md) |
| [任意观测时刻上的真周期近似](../connections/shadow.md) | shadow.md | [专题导读](topics.md) |
| [两格对角位移的单切口平方界](../connections/square_span.md) | square_span.md | [专题导读](topics.md) |
| [双端折返各自至少要横向越过二十四行](../connections/transverse.md) | transverse.md | [专题导读](topics.md) |
| [突破新对角层时的活动振幅与强制十七位词](../connections/amplitude.md) | amplitude.md | [connections/README.md](../connections/README.md) |
| [八位合法的最后一条轴向扫掠](../connections/anti_axis.md) | anti_axis.md | [connections/README.md](../connections/README.md) |
| [最后扫掠只能沿原位移的正投影方向](../connections/anti_rise.md) | anti_rise.md | [connections/README.md](../connections/README.md) |
| [四格位移的横带复制与非标准周期递降](../connections/axial_corridor.md) | axial_corridor.md | [connections/README.md](../connections/README.md) |
| [横移四格的三行访问段与最早东步](../connections/axis3.md) | axis3.md | [connections/README.md](../connections/README.md) |
| [最低反例预算上的完整周期名单和有限初态判定](../connections/catalogue.md) | catalogue.md | [connections/sixtyseven.md](../connections/sixtyseven.md) |
| [任意有限活动预算的必要条件](../connections/chains.md) | chains.md | [connections/two.md](../connections/two.md) |
| [笛卡尔最外列上的首次到达与余色](../connections/column.md) | column.md | [connections/README.md](../connections/README.md) |
| [横切旧标准带时的局部重放](../connections/contact.md) | contact.md | [connections/locality.md](../connections/locality.md) |
| [一周内的可复制横带与严格减少起始黑格](../connections/corridor.md) | corridor.md | [connections/README.md](../connections/README.md) |
| [平移商上的横截面与跨带缩短](../connections/cylinder.md) | cylinder.md | [connections/palette.md](../connections/palette.md) |
| [第一档非标准周期的固定位移判定](../connections/cylinder_pressure.md) | cylinder_pressure.md | [connections/palette.md](../connections/palette.md) |
| [两端往返的完整存在性判定](../connections/decision.md) | decision.md | [connections/two.md](../connections/two.md) |
| [从分布紧到统一上限，沿有限折线同步延长真实周期](../connections/dilate.md) | dilate.md | [connections/README.md](../connections/README.md) |
| [四格位移只看极值切口的有限首黑](../connections/extreme_cuts.md) | extreme_cuts.md | [connections/README.md](../connections/README.md) |
| [把一个间距送向无穷，先走哪一条环](../connections/first_cycle.md) | first_cycle.md | [ingress/CYCLE-BOUND.md](../ingress/CYCLE-BOUND.md) |
| [总位移四格时，横向展开必须由活动黑格支付](../connections/four_drift.md) | four_drift.md | [connections/permanent.md](../connections/permanent.md) |
| [侧边中间的通道必须纵向静止](../connections/gates.md) | gates.md | [connections/README.md](../connections/README.md) |
| [活动振幅恰为四时的局部约束](../connections/height4.md) | height4.md | [connections/README.md](../connections/README.md) |
| [在分离的尺度上找出一整段新白带](../connections/high_bands.md) | high_bands.md | [connections/README.md](../connections/README.md) |
| [从新纪录选取带已知白区的切口](../connections/high_cuts.md) | high_cuts.md | [connections/README.md](../connections/README.md) |
| [两条标准带的引入格与更高活动预算](../connections/higher.md) | higher.md | [connections/two.md](../connections/two.md) |
| [白色通道中每层的五对末次黑读](../connections/last_pairs.md) | last_pairs.md | [connections/README.md](../connections/README.md) |
| [两格对角位移的横向跨度要付对数时间](../connections/log_span.md) | log_span.md | [connections/README.md](../connections/README.md) |
| [白色三行附近的旧缺陷下界](../connections/old_strip.md) | old_strip.md | [connections/README.md](../connections/README.md) |
| [总位移六格和八格的全部周期可以用有限模板表示](../connections/paired_gaps.md) | paired_gaps.md | [connections/palette.md](../connections/palette.md) |
| [固定位移、滚动首黑分布紧时，长周期只能趋向有限折线](../connections/polygon.md) | polygon.md | [connections/README.md](../connections/README.md) |
| [有界活动预算下的统一缺陷幂次上界](../connections/power.md) | power.md | [connections/two.md](../connections/two.md) |
| [固定位移和平均预算下，足够长的周期都能增加同一个长度](../connections/pump.md) | pump.md | [connections/README.md](../connections/README.md) |
| [两种逆向纪录的横移下界与八位扫掠的排除](../connections/record_tilt.md) | record_tilt.md | [connections/README.md](../connections/README.md) |
| [旧黑边与内缩矩形的计数](../connections/rectangles.md) | rectangles.md | [connections/stationary.md](../connections/stationary.md) |
| [逆向五格阻碍和旧轨迹在白带内的接触](../connections/reverse.md) | reverse.md | [connections/README.md](../connections/README.md) |
| [一段轨迹的最高访问轮廓何时只能沿坐标轴](../connections/ridge.md) | ridge.md | [connections/README.md](../connections/README.md) |
| [对角位移两格时的局部极点、周期片段与任意短弧](../connections/shadow_cap.md) | shadow_cap.md | [connections/README.md](../connections/README.md) |
| [只给一个切口，横向线性伸展会迫出轴向真周期](../connections/skyline.md) | skyline.md | [connections/README.md](../connections/README.md) |
| [有限平均代价的宽横带等价于有限层轴向周期扫掠](../connections/stacks.md) | stacks.md | [connections/README.md](../connections/README.md) |
| [同步删去周期单元以后，逐格的先后和活动量](../connections/surgery.md) | surgery.md | [connections/README.md](../connections/README.md) |
| [远处目标的寿命与内缩矩形的三份储备](../connections/targets.md) | targets.md | [connections/corner_pairs.md](../connections/corner_pairs.md) |
| [低成本切口下整周轨迹的两条坐标半轴](../connections/tent.md) | tent.md | [connections/README.md](../connections/README.md) |
| [静止白色通道每圈至少需要十倍横移的二十一位缺陷](../connections/terminal_density.md) | terminal_density.md | [connections/README.md](../connections/README.md) |
| [轴向扫掠在最外两行必须擦白](../connections/terrace.md) | terrace.md | [connections/README.md](../connections/README.md) |
| [只在缺陷处取样的局部活动条件](../connections/tight.md) | tight.md | [connections/stationary.md](../connections/stationary.md) |

<a id="dir-kernel"></a>

## Lean 有限重放与公理核验 · kernel

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [从单步动力学到幂次减速的 Lean 证明](../kernel/README.md) | README.md | [第 24 章](../book/active.tex#L423)、[附录 A](../book/atlas.tex#L117) |

<a id="dir-verify"></a>

## 首封闭和折返核验 · verify

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [44 格的第二次偏离与精确计数](../verify/double.md) | double.md | [第 26 章](../book/active.tex#L769)、[第 30 章](../book/records.tex#L132)、[附录 A](../book/atlas.tex#L68) |
| [偏离标准直线之后，哪些轨迹还能继续](../verify/remote.md) | remote.md | [第 26 章](../book/active.tex#L769) |

<a id="dir-periods"></a>

## 周期、速度和局部排除 · periods

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [新列上的入射次数与标准公路的速度间隙](../periods/ADMISSIONS.md) | ADMISSIONS.md | [第 31 章](../book/speed.tex#L163)、[附录 A](../book/atlas.tex#L82) |
| [轴向完整位移为两格的平移尾不存在](../periods/AXIAL.md) | AXIAL.md | [第 32 章](../book/speed.tex#L325) |
| [黑色净增与单向纪录的联合不等式](../periods/AXIS-INK.md) | AXIS-INK.md | [第 32 章](../book/speed.tex#L325) |
| [只记上次写黑的纪录，就能测到哪些回读代价](../periods/BAND-COST.md) | BAND-COST.md | [第 40 章](../book/speed.tex#L1562) |
| [从一张棋盘辨认普通回程留下的黑格](../periods/BAND-GEOMETRY.md) | BAND-GEOMETRY.md | [第 40 章](../book/speed.tex#L1405) |
| [从大窗低值推出小窗的竖入黑格下界](../periods/BAND-SEAM.md) | BAND-SEAM.md | [第 40 章](../book/speed.tex#L1445)、[附录 A](../book/atlas.tex#L91) |
| [全部普通闭合的深度分离及传递链的时钟](../periods/CLOCK-CHAIN.md) | CLOCK-CHAIN.md | [第 40 章](../book/speed.tex#L1362) |
| [两个正漂移方向的纪录交错](../periods/CROSS.md) | CROSS.md | [第 35 章](../book/speed.tex#L851) |
| [一层内的四种走法与回读黑格的寿命](../periods/EPISODES.md) | EPISODES.md | [第 39 章](../book/speed.tex#L1335) |
| [固定任意对角位移时，截面入射数控制哪些周期](../periods/FIXED-D.md) | FIXED-D.md | [第 38 章](../book/speed.tex#L1160) |
| [单轴黑读的末级首次接触与复用核查](../periods/FREE-LAST.md) | FREE-LAST.md | [第 32 章](../book/speed.tex#L325) |
| [免费进入新列时，每一入射轴单独需要多少次黑读](../periods/FREE.md) | FREE.md | [第 32 章](../book/speed.tex#L325) |
| [真实回读所跨越的树层与离散的深度比](../periods/GAPS.md) | GAPS.md | [第 40 章](../book/speed.tex#L1362) |
| [把穿越时间与末态黑格数一起估计](../periods/INK-PRICE.md) | INK-PRICE.md | [第 34 章](../book/speed.tex#L630) |
| [交错的下降路径与回读时钟的平方根门槛](../periods/INTERLEAVE.md) | INTERLEAVE.md | [第 40 章](../book/speed.tex#L1531) |
| [轴平行窄条内的局部时间](../periods/LOCAL-TIME.md) | LOCAL-TIME.md | [第 38 章](../book/speed.tex#L1162) |
| [两个直接间隔共用一张棋盘](../periods/margin/README.md) | margin/README.md | [第 36 章](../book/spacing.tex#L112) |
| [十二条对角线上的局部时间、黑格和缺陷](../periods/NARROW.md) | NARROW.md | [第 37 章](../book/speed.tex#L960) |
| [相邻异色访问共享一个邻格](../periods/PAIR-INK.md) | PAIR-INK.md | [第 32 章](../book/speed.tex#L263) |
| [将相邻列的入射奇偶与另一类黑格净增一起计费](../periods/PARITY.md) | PARITY.md | [第 32 章](../book/speed.tex#L325) |
| [相邻两层的首达次序与回程的整组剥离](../periods/PEELING.md) | PEELING.md | [第 39 章](../book/speed.tex#L1251) |
| [最小平移周期、速度与一周内的活动黑格](../periods/PRIMITIVE.md) | PRIMITIVE.md | [第 29 章](../book/active.tex#L1236)、[第 33 章](../book/speed.tex#L509) |
| [一周宽的截条，入射队列和有序树](../periods/QUEUE.md) | QUEUE.md | [第 38 章](../book/speed.tex#L1162) |
| [不加合法性条件的纪录间距](../periods/RAW.md) | RAW.md | [第 35 章](../book/speed.tex#L791) |
| [纪录间隔的复算和审计](../periods/RECORD-CHECKS.md) | RECORD-CHECKS.md | [第 35 章](../book/speed.tex#L851) |
| [八位纪录的横向间隙、二次投影与速度分离](../periods/RECORDS.md) | RECORDS.md | [第 35 章](../book/speed.tex#L851) |
| [双向时钟同时变大时的成排下降与中间横贯](../periods/SEAM-FLUX.md) | SEAM-FLUX.md | [第 40 章](../book/speed.tex#L1562) |
| [条带剥离、双向传递与时钟矩](../periods/SEAM-MOMENTS.md) | SEAM-MOMENTS.md | [第 40 章](../book/speed.tex#L1524) |
| [多层接合与时钟矩的进一步下降](../periods/SEAM-STACKS.md) | SEAM-STACKS.md | [第 40 章](../book/speed.tex#L1562) |
| [循环因子与新增黑格的联合半线性谱](../periods/SEMILINEAR.md) | SEMILINEAR.md | [第 38 章](../book/speed.tex#L1162) |
| [排除 104 步以上的一段非标准周期](../periods/SHORT-PERIOD.md) | SHORT-PERIOD.md | [第 32 章](../book/speed.tex#L325)、[附录 A](../book/atlas.tex#L82) |
| [十行全白半条的返回闭包](../periods/TEN.md) | TEN.md | [第 38 章](../book/speed.tex#L1162)、[附录 A](../book/atlas.tex#L88) |
| [普通黑格怎样沿横向连续传递](../periods/TRANSPORT.md) | TRANSPORT.md | [第 39 章](../book/speed.tex#L1335) |
| [从宽十到宽十二：按前沿右侧掩码排序](../periods/TWELVE.md) | TWELVE.md | [第 37 章](../book/speed.tex#L1006)、[附录 A](../book/atlas.tex#L88) |
| [一次标准上升必须同时保有两枚黑格](../periods/TWIN.md) | TWIN.md | [第 39 章](../book/speed.tex#L1335)、[附录 A](../book/atlas.tex#L91) |
| [一列要向前开路，也要从末态清回来](../periods/TWO-SIDED.md) | TWO-SIDED.md | [第 34 章](../book/speed.tex#L669)、[附录 A](../book/atlas.tex#L85) |
| [逼近五十六步时留下的完整标准尾迹](../periods/WAKE-LIMIT.md) | WAKE-LIMIT.md | [第 39 章](../book/speed.tex#L1187) |
| [对角带中的兰顿蚂蚁：宽十的唯一性](../periods/WIDTH.md) | WIDTH.md | [第 37 章](../book/speed.tex#L1006)、[来源](../book/sources.tex#L42) |
| [固定正投影和入射数时的完整周期词、活动黑格及变窗长](../periods/WORD-TEMPLATES.md) | WORD-TEMPLATES.md | [第 38 章](../book/speed.tex#L1162) |
| [相邻首黑的双向传递与四分之三矩](../periods/ADJACENT.md) | ADJACENT.md | [专题导读](topics.md) |
| [八位合法的轴向四格尾，最上三行能读出哪些词](../periods/AXIAL-THREE.md) | AXIAL-THREE.md | [专题导读](topics.md) |
| [轴向四格的东步次序与第二行交换量](../periods/AXIAL-TIMING.md) | AXIAL-TIMING.md | [专题导读](topics.md) |
| [按真实深度截面计数，何时普通回程只剩单位段](../periods/COST-SCALES.md) | COST-SCALES.md | [专题导读](topics.md) |
| [按回读时钟分层，普通回程何时只剩两种四步段](../periods/LAYERS.md) | LAYERS.md | [专题导读](topics.md) |
| [只控制一类回读时钟也能逐次剥离](../periods/ONESIDE.md) | ONESIDE.md | [专题导读](topics.md) |
| [纪录、对角带与平移周期](../periods/README.md) | README.md | [专题导读](topics.md) |
| [条带变黑后的重启与联合矩下界](../periods/SEAM-RESTART.md) | SEAM-RESTART.md | [专题导读](topics.md) |
| [四步回读以外，每次回读都经过全部八种转角](../periods/TURN-COVER.md) | TURN-COVER.md | [专题导读](topics.md) |
| [跨尺度回读必须由多少次实际升层和未配对读点支付](../periods/ACTIVITY-BALANCE.md) | ACTIVITY-BALANCE.md | [periods/GAPS.md](../periods/GAPS.md) |
| [在首次向前穿越时选择四列组的起始奇偶](../periods/ALIGNED.md) | ALIGNED.md | [periods/PARITY.md](../periods/PARITY.md) |
| [同一批回撤怎样同时适配两坐标和所有正向斜截线](../periods/ALL-FRONTS.md) | ALL-FRONTS.md | [periods/README.md](../periods/README.md) |
| [平行于坐标轴的速度上界](../periods/AXIS.md) | AXIS.md | [periods/ADMISSIONS.md](../periods/ADMISSIONS.md) |
| [双向复访时如何对齐各格的清除次序](../periods/CLOCK-ALIGNMENT.md) | CLOCK-ALIGNMENT.md | [periods/BAND-COST.md](../periods/BAND-COST.md) |
| [三倍入射、四倍黑读的半平面复核](../periods/COEFF-SEAMS.md) | COEFF-SEAMS.md | [periods/PARITY.md](../periods/PARITY.md) |
| [三倍入射与四倍指定轴黑读，预算 101](../periods/COEFF101.md) | COEFF101.md | [periods/FREE.md](../periods/FREE.md) |
| [限制一周厚度时，全部本原平移周期可以怎样判定和计数](../periods/COLUMN-LANGUAGE.md) | COLUMN-LANGUAGE.md | [periods/WORD-TEMPLATES.md](../periods/WORD-TEMPLATES.md) |
| [上下两层的流量配对与每八次平移至多一段混合](../periods/CROSS-FLOW.md) | CROSS-FLOW.md | [periods/TWIN.md](../periods/TWIN.md) |
| [相邻纪录的时间不等式](../periods/DEBT.md) | DEBT.md | [periods/ADMISSIONS.md](../periods/ADMISSIONS.md) |
| [不同回撤深度上的行差分布](../periods/DEPTH-LAW.md) | DEPTH-LAW.md | [periods/PARITY.md](../periods/PARITY.md) |
| [饱和时典型距离区间内几乎逐列都有实际回读](../periods/DEPTH-SHELLS.md) | DEPTH-SHELLS.md | [feedback/README.md](../feedback/README.md) |
| [边上的实际发生次序排除八分之一等号](../periods/FLOW-WORDS.md) | FLOW-WORDS.md | [feedback/README.md](../feedback/README.md) |
| [轴向四格的相邻东步禁区与黑格等待](../periods/FOUR-AXIS.md) | FOUR-AXIS.md | [periods/README.md](../periods/README.md) |
| [首次从上方落到一层时必须检查哪些旧格](../periods/FRESH-DESCENT.md) | FRESH-DESCENT.md | [periods/EPISODES.md](../periods/EPISODES.md) |
| [任意时钟窗内的单格复访与局部流量](../periods/HARMONIC-WINDOWS.md) | HARMONIC-WINDOWS.md | [periods/BAND-COST.md](../periods/BAND-COST.md) |
| [混合段的次数与两种平层流量的总变差](../periods/HARMONIC.md) | HARMONIC.md | [periods/INTERLEAVE.md](../periods/INTERLEAVE.md) |
| [低于当前回撤尺度时，普通运动的两个坐标同时不增](../periods/MICRO-SW.md) | MICRO-SW.md | [periods/README.md](../periods/README.md) |
| [任意非轴有理法向的一周期截条](../periods/OBLIQUE.md) | OBLIQUE.md | [periods/SEMILINEAR.md](../periods/SEMILINEAR.md) |
| [首达阶段之前的整个旧棋盘也贴着同一条对角线](../periods/OLD-CONE.md) | OLD-CONE.md | [feedback/README.md](../feedback/README.md) |
| [纵邻永久尾点的抵消与八位周期净增长下界](../periods/PAIRS.md) | PAIRS.md | [periods/RECORDS.md](../periods/RECORDS.md) |
| [普通回程不能分成太多奇数次穿过的组](../periods/RETURN-GROUPS.md) | RETURN-GROUPS.md | [periods/TWIN.md](../periods/TWIN.md) |
| [缺少一个指定白转角的片段至多长多少](../periods/REVERSE-DESCENT.md) | REVERSE-DESCENT.md | [periods/README.md](../periods/README.md) |
| [两向初写的接合层与低于一阶的时钟矩](../periods/SEAM-PEEL.md) | SEAM-PEEL.md | [periods/SEAM-STACKS.md](../periods/SEAM-STACKS.md) |
| [穿越速度上界与整周黑格净增的合并证明](../periods/SPEED.md) | SPEED.md | [periods/README.md](../periods/README.md) |
| [位移、斜带厚度与每列实际跨距](../periods/SPREAD.md) | SPREAD.md | [periods/PARITY.md](../periods/PARITY.md) |
| [逐格最多八读时，方格内的时间次序排除混合段](../periods/SQUARE-HISTORY.md) | SQUARE-HISTORY.md | [periods/README.md](../periods/README.md) |
| [同一最右纪录阶段的多次进入，信息量至多乘一加次数](../periods/STAGE-CODE.md) | STAGE-CODE.md | [periods/README.md](../periods/README.md) |
| [固定斜条中的周期扫掠与真平移见证](../periods/SWEEPS.md) | SWEEPS.md | [periods/WORD-TEMPLATES.md](../periods/WORD-TEMPLATES.md) |
| [同层最小端点必向负侧延伸](../periods/TRANSVERSE.md) | TRANSVERSE.md | [periods/README.md](../periods/README.md) |
| [有界两行的完整访问段与轴向位移](../periods/TWO-ROWS.md) | TWO-ROWS.md | [periods/LOCAL-TIME.md](../periods/LOCAL-TIME.md) |
| [典型时刻前后两个观察窗的联合极限](../periods/TWO-WINDOWS.md) | TWO-WINDOWS.md | [feedback/README.md](../feedback/README.md) |
| [很快的穿越必须在很多列的远处留下黑格](../periods/WAKE-SPREAD.md) | WAKE-SPREAD.md | [periods/README.md](../periods/README.md) |
| [加权新列入射的半平面复核](../periods/WEIGHTED-SEAMS.md) | WEIGHTED-SEAMS.md | [periods/README.md](../periods/README.md) |

<a id="dir-feedback"></a>

## 回读费用与长期位移 · feedback

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [回读、双扰动和活动预算](../feedback/README.md) | README.md | [附录 A](../book/atlas.tex#L85) |
| [三十格活动预算与饱和后的返回供给](../feedback/%E4%B8%89%E5%8D%81%E6%A0%BC%E7%9A%84%E9%A5%B1%E5%92%8C%E4%B8%8E%E8%BF%94%E5%9B%9E.md) | 三十格的饱和与返回.md | [第 25 章](../book/active.tex#L539) |
| [二十八格活动预算下，九位缺陷必须快于平方根幂律](../feedback/%E4%BA%8C%E5%8D%81%E5%85%AB%E6%A0%BC%E4%B8%8B%E7%AA%81%E7%A0%B4%E5%B9%B3%E6%96%B9%E6%A0%B9.md) | 二十八格下突破平方根.md | [第 25 章](../book/active.tex#L570) |
| [全部原平移段的高度费用](../feedback/%E5%85%A8%E4%BD%93%E5%8E%9F%E6%AE%B5%E7%9A%84%E9%AB%98%E5%BA%A6%E8%B4%B9%E7%94%A8.md) | 全体原段的高度费用.md | [第 33 章](../book/speed.tex#L479) |
| [八位坏窗稀疏时穿越系数严格小于六十分之一](../feedback/%E5%85%AB%E4%BD%8D%E7%A8%80%E7%96%8F%E7%9A%84%E5%85%AD%E5%8D%81%E5%88%86%E4%B9%8B%E4%B8%80.md) | 八位稀疏的六十分之一.md | [第 35 章](../book/speed.tex#L835) |
| [典型时刻有几乎全尺度的远方黑格等待回读](../feedback/%E5%87%A0%E4%B9%8E%E5%85%A8%E5%B0%BA%E5%BA%A6%E7%9A%84%E5%9C%A8%E5%9C%BA%E5%9B%9E%E8%AF%BB.md) | 几乎全尺度的在场回读.md | [第 39 章](../book/speed.tex#L1327) |
| [左侧初色可变时的穿越系数](../feedback/%E5%8F%98%E5%8C%96%E5%88%9D%E6%80%81%E7%9A%84%E7%A9%BF%E8%B6%8A%E7%95%8C.md) | 变化初态的穿越界.md | [第 33 章](../book/speed.tex#L491) |
| [各方向纪录点的折线树与逐尺度平直性](../feedback/%E5%90%84%E6%96%B9%E5%90%91%E7%BA%AA%E5%BD%95%E7%82%B9%E7%9A%84%E6%8A%98%E7%BA%BF%E6%A0%91.md) | 各方向纪录点的折线树.md | [来源](../book/sources.tex#L49) |
| [接近五十六步时，同一列的标准臂几乎都同向](../feedback/%E5%90%8C%E4%B8%80%E5%88%97%E7%9A%84%E6%96%B9%E5%90%91%E4%B8%80%E8%87%B4%E6%80%A7.md) | 同一列的方向一致性.md | [第 39 章](../book/speed.tex#L1187) |
| [回撤区间的树与每一层的行差信息](../feedback/%E5%9B%9E%E6%92%A4%E5%8C%BA%E9%97%B4%E7%9A%84%E6%A0%91%E4%B8%8E%E8%A1%8C%E5%B7%AE.md) | 回撤区间的树与行差.md | [第 40 章](../book/speed.tex#L1360) |
| [回撤深度、首达列时间及各尺度的局部时长](../feedback/%E5%9B%9E%E6%92%A4%E6%B7%B1%E5%BA%A6%E4%B8%8E%E5%B1%80%E9%83%A8%E6%97%B6%E9%95%BF.md) | 回撤深度与局部时长.md | [第 40 章](../book/speed.tex#L1403) |
| [五十六步临界情形的回读寿命分布](../feedback/%E5%9B%9E%E8%AF%BB%E5%AF%BF%E5%91%BD%E7%9A%84%E5%9D%87%E5%8C%80%E5%88%86%E5%B8%83.md) | 回读寿命的均匀分布.md | [第 39 章](../book/speed.tex#L1302) |
| [快回程的几何代价](../feedback/%E5%BF%AB%E5%9B%9E%E7%A8%8B%E7%9A%84%E5%87%A0%E4%BD%95%E4%BB%A3%E4%BB%B7.md) | 快回程的几何代价.md | [第 33 章](../book/speed.tex#L469) |
| [普通时间不再另付慢块费](../feedback/%E6%99%AE%E9%80%9A%E6%97%B6%E9%97%B4%E7%9A%84%E5%91%A8%E6%9C%9F%E4%BD%99%E9%87%8F.md) | 普通时间的周期余量.md | [第 33 章](../book/speed.tex#L491) |
| [有限回读预算下的双向速度](../feedback/%E6%9C%89%E9%99%90%E5%9B%9E%E8%AF%BB%E9%A2%84%E7%AE%97%E7%9A%84%E5%8F%8C%E5%90%91%E9%80%9F%E5%BA%A6.md) | 有限回读预算的双向速度.md | [第 34 章](../book/speed.tex#L652) |
| [有限活动预算下，从长标准臂的排除到线性缺陷](../feedback/%E6%9C%89%E9%99%90%E9%A2%84%E7%AE%97%E7%9A%84%E7%BA%BF%E6%80%A7%E7%BC%BA%E9%99%B7%E5%AE%9A%E7%90%86.md) | 有限预算的线性缺陷定理.md | [第 25 章](../book/active.tex#L570) |
| [标准尾带的每两层至少一次反跳](../feedback/%E6%A0%87%E5%87%86%E5%B0%BE%E5%B8%A6%E7%9A%84%E5%AF%B9%E8%A7%92%E5%8F%8D%E8%B7%B3.md) | 标准尾带的对角反跳.md | [第 33 章](../book/speed.tex#L491) |
| [穿越系数与三种适用范围](../feedback/%E7%A9%BF%E8%B6%8A%E7%B3%BB%E6%95%B0%E6%B1%87%E6%80%BB.md) | 穿越系数汇总.md | [第 33 章](../book/speed.tex#L509)、[附录 A](../book/atlas.tex#L85) |
| [一次新纪录到下一次新纪录之间的折返](../feedback/%E7%BA%AA%E5%BD%95%E9%98%B6%E6%AE%B5%E7%9A%84%E6%8A%98%E8%BF%94.md) | 纪录阶段的折返.md | [第 40 章](../book/speed.tex#L1360) |
| [首达列以来的时间与同格回读的联合极限](../feedback/%E9%A6%96%E8%BE%BE%E5%88%97%E6%97%B6%E9%97%B4%E4%B8%8E%E5%AE%9E%E9%99%85%E5%9B%9E%E8%AF%BB.md) | 首达列时间与实际回读.md | [第 39 章](../book/speed.tex#L1320) |
| [孤立黑格计数与八位合法段的回撤](../feedback/%E5%AD%A4%E7%AB%8B%E9%BB%91%E6%A0%BC%E4%B8%8E%E5%85%AB%E4%BD%8D%E5%9B%9E%E6%92%A4.md) | 孤立黑格与八位回撤.md | [专题导读](topics.md) |
| [非平移轨迹必须在哪些尺度上回读自己留下的黑格](../feedback/%E8%BF%9C%E7%A8%8B%E5%9B%9E%E8%AF%BB.md) | 远程回读.md | [专题导读](topics.md) |
| [新纪录要求多少枚彼此远离、分时回读的黑格](../feedback/%E8%BF%9C%E7%A8%8B%E9%BB%91%E6%A0%BC%E7%9A%84%E5%88%86%E7%A6%BB%E4%B8%8E%E7%AD%89%E5%BE%85.md) | 远程黑格的分离与等待.md | [专题导读](topics.md) |
| [闭合寿命与位移的联合下界](../feedback/%E9%97%AD%E5%90%88%E5%AF%BF%E5%91%BD%E4%B8%8E%E4%BD%8D%E7%A7%BB%E7%9A%84%E8%81%94%E5%90%88%E4%B8%8B%E7%95%8C.md) | 闭合寿命与位移的联合下界.md | [专题导读](topics.md) |
| [闭合寿命的矩下界与任意慢的平移尾](../feedback/%E9%97%AD%E5%90%88%E5%AF%BF%E5%91%BD%E4%B8%8E%E6%85%A2%E5%B9%B3%E7%A7%BB%E5%B0%BE.md) | 闭合寿命与慢平移尾.md | [专题导读](topics.md) |
| [三点入射与四点黑读的联合约束](../feedback/%E4%B8%89%E7%82%B9%E5%85%A5%E5%B0%84%E4%B8%8E%E5%9B%9B%E7%82%B9%E9%BB%91%E8%AF%BB.md) | 三点入射与四点黑读.md | [feedback/README.md](../feedback/README.md) |
| [两枚远处黑格同时等待与十四格下界](../feedback/%E4%B8%A4%E6%9E%9A%E8%BF%9C%E5%A4%84%E9%BB%91%E6%A0%BC%E4%B8%8E%E5%8D%81%E5%9B%9B%E6%A0%BC%E4%B8%8B%E7%95%8C.md) | 两枚远处黑格与十四格下界.md | [feedback/README.md](../feedback/README.md) |
| [最小活动峰再加两格时的往返结构](../feedback/%E4%B8%B4%E7%95%8C%E9%A2%84%E7%AE%97%E4%B8%8B%E7%9A%84%E5%BE%80%E8%BF%94%E7%BB%93%E6%9E%84.md) | 临界预算下的往返结构.md | [feedback/README.md](../feedback/README.md) |
| [再加一格预算时，入射旧带能供给什么](../feedback/%E4%BA%8C%E5%8D%81%E4%B8%83%E6%A0%BC%E4%B8%8E%E5%85%A5%E5%B0%84%E6%97%A7%E8%89%B2.md) | 二十七格与入射旧色.md | [feedback/README.md](../feedback/README.md) |
| [二十九格预算下的反向通道和引入格供给](../feedback/%E4%BA%8C%E5%8D%81%E4%B9%9D%E6%A0%BC%E7%9A%84%E8%BF%9E%E6%8E%A5%E4%BE%9B%E7%BB%99.md) | 二十九格的连接供给.md | [feedback/README.md](../feedback/README.md) |
| [典型回撤中仍在等待的二次方量级黑格](../feedback/%E4%BA%8C%E6%AC%A1%E6%96%B9%E9%87%8F%E7%BA%A7%E7%9A%84%E7%AD%89%E5%BE%85%E9%BB%91%E6%A0%BC.md) | 二次方量级的等待黑格.md | [feedback/README.md](../feedback/README.md) |
| [把新列入射与该列的黑读一起计费](../feedback/%E5%85%A5%E5%B0%84%E4%B8%8E%E8%BD%B4%E9%BB%91%E4%BE%9B%E7%BB%99.md) | 入射与轴黑供给.md | [feedback/README.md](../feedback/README.md) |
| [全部 104 个相位的单格扰动与同时等待回读](../feedback/%E5%85%A8%E7%9B%B8%E4%BD%8D%E5%8D%95%E6%A0%BC%E6%89%B0%E5%8A%A8%E4%B8%8E%E5%90%8C%E6%97%B6%E7%AD%89%E5%BE%85.md) | 全相位单格扰动与同时等待.md | [feedback/README.md](../feedback/README.md) |
| [全相位双格扰动的无穷部分与三格等待](../feedback/%E5%85%A8%E7%9B%B8%E4%BD%8D%E5%8F%8C%E6%A0%BC%E6%89%B0%E5%8A%A8%E4%B8%8E%E4%B8%89%E6%A0%BC%E7%AD%89%E5%BE%85.md) | 全相位双格扰动与三格等待.md | [feedback/README.md](../feedback/README.md) |
| [八位稀疏时两条临界读词圈不能支持取等](../feedback/%E5%85%AB%E4%BD%8D%E7%9A%84%E4%B8%A4%E6%9D%A1%E4%B8%B4%E7%95%8C%E5%9C%88.md) | 八位的两条临界圈.md | [feedback/README.md](../feedback/README.md) |
| [八位合法段中的局部黑格与两种时间切口](../feedback/%E5%85%AB%E4%BD%8D%E7%9A%84%E5%B1%80%E9%83%A8%E9%BB%91%E6%A0%BC%E4%B8%8E%E6%97%B6%E9%97%B4%E5%88%87%E5%8F%A3.md) | 八位的局部黑格与时间切口.md | [feedback/README.md](../feedback/README.md) |
| [用三种邻色表估计八位稀疏穿越](../feedback/%E5%85%AB%E4%BD%8D%E7%A8%80%E7%96%8F%E7%9A%84%E4%B8%89%E7%A7%8D%E9%82%BB%E8%89%B2%E8%A1%A8.md) | 八位稀疏的三种邻色表.md | [feedback/README.md](../feedback/README.md) |
| [八位坏窗稀疏时的有向回撤与穿越时间](../feedback/%E5%85%AB%E4%BD%8D%E7%A8%80%E7%96%8F%E7%9A%84%E6%9C%89%E5%90%91%E5%9B%9E%E6%92%A4.md) | 八位稀疏的有向回撤.md | [feedback/README.md](../feedback/README.md) |
| [八位坏窗稀疏时的穿越时间再估计](../feedback/%E5%85%AB%E4%BD%8D%E7%A8%80%E7%96%8F%E7%9A%84%E7%A9%BF%E8%B6%8A%E5%86%8D%E4%BC%B0%E8%AE%A1.md) | 八位稀疏的穿越再估计.md | [feedback/README.md](../feedback/README.md) |
| [典型回撤内部的推进曲线与嵌套取样](../feedback/%E5%85%B8%E5%9E%8B%E5%9B%9E%E6%92%A4%E7%9A%84%E5%86%85%E9%83%A8%E6%9E%81%E9%99%90.md) | 典型回撤的内部极限.md | [feedback/README.md](../feedback/README.md) |
| [纪录前沿的方向受真实平移周期限制](../feedback/%E5%89%8D%E6%B2%BF%E6%96%B9%E5%90%91%E4%B8%8E%E5%B9%B3%E7%A7%BB%E5%91%A8%E6%9C%9F.md) | 前沿方向与平移周期.md | [feedback/README.md](../feedback/README.md) |
| [双对数上界附近的西向回程与两种标准尾迹](../feedback/%E5%8F%8C%E5%AF%B9%E6%95%B0%E4%B8%8A%E7%95%8C%E4%B8%8E%E8%A5%BF%E5%90%91%E5%9B%9E%E7%A8%8B.md) | 双对数上界与西向回程.md | [feedback/README.md](../feedback/README.md) |
| [同一张有限棋盘上的许多次长程返回](../feedback/%E5%90%8C%E6%9D%BF%E5%A4%9A%E5%85%A5%E5%8F%A3%E7%9A%84%E9%95%BF%E7%A8%8B%E8%BF%94%E5%9B%9E.md) | 同板多入口的长程返回.md | [feedback/README.md](../feedback/README.md) |
| [周期重复的下降路径在两端只能沿坐标轴](../feedback/%E5%91%A8%E6%9C%9F%E9%87%8D%E5%A4%8D%E7%9A%84%E4%B8%8B%E9%99%8D%E8%B7%AF%E5%BE%84.md) | 周期重复的下降路径.md | [feedback/README.md](../feedback/README.md) |
| [标准尾带与外部区域的回程费用](../feedback/%E5%9B%9E%E7%A8%8B%E9%80%9A%E9%87%8F.md) | 回程通量.md | [periods/PARITY.md](../periods/PARITY.md) |
| [为什么固定有限初态还能严格越过 55](../feedback/%E5%9B%BA%E5%AE%9A%E5%88%9D%E6%80%81%E7%9A%84%E4%B8%89%E7%B1%BB%E5%9B%9E%E7%A8%8B.md) | 固定初态的三类回程.md | [feedback/README.md](../feedback/README.md) |
| [远行带里全部实际穿越都有长周期段](../feedback/%E5%A4%A7%E5%B0%BA%E5%BA%A6%E8%A1%8C%E5%B8%A6%E7%9A%84%E5%85%A8%E9%83%A8%E7%A9%BF%E8%B6%8A.md) | 大尺度行带的全部穿越.md | [feedback/README.md](../feedback/README.md) |
| [折线纪录与前沿高度的持续性](../feedback/%E6%8A%98%E7%BA%BF%E7%BA%AA%E5%BD%95%E4%B8%8E%E5%89%8D%E6%B2%BF%E9%AB%98%E5%BA%A6%E7%9A%84%E6%8C%81%E7%BB%AD%E6%80%A7.md) | 折线纪录与前沿高度的持续性.md | [feedback/README.md](../feedback/README.md) |
| [接近五十六步时，长标准臂需要整段同时保留的旧黑格](../feedback/%E6%95%B4%E6%9D%A1%E6%A0%87%E5%87%86%E8%87%82%E7%9A%84%E5%90%8C%E6%97%B6%E5%9B%9E%E8%AF%BB.md) | 整条标准臂的同时回读.md | [periods/TWIN.md](../periods/TWIN.md) |
| [用旧高度作侧墙的第二次逐线倍增](../feedback/%E6%97%A7%E9%AB%98%E5%BA%A6%E4%BD%9C%E4%BE%A7%E5%A2%99%E7%9A%84%E5%8F%8C%E6%8A%95%E5%BD%B1.md) | 旧高度作侧墙的双投影.md | [feedback/README.md](../feedback/README.md) |
| [观察期限内有多少格会实际读黑](../feedback/%E6%9C%89%E9%99%90%E6%9C%9F%E9%99%90%E9%A6%96%E9%BB%91%E7%9A%84%E4%B8%A4%E7%82%B9%E5%88%86%E5%B8%83.md) | 有限期限首黑的两点分布.md | [feedback/README.md](../feedback/README.md) |
| [不限八位合法性的有限格点网与饱和记忆](../feedback/%E6%9C%89%E9%99%90%E6%A0%BC%E7%82%B9%E7%BD%91%E4%B8%8E%E9%A5%B1%E5%92%8C%E8%AE%B0%E5%BF%86.md) | 有限格点网与饱和记忆.md | [feedback/README.md](../feedback/README.md) |
| [有限活动黑格下九位缺陷的正密度下界](../feedback/%E6%9C%89%E9%99%90%E6%B4%BB%E5%8A%A8%E9%A2%84%E7%AE%97.md) | 有限活动预算.md | [feedback/README.md](../feedback/README.md) |
| [有限遍穿过的行带必由平移周期组成](../feedback/%E6%9C%89%E9%99%90%E9%81%8D%E8%A1%8C%E5%B8%A6%E7%9A%84%E4%B8%A5%E6%A0%BC%E5%91%A8%E6%9C%9F.md) | 有限遍行带的严格周期.md | [feedback/README.md](../feedback/README.md) |
| [标准尾带的四列首次穿越](../feedback/%E6%A0%87%E5%87%86%E5%B0%BE%E5%B8%A6%E7%9A%84%E5%9B%9B%E5%88%97%E9%A6%96%E6%AC%A1%E7%A9%BF%E8%B6%8A.md) | 标准尾带的四列首次穿越.md | [feedback/README.md](../feedback/README.md) |
| [标准尾带上的四层反跳](../feedback/%E6%A0%87%E5%87%86%E5%B0%BE%E5%B8%A6%E7%9A%84%E5%9B%9B%E5%B1%82%E5%8F%8D%E8%B7%B3.md) | 标准尾带的四层反跳.md | [feedback/README.md](../feedback/README.md) |
| [每条标准臂以前的实际西行](../feedback/%E6%A0%87%E5%87%86%E8%87%82%E4%BB%A5%E5%89%8D%E7%9A%84%E5%AE%9E%E9%99%85%E8%A5%BF%E8%A1%8C.md) | 标准臂以前的实际西行.md | [feedback/README.md](../feedback/README.md) |
| [稀疏九位缺陷迫使大量双向穿越同一截面](../feedback/%E7%A8%80%E7%96%8F%E7%BC%BA%E9%99%B7%E7%9A%84%E5%8F%8C%E5%90%91%E6%88%AA%E9%9D%A2.md) | 稀疏缺陷的双向截面.md | [feedback/README.md](../feedback/README.md) |
| [空横入格的边数与尾迹的搬运代价](../feedback/%E7%A9%BA%E6%A8%AA%E5%85%A5%E6%A0%BC%E4%B8%8E%E5%B0%BE%E8%BF%B9%E6%90%AC%E8%BF%90.md) | 空横入格与尾迹搬运.md | [feedback/README.md](../feedback/README.md) |
| [正向超额、净竖移和穿越系数的进一步缩小](../feedback/%E7%A9%BF%E8%B6%8A%E9%97%B4%E9%9A%99%E7%9A%84%E5%AE%9A%E9%87%8F%E5%8A%A0%E5%BC%BA.md) | 穿越间隙的定量加强.md | [feedback/README.md](../feedback/README.md) |
| [用粗列记录历史高度](../feedback/%E7%B2%97%E5%88%97%E5%8C%85%E7%BB%9C.md) | 粗列包络.md | [feedback/README.md](../feedback/README.md) |
| [纯西向回程的斜率约束](../feedback/%E7%BA%AF%E8%A5%BF%E5%90%91%E5%9B%9E%E7%A8%8B%E7%9A%84%E6%96%9C%E7%8E%87.md) | 纯西向回程的斜率.md | [feedback/README.md](../feedback/README.md) |
| [西行主读点的深度分离](../feedback/%E8%A5%BF%E8%A1%8C%E4%B8%BB%E8%AF%BB%E7%82%B9%E7%9A%84%E6%B7%B1%E5%BA%A6%E5%88%86%E7%A6%BB.md) | 西行主读点的深度分离.md | [periods/GAPS.md](../periods/GAPS.md) |
| [近上界的逐列清理](../feedback/%E8%BF%91%E4%B8%8A%E7%95%8C%E7%9A%84%E9%80%90%E5%88%97%E6%B8%85%E7%90%86.md) | 近上界的逐列清理.md | [feedback/README.md](../feedback/README.md) |
| [回溯近段与正净横移的扣除](../feedback/%E8%BF%91%E6%AE%B5%E7%9A%84%E5%9B%9E%E6%BA%AF%E4%B8%8E%E6%AD%A3%E5%87%80%E7%A7%BB.md) | 近段的回溯与正净移.md | [feedback/README.md](../feedback/README.md) |
| [三种邻色表的临界值不能达到](../feedback/%E9%82%BB%E8%89%B2%E8%A1%A8%E7%9A%84%E4%B8%B4%E7%95%8C%E5%9C%88%E6%8E%92%E9%99%A4.md) | 邻色表的临界圈排除.md | [feedback/README.md](../feedback/README.md) |
| [非标准尾带上，完整穿越的遍数是整数](../feedback/%E9%9D%9E%E6%A0%87%E5%87%86%E5%9B%9E%E7%A8%8B%E7%9A%84%E6%95%B4%E6%95%B0%E9%81%8D%E6%95%B0.md) | 非标准回程的整数遍数.md | [feedback/README.md](../feedback/README.md) |
| [若非标准周期给满回程供给，它必须留下整行黑格](../feedback/%E9%A5%B1%E5%92%8C%E6%97%B6%E7%9A%84%E6%95%B4%E8%A1%8C%E9%BB%91%E6%A0%BC.md) | 饱和时的整行黑格.md | [feedback/README.md](../feedback/README.md) |

<a id="dir-perturb"></a>

## 高速公路上的额外黑格 · perturb

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [标准公路的任意相位可以承受两枚任意远的额外黑格](../perturb/TWO.md) | TWO.md | [专题导读](topics.md) |

<a id="dir-corners"></a>

## 移动转角的几何限制 · corners

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [在向外移动的转角处，至少要越过十二格](../corners/outer.md) | outer.md | [专题导读](topics.md) |

<a id="dir-jumps"></a>

## 跳步与有限压缩 · jumps

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [只为失配付费的兰顿蚂蚁模拟](../jumps/README.md) | README.md | [第 41 章](../book/jumps.tex#L234)、[附录 A](../book/atlas.tex#L96) |
| [未知是否入轨时，怎样把任意远的初黑截到有限半径](../jumps/STRETCH.md) | STRETCH.md | [第 42 章](../book/jumps.tex#L475)、[附录 A](../book/atlas.tex#L99) |

<a id="dir-tensors"></a>

## 计数器、秩与算术张量 · tensors

| 说明 | 所在目录内的路径 | 上游入口 |
|---|---|---|
| [把读词判定归约到空间连线问题](../tensors/ARITHMETIC.md) | ARITHMETIC.md | [第 48 章](../book/counter.tex#L948)、[来源](../book/sources.tex#L55) |
| [用真实初始棋盘检查两个集合是否相交](../tensors/BOARDS.md) | BOARDS.md | [第 45 章](../book/counter.tex#L382) |
| [一只兰顿蚂蚁能在一趟往返中算出集合交集的大小](../tensors/COUNTER.md) | COUNTER.md | [第 45 章](../book/counter.tex#L382) |
| [独立共享信息怎样给真实步数作下界](../tensors/CROSSINGS.md) | CROSSINGS.md | [第 48 章](../book/counter.tex#L948)、[附录 A](../book/atlas.tex#L102) |
| [棋盘分成奇偶两半时，判定合法性需要多少信息](../tensors/GRID.md) | GRID.md | [第 47 章](../book/counter.tex#L686)、[附录 A](../book/atlas.tex#L102) |
| [同一个纵坐标，三种特征下的秩](../tensors/NEWTON.md) | NEWTON.md | [第 46 章](../book/counter.tex#L479) |
| [四个环词的相位张量与可恢复性](../tensors/PHASES.md) | PHASES.md | [第 49 章](../book/counter.tex#L1124)、[附录 A](../book/atlas.tex#L105) |
| [两臂折返与兰顿蚂蚁的拼接矩阵](../tensors/RETURN.md) | RETURN.md | [第 44 章](../book/counter.tex#L185)、[附录 A](../book/atlas.tex#L102) |
| [折返、计数与兰顿蚂蚁的信息传递](../tensors/README.md) | README.md | [专题导读](topics.md) |

<a id="other"></a>

## 书中点名的其他 133 个文件

62 份 `.py`、48 份 `.txt`、17 份 `.cpp`、3 份 `.gz`、2 份 `.lean`、1 份 `.tex`。各程序的输入、依赖和复算步骤以相应指南为准。

| 文件 | 中文稿位置 |
|---|---|
| [book/cover_check.py](../book/cover_check.py) | [导读](../book/guide.tex#L59) |
| [book/plates.py](../book/plates.py) | [导读](../book/guide.tex#L59) |
| [connections/all_drift.txt](../connections/all_drift.txt) | [第 29 章](../book/active.tex#L1351) |
| [connections/arm_gain22.txt](../connections/arm_gain22.txt) | [第 28 章](../book/active.tex#L1031) |
| [connections/gain24.cpp](../connections/gain24.cpp) | [第 30 章](../book/records.tex#L163) |
| [connections/gain24.py](../connections/gain24.py) | [第 30 章](../book/records.tex#L199) |
| [connections/measure.txt](../connections/measure.txt) | [第 26 章](../book/active.tex#L757) |
| [connections/q14-plain/replay.txt](../connections/q14-plain/replay.txt) | [第 30 章](../book/records.tex#L126) |
| [connections/replay.py](../connections/replay.py) | [第 26 章](../book/active.tex#L699) |
| [connections/seam_cycles.py](../connections/seam_cycles.py) | [第 6 章](../book/extrema.tex#L102) |
| [connections/seam_words.py](../connections/seam_words.py) | [第 43 章](../book/jumps.tex#L757) |
| [connections/seam_words.txt](../connections/seam_words.txt) | [第 43 章](../book/jumps.tex#L757) |
| [connections/seams.py](../connections/seams.py) | [第 43 章](../book/jumps.tex#L757) |
| [connections/seams_check.py](../connections/seams_check.py) | [第 43 章](../book/jumps.tex#L757) |
| [connections/wakes.txt](../connections/wakes.txt) | [第 30 章](../book/records.tex#L147) |
| [contact/arrival.py](../contact/arrival.py) | [第 18 章](../book/random.tex#L677) |
| [contact/gain.txt](../contact/gain.txt) | [第 20 章](../book/random.tex#L996) |
| [contact/law.py](../contact/law.py) | [第 18 章](../book/random.tex#L592)、[附录 A](../book/atlas.tex#L54) |
| [contact/meter.cpp](../contact/meter.cpp) | [第 18 章](../book/random.tex#L592) |
| [contact/meter.py](../contact/meter.py) | [第 18 章](../book/random.tex#L592) |
| [contact/monotone.py](../contact/monotone.py) | [第 19 章](../book/random.tex#L697) |
| [contact/rates.txt](../contact/rates.txt) | [第 18 章](../book/random.tex#L614) |
| [contact/renew.txt](../contact/renew.txt) | [第 21 章](../book/random.tex#L1243) |
| [contact/return-summary.txt](../contact/return-summary.txt) | [第 19 章](../book/random.tex#L783)、[附录 A](../book/atlas.tex#L54) |
| [contact/volumes.txt](../contact/volumes.txt) | [第 18 章](../book/random.tex#L677) |
| [feedback/connections30-check.txt](../feedback/connections30-check.txt) | [第 25 章](../book/active.tex#L570) |
| [feedback/eight_sixty.py](../feedback/eight_sixty.py) | [第 35 章](../book/speed.tex#L851) |
| [feedback/eight_sixty_cycles.py](../feedback/eight_sixty_cycles.py) | [第 35 章](../book/speed.tex#L851) |
| [feedback/transfer30-check.txt](../feedback/transfer30-check.txt) | [第 25 章](../book/active.tex#L570) |
| [ingress/first.py](../ingress/first.py) | [第 23 章](../book/active.tex#L169) |
| [ingress/first.txt](../ingress/first.txt) | [第 23 章](../book/active.tex#L193) |
| [ingress/five/plans.txt](../ingress/five/plans.txt) | [第 30 章](../book/records.tex#L30) |
| [ingress/five/verify.py](../ingress/five/verify.py) | [第 30 章](../book/records.tex#L50) |
| [ingress/four/heads.py](../ingress/four/heads.py) | [第 23 章](../book/active.tex#L207) |
| [ingress/four/records.txt](../ingress/four/records.txt) | [第 23 章](../book/active.tex#L263) |
| [jumps/ant.py](../jumps/ant.py) | [第 41 章](../book/jumps.tex#L234)、[附录 A](../book/atlas.tex#L96) |
| [jumps/board.py](../jumps/board.py) | [第 41 章](../book/jumps.tex#L234) |
| [jumps/check.py](../jumps/check.py) | [第 41 章](../book/jumps.tex#L234) |
| [jumps/check.txt](../jumps/check.txt) | [第 41 章](../book/jumps.tex#L234) |
| [jumps/engine.py](../jumps/engine.py) | [第 41 章](../book/jumps.tex#L73) |
| [jumps/stretch.py](../jumps/stretch.py) | [第 42 章](../book/jumps.tex#L475) |
| [jumps/stretch_test.py](../jumps/stretch_test.py) | [第 42 章](../book/jumps.tex#L422) |
| [jumps/stretch_test.txt](../jumps/stretch_test.txt) | [第 42 章](../book/jumps.tex#L422) |
| [kernel/Audit.lean](../kernel/Audit.lean) | [第 24 章](../book/active.tex#L379) |
| [kernel/Power.lean](../kernel/Power.lean) | [第 24 章](../book/active.tex#L379)、[附录 A](../book/atlas.tex#L117) |
| [kernel/kernel-check.txt](../kernel/kernel-check.txt) | [附录 A](../book/atlas.tex#L117) |
| [paper/check.py](../paper/check.py) | [第 50 章](../book/checks.tex#L104)、[来源](../book/sources.tex#L22) |
| [paper/three-black-cells.tex](../paper/three-black-cells.tex) | [来源](../book/sources.tex#L22) |
| [periods/bands.cpp](../periods/bands.cpp) | [第 37 章](../book/speed.tex#L1006) |
| [periods/bands.py](../periods/bands.py) | [第 37 章](../book/speed.tex#L1006) |
| [periods/bands.txt](../periods/bands.txt) | [第 37 章](../book/speed.tex#L1006) |
| [periods/checks.txt](../periods/checks.txt) | [第 37 章](../book/speed.tex#L1006) |
| [periods/columns_demo.py](../periods/columns_demo.py) | [第 38 章](../book/speed.tex#L1162) |
| [periods/cycle_remainders.py](../periods/cycle_remainders.py) | [第 31 章](../book/speed.tex#L138) |
| [periods/margin/both.cpp](../periods/margin/both.cpp) | [第 36 章](../book/spacing.tex#L112) |
| [periods/margin/check.py](../periods/margin/check.py) | [第 36 章](../book/spacing.tex#L112) |
| [periods/margin/pairs.py](../periods/margin/pairs.py) | [第 36 章](../book/spacing.tex#L112) |
| [periods/seams.cpp](../periods/seams.cpp) | [第 31 章](../book/speed.tex#L163) |
| [periods/short-survivors.txt](../periods/short-survivors.txt) | [第 32 章](../book/speed.tex#L325) |
| [periods/stream.cpp](../periods/stream.cpp) | [第 31 章](../book/speed.tex#L163) |
| [periods/two_sided_check.py](../periods/two_sided_check.py) | [第 34 章](../book/speed.tex#L597) |
| [pressure/back.cpp](../pressure/back.cpp) | [第 22 章](../book/active.tex#L85) |
| [pressure/forward.cpp](../pressure/forward.cpp) | [第 22 章](../book/active.tex#L85) |
| [pressure/range/peak.cpp](../pressure/range/peak.cpp) | [第 22 章](../book/active.tex#L114) |
| [pressure/range/total14.txt](../pressure/range/total14.txt) | [第 22 章](../book/active.tex#L130) |
| [pressure/summary11.txt](../pressure/summary11.txt) | [第 22 章](../book/active.tex#L130) |
| [quartets/joint.txt](../quartets/joint.txt) | [第 17 章](../book/random.tex#L441) |
| [quartets/powers.txt.gz](../quartets/powers.txt.gz) | [第 49 章](../book/counter.tex#L1124) |
| [record/front-check.txt](../record/front-check.txt) | [第 26 章](../book/active.tex#L620) |
| [record/phase55.txt](../record/phase55.txt) | [第 26 章](../book/active.tex#L620) |
| [record/replay/finish.py](../record/replay/finish.py) | [第 30 章](../book/records.tex#L199)、[附录 A](../book/atlas.tex#L122) |
| [record/seven.txt](../record/seven.txt) | [第 26 章](../book/active.tex#L622) |
| [record/summary26.txt](../record/summary26.txt) | [第 26 章](../book/active.tex#L620) |
| [tensors/boards.py](../tensors/boards.py) | [第 45 章](../book/counter.tex#L382) |
| [tensors/check.py](../tensors/check.py) | [第 44 章](../book/counter.tex#L185)、[第 49 章](../book/counter.tex#L1124) |
| [tensors/check.txt](../tensors/check.txt) | [第 49 章](../book/counter.tex#L1124) |
| [tensors/counter.py](../tensors/counter.py) | [第 45 章](../book/counter.tex#L382)、[第 46 章](../book/counter.tex#L479)、[附录 A](../book/atlas.tex#L105) |
| [tensors/counter.txt](../tensors/counter.txt) | [第 45 章](../book/counter.tex#L382)、[附录 A](../book/atlas.tex#L105) |
| [tensors/grid.py](../tensors/grid.py) | [第 47 章](../book/counter.tex#L686) |
| [tensors/parse_grid.py](../tensors/parse_grid.py) | [第 47 章](../book/counter.tex#L686) |
| [tensors/tails.py](../tensors/tails.py) | [第 47 章](../book/counter.tex#L686) |
| [triples/all/baseline.py](../triples/all/baseline.py) | [第 2 章](../book/pairs.tex#L227) |
| [triples/all/case.py](../triples/all/case.py) | [第 4 章](../book/tree.tex#L195)、[第 50 章](../book/checks.tex#L51)、[附录 A](../book/atlas.tex#L19) |
| [triples/all/case.txt](../triples/all/case.txt) | [附录 A](../book/atlas.tex#L19) |
| [triples/all/complete.py](../triples/all/complete.py) | [第 4 章](../book/tree.tex#L195) |
| [triples/all/contact_check.cpp](../triples/all/contact_check.cpp) | [第 4 章](../book/tree.tex#L195) |
| [triples/all/fourth.py](../triples/all/fourth.py) | [第 5 章](../book/fourth.tex#L153) |
| [triples/all/inventory.py](../triples/all/inventory.py) | [第 4 章](../book/tree.tex#L195)、[附录 A](../book/atlas.tex#L110) |
| [triples/all/plan.py](../triples/all/plan.py) | [第 2 章](../book/pairs.tex#L227) |
| [triples/all/results.txt](../triples/all/results.txt) | [第 50 章](../book/checks.tex#L104)、[附录 A](../book/atlas.tex#L27) |
| [triples/all/witness.cpp](../triples/all/witness.cpp) | [第 4 章](../book/tree.tex#L195) |
| [triples/all/word.py](../triples/all/word.py) | [第 1 章](../book/model.tex#L157)、[附录 A](../book/atlas.tex#L13) |
| [triples/contacts/numerator.txt](../triples/contacts/numerator.txt) | [第 15 章](../book/random.tex#L212) |
| [triples/contacts/radii.cpp](../triples/contacts/radii.cpp) | [第 15 章](../book/random.tex#L100) |
| [triples/contacts/test.py](../triples/contacts/test.py) | [第 15 章](../book/random.tex#L212) |
| [triples/count.py](../triples/count.py) | [第 16 章](../book/random.tex#L335) |
| [triples/peaks/cartcheck/full.txt](../triples/peaks/cartcheck/full.txt) | [第 50 章](../book/checks.tex#L104) |
| [triples/peaks/comparison.txt](../triples/peaks/comparison.txt) | [第 11 章](../book/extrema.tex#L718) |
| [triples/peaks/detail.txt](../triples/peaks/detail.txt) | [第 50 章](../book/checks.tex#L104) |
| [triples/peaks/duel.py](../triples/peaks/duel.py) | [第 11 章](../book/extrema.tex#L759) |
| [triples/peaks/entry.txt](../triples/peaks/entry.txt) | [第 10 章](../book/extrema.tex#L523)、[附录 A](../book/atlas.tex#L27) |
| [triples/peaks/lower.py](../triples/peaks/lower.py) | [第 9 章](../book/extrema.tex#L380) |
| [triples/peaks/middle.py](../triples/peaks/middle.py) | [第 12 章](../book/extrema.tex#L861) |
| [triples/peaks/middle.txt](../triples/peaks/middle.txt) | [第 12 章](../book/extrema.tex#L861) |
| [triples/peaks/mimic.py](../triples/peaks/mimic.py) | [第 8 章](../book/extrema.tex#L295) |
| [triples/peaks/mimic.txt](../triples/peaks/mimic.txt) | [第 8 章](../book/extrema.tex#L295) |
| [triples/peaks/players.py](../triples/peaks/players.py) | [第 9 章](../book/extrema.tex#L380) |
| [triples/peaks/record730.py](../triples/peaks/record730.py) | [第 9 章](../book/extrema.tex#L380) |
| [triples/peaks/sharp.py](../triples/peaks/sharp.py) | [第 11 章](../book/extrema.tex#L759) |
| [triples/peaks/six.py](../triples/peaks/six.py) | [第 9 章](../book/extrema.tex#L380) |
| [triples/peaks/slopes.txt](../triples/peaks/slopes.txt) | [第 11 章](../book/extrema.tex#L759) |
| [triples/peaks/stairs.py](../triples/peaks/stairs.py) | [第 10 章](../book/extrema.tex#L545) |
| [triples/peaks/windows.txt](../triples/peaks/windows.txt) | [第 11 章](../book/extrema.tex#L614) |
| [triples/replay.cpp](../triples/replay.cpp) | [第 9 章](../book/extrema.tex#L380)、[第 10 章](../book/extrema.tex#L545) |
| [triples/replay/full.txt](../triples/replay/full.txt) | [第 50 章](../book/checks.tex#L73)、[附录 A](../book/atlas.tex#L113) |
| [triples/replay/pair/full.txt](../triples/replay/pair/full.txt) | [第 2 章](../book/pairs.tex#L227) |
| [triples/special.py](../triples/special.py) | [第 16 章](../book/random.tex#L335) |
| [triples/spectrum/comparison.txt](../triples/spectrum/comparison.txt) | [第 14 章](../book/inverse.tex#L322)、[第 50 章](../book/checks.tex#L104) |
| [triples/spectrum/direct.py](../triples/spectrum/direct.py) | [第 13 章](../book/inverse.tex#L193) |
| [triples/spectrum/example.py](../triples/spectrum/example.py) | [附录 A](../book/atlas.tex#L33) |
| [triples/spectrum/expand.cpp](../triples/spectrum/expand.cpp) | [第 7 章](../book/extrema.tex#L195) |
| [triples/spectrum/hits.txt.gz](../triples/spectrum/hits.txt.gz) | [第 13 章](../book/inverse.tex#L193) |
| [triples/spectrum/intersect.cpp](../triples/spectrum/intersect.cpp) | [第 13 章](../book/inverse.tex#L193) |
| [triples/spectrum/profiles.py](../triples/spectrum/profiles.py) | [第 7 章](../book/extrema.tex#L195) |
| [triples/spectrum/sites.txt.gz](../triples/spectrum/sites.txt.gz) | [第 13 章](../book/inverse.tex#L193) |
| [triples/spectrum/spot.py](../triples/spectrum/spot.py) | [第 14 章](../book/inverse.tex#L322)、[附录 A](../book/atlas.tex#L36) |
| [triples/spectrum/witnesses.txt](../triples/spectrum/witnesses.txt) | [第 14 章](../book/inverse.tex#L322) |
| [verify/continuations-22.txt](../verify/continuations-22.txt) | [第 26 章](../book/active.tex#L723) |
| [verify/ray/engine.cpp](../verify/ray/engine.cpp) | [第 30 章](../book/records.tex#L97) |
| [verify/ray/finite-end.txt](../verify/ray/finite-end.txt) | [第 30 章](../book/records.tex#L122) |
| [verify/ray/run.py](../verify/ray/run.py) | [第 30 章](../book/records.tex#L199)、[附录 A](../book/atlas.tex#L122) |
| [verify/ray/seal.cpp](../verify/ray/seal.cpp) | [第 30 章](../book/records.tex#L97) |
| [verify/reverse_limit.py](../verify/reverse_limit.py) | [第 30 章](../book/records.tex#L199) |

[回到首页](../README.md) · [回到本页开头](#如何查找)
